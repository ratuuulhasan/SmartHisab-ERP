import hashlib
import json
import time
from decimal import Decimal, localcontext
from uuid import UUID
from django.core import signing

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.pos.pricing import price_cart, validated
from apps.pos.services import snapshot
from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from apps.trading.models import Document, Movement, PostingEvent
from apps.trading.services import KeyConflict, money
from . import returns, stock
from .inputs import Proposal
from .models import Action, Request

RETURNS = {"sale_return","exchange","purchase_return"}
GRANTS = {"create":"correct.request","approve":"correct.approve","reject":"correct.approve",
          "post":"correct.post","dispatch":"correct.post","receive":"correct.post","recall":"correct.approve"}


def scope(user,session,business,branch,write=False):
    ctx = resolve(user,session,lock=write)
    if not ctx.branch or ctx.branch.pk!=branch or ctx.business.pk!=business or not any(ctx.allows(g) for g in GRANTS.values()):
        raise PermissionDenied
    require_access(ctx.business,"corrections","write" if write else "read")
    return ctx


def visible(ctx):
    allowed = ctx.locations(across=True)
    return Request.objects.filter(
        Q(warehouse__branch=ctx.branch) | Q(destination__branch=ctx.branch),
        Q(destination__isnull=True) | Q(destination__in=allowed),
        business=ctx.business, warehouse__in=allowed,
    )


def count_sheet(ctx,user,warehouse_id):
    if not ctx.allows(GRANTS["create"]):
        raise PermissionDenied
    warehouse = get_object_or_404(ctx.locations(),pk=warehouse_id)
    last = Movement.objects.filter(business=ctx.business,warehouse=warehouse).order_by("-pk").values_list("pk",flat=True).first() or 0
    return signing.dumps([ctx.business.pk,ctx.branch.pk,user.pk,warehouse.pk,last],salt="physical-count")


def propose(ctx,user,data):
    kind = data["kind"]
    warehouse = get_object_or_404(ctx.locations(),pk=data["warehouse"])
    source = destination = None
    if kind=="count":
        try:
            token = signing.loads(data.pop("cutoff_token"),salt="physical-count",max_age=86400)
        except signing.BadSignature as exc:
            raise ValidationError("Count sheet expired or invalid. Start a new count.") from exc
        if token[:4]!=[ctx.business.pk,ctx.branch.pk,user.pk,warehouse.pk]:
            raise ValidationError("Count sheet belongs to another location or user.")
    if kind in RETURNS:
        source = get_object_or_404(Document,business=ctx.business,branch=ctx.branch,warehouse=warehouse,pk=data["source"],
                                   operation="receive" if kind=="purchase_return" else "sale")
    if kind=="exchange":
        replacement = data["replacement"]
        if replacement["customer"] is not None and replacement["customer"]!=source.contact_id:
            raise ValidationError("Exchange must use the customer on the original sale.")
        replacement["customer"] = source.contact_id
        from apps.pos.pricing import Cart
        cart = validated(Cart,{k:v for k,v in replacement.items() if k in Cart().fields})
        _,_,total = price_cart(ctx,cart)
        if "expected" in replacement and Decimal(replacement["expected"])!=total:
            raise ValidationError("Replacement prices have changed.")
        replacement["expected"] = str(total)
    if kind=="transfer":
        destination = get_object_or_404(ctx.locations(across=True),pk=data["destination"])
        if destination==warehouse:
            raise ValidationError("Choose a different destination.")
    if kind not in RETURNS:
        for line in data["lines"]:
            v = stock.stock_item(ctx.business,line["variant"])
            if kind=="count":
                row = stock.balance(warehouse,v)
                line.update(book=str(row.qty if row else 0),cutoff=stock.cutoff(warehouse,v))
                if line["cutoff"]>token[4]:
                    raise ValidationError(f"{v.sku} moved after the sheet was opened. Start a new count.")
    if data.get("loss_kind"):
        stock.validate_loss(warehouse, data)
    req = Request.objects.create(business=ctx.business,kind=kind,warehouse=warehouse,destination=destination,
                                 source=source,creator=user,reason=data["reason"],payload=data)
    if kind in RETURNS:
        returns.allocate(req)
    return req


def effect(ctx,user,req,name,key,digest,shift,reference):
    is_return = req.kind in RETURNS
    if is_return:
        lines = returns.allocate(req)
        total = money(sum(line["net"]+line["tax"] for line in lines))
        operation = "purchase_return" if req.kind=="purchase_return" else "sale_return"
    else:
        if req.payload.get("loss_kind"):
            stock.validate_loss(req.warehouse, req.payload)
        changes = stock.plan(req,name)
        total = money(sum((abs(value) for _,_,value in changes),start=Decimal(0)))
        operation = {"dispatch":"transfer_out","receive":"transfer_in","recall":"transfer_recall"}[name] if req.kind=="transfer" else req.kind
    location = req.destination if name=="receive" else req.warehouse
    from apps.accounting.calendar import require_open
    posting_date = timezone.localdate()
    require_open(ctx.business, posting_date)
    doc = Document.objects.create(business=ctx.business,branch=ctx.branch,warehouse=location,
                                  contact=req.source.contact if is_return else None,source=req.source,
                                  operation=operation,key=key,digest=digest,actor=user,date=posting_date,total=total)
    from apps.industry.tracking import prepare, finish
    if name in ("receive", "recall"):
        doc.trace_origin = req.actions.get(name="dispatch").document
    prepare(doc, None if name in ("receive", "recall") else req.payload.get("tracking"))
    if is_return:
        returns.settle(ctx,user,req,doc,lines,shift,reference)
    else:
        stock.post_stock(doc,name,changes)
    finish(doc)
    PostingEvent.objects.create(business=ctx.business,document=doc)
    return doc


def command(user,session,business,branch,name,raw,pk=None):
    for attempt in range(3):
        try:
            with transaction.atomic(),localcontext() as precision:
                precision.prec = 50
                return _command(user,session,business,branch,name,raw,pk)
        except OperationalError as exc:
            if getattr(exc.__cause__,"sqlstate",None) not in {"40001","40P01"} or attempt==2:
                raise
            time.sleep(.03*(attempt+1))


def _command(user,session,business,branch,name,raw,pk):
    ctx = scope(user,session,business,branch,True)
    if name not in {*GRANTS,"cancel"} or (name=="create")!=(pk is None):
        raise ValidationError("Invalid workflow action.")
    if name!="cancel" and not ctx.allows(GRANTS[name]):
        raise PermissionDenied
    try:
        key = UUID(str(raw["key"]))
    except (ValueError,KeyError,TypeError) as exc:
        raise ValidationError("A UUID command key is required.") from exc
    data = {k:v for k,v in raw.items() if k!="key"}
    if name=="create":
        data = snapshot(validated(Proposal,data))
    if name!="create" and set(data)-({"shift", "wallet_reference", "card_verified"} if name=="post" else set()):
        raise ValidationError("Unexpected transition fields.")
    if name == "post" and "wallet_reference" in data:
        from apps.accounting.wallets import normalize
        data["wallet_reference"] = normalize(data["wallet_reference"])
    if "shift" in data and name=="post":
        try:
            data["shift"] = int(data["shift"])
        except (ValueError,TypeError) as exc:
            raise ValidationError("Invalid shift.") from exc
    digest = hashlib.sha256(json.dumps([branch,user.pk,name,pk,data],sort_keys=True,default=str).encode()).hexdigest()
    prior = Action.objects.filter(business=ctx.business,key=key).first()
    if prior:
        if prior.digest!=digest:
            raise KeyConflict("Command key already used.")
        get_object_or_404(visible(ctx), pk=prior.request_id)
        if name=="cancel" and prior.request.creator_id!=user.pk and not ctx.allows("correct.approve"):
            raise PermissionDenied
        return prior
    if Document.objects.filter(business=ctx.business,key=key).exists():
        raise KeyConflict("Posting key already used.")
    doc = None
    if name=="create":
        req = propose(ctx,user,data)
    else:
        req = get_object_or_404(visible(ctx).select_for_update(of=("self",)),pk=pk)
        target = req.destination if name=="receive" else req.warehouse
        if not target or target.branch_id!=branch:
            raise PermissionDenied
        if name in {"approve","reject"}:
            if req.creator_id==user.pk:
                raise PermissionDenied("A different authorized approver is required.")
            if req.state!="draft":
                raise ValidationError("Only a draft can be reviewed.")
            req.state = "approved" if name=="approve" else "rejected"
        elif name=="cancel":
            if req.creator_id!=user.pk and not ctx.allows("correct.approve"):
                raise PermissionDenied
            if req.state not in {"draft","approved"}:
                raise ValidationError("This request cannot be cancelled.")
            req.state="cancelled"
        else:
            required = "dispatched" if name in {"receive","recall"} else "approved"
            if req.state!=required or (req.kind=="transfer")!=(name in {"dispatch","receive","recall"}):
                raise ValidationError("Transition is unavailable in the current state.")
            if req.payload.get("payout") == "card":
                if not ctx.owner or data.get("card_verified") is not True:
                    raise PermissionDenied("The owner must verify the bank refund.")
            elif "card_verified" in data:
                raise ValidationError("Unexpected card confirmation.")
            if "wallet_reference" in data and req.payload.get("payout") not in ("bkash", "nagad"):
                raise ValidationError("Unexpected wallet reference.")
            doc = effect(ctx,user,req,name,key,digest,data.get("shift"),data.get("wallet_reference"))
            req.state={"dispatch":"dispatched","receive":"received","recall":"recalled","post":"posted"}[name]
        req.save(update_fields=["state"])
    AccessEvent.objects.create(business=ctx.business,actor=user,action="correction."+name,target_id=req.pk)
    return Action.objects.create(business=ctx.business,request=req,actor=user,name=name,key=key,digest=digest,
                                 state=req.state,document=doc)
