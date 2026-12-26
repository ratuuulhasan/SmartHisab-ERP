import hashlib
import json
import time
from collections import defaultdict
from uuid import NAMESPACE_URL, uuid5
from decimal import Decimal, localcontext

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.catalogue.models import Component
from apps.accounting.calendar import require_open
from apps.subscriptions.policy import meter, require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from apps.trading.models import Balance, Document, PostingEvent
from apps.trading.services import KeyConflict, check_credit, entry, money, move
from .models import Receipt, SavedCart, Shift
from .pricing import Checkout, Collection, price_cart, validated


def scope(user, session, business, branch, write=False, grant="pos.sell"):
    ctx = resolve(user, session, lock=write)
    if not ctx.branch or ctx.branch.pk != branch or ctx.business.pk != business or not ctx.allows(grant):
        raise PermissionDenied("Select an authorized POS branch.")
    require_access(ctx.business, "pos", "write" if write else "read")
    return ctx


def audit(ctx, user, action, pk):
    AccessEvent.objects.create(business=ctx.business, actor=user, action="pos." + action, target_id=pk)


def own_shifts(ctx, user):
    return Shift.objects.filter(business=ctx.business, cashier=user, register__warehouse__in=ctx.locations())


def outstanding(receipt):
    collected = receipt.document.followups.filter(operation__in=["collection","book_collect"]).exclude(
        followups__operation="reverse").aggregate(total=Sum("total"))["total"] or 0
    returned = receipt.document.followups.filter(operation="sale_return").aggregate(v=Sum("settlement__applied_due"))["v"] or 0
    return receipt.due - collected - returned


def shift_cash(shift):
    refunds = shift.settlement_set.aggregate(v=Sum("cash"))["v"] or 0
    return money(shift.opening + (Receipt.objects.filter(shift=shift).aggregate(total=Sum("cash"))["total"] or 0) - refunds)


def snapshot(data):
    return json.loads(json.dumps(data, default=str))


def issue_stock(doc, rows):
    demands = defaultdict(list)
    for row in rows:
        row["stock"] = []
        if row["kind"] == "service":
            continue
        if row["kind"] == "combo":
            components = list(Component.objects.filter(business=doc.business, product__variants__pk=row["variant"])
                              .select_related("variant__product"))
            if not components or any(not component.variant.product.active for component in components):
                raise ValidationError("Combo has no available components.")
            parts = [(component.variant_id,component.quantity) for component in components]
        else:
            parts = [(row["variant"], Decimal(1))]
        for variant, multiplier in parts:
            needed = row["qty"] * multiplier
            if needed != needed.quantize(Decimal(".000001")):
                raise ValidationError("Component quantity exceeds stock precision.")
            demands[variant].append((row,needed))
    for variant_id in sorted(demands):
        parts = demands[variant_id]
        qty = sum(q for _,q in parts)
        stock = Balance.objects.select_for_update().filter(business=doc.business,warehouse=doc.warehouse,
                                                          variant_id=variant_id).first()
        if not stock or qty > stock.qty:
            raise ValidationError("Insufficient available stock.")
        cost = stock.issue_cost(qty)
        unit_cost = stock.average.quantize(Decimal(".000001"))
        move(doc,stock.variant,-qty,-cost,unit_cost,0)
        cumulative = assigned = Decimal(0)
        for row, part_qty in parts:
            cumulative += part_qty
            target = money(cost * cumulative / qty)
            row["stock"].append({"variant":variant_id,"qty":part_qty,"cost":target-assigned})
            assigned = target
        entry(doc,"Cost of goods sold","Stock",cost)


def post(user, session, business, branch, op, raw):
    if op not in {"sale","collection"}:
        raise ValidationError("Unknown sales operation.")
    for attempt in range(3):
        try:
            with transaction.atomic(), localcontext() as precision:
                precision.prec = 50
                ctx = scope(user,session,business,branch,True)
                return _post(ctx,user,op,raw)
        except OperationalError as exc:
            if getattr(exc.__cause__,"sqlstate",None) not in {"40001","40P01"} or attempt == 2:
                raise
            time.sleep(.03 * (attempt + 1))


def _post(ctx,user,op,raw, *, exchange_credit=Decimal(0), approval=None, exchange_date=None):
    data = validated(Checkout if op == "sale" else Collection,raw)
    from apps.accounting import wallets
    wallet = wallets.prepare(data)
    card = data.get("card", Decimal(0))
    if not card:
        data.pop("card", None)  # Preserve pre-card idempotency digests.
    elif wallet:
        raise ValidationError("Record card and wallet payments separately.")
    else:
        require_access(ctx.business, "accounting", "write")
    if not data.get("credit"):
        data.pop("credit",None)
    digest = hashlib.sha256(json.dumps([ctx.branch.pk,user.pk,op,data],default=str,sort_keys=True).encode()).hexdigest()
    from .models import WalletRequest
    pending = WalletRequest.objects.filter(business=ctx.business, key=data["key"]).first()
    if pending:
        if pending.digest != digest or approval is not None and pending.pk != approval.pk:
            raise KeyConflict("Wallet request key already used.")
        if approval is None and pending.status != "approved":
            get_object_or_404(own_shifts(ctx, user), pk=pending.shift_id)
            return pending
    prior = Document.objects.filter(business=ctx.business,key=data["key"]).first()
    if prior:
        if prior.digest != digest or prior.operation != op:
            raise KeyConflict("Key already identifies another request.")
        return get_object_or_404(ctx.documents(Document.objects.all()), pk=prior.pk).receipt
    shift = get_object_or_404(own_shifts(ctx,user).select_for_update(),pk=data["shift"],closed=None)
    source = draft = None
    rows = []
    if op == "sale":
        if data.get("draft"):
            draft = get_object_or_404(SavedCart,business=ctx.business,branch=ctx.branch,cashier=user,pk=data["draft"])
            if draft.invoice_id or draft.revision != data["revision"]:
                raise ValidationError("Saved cart has changed or was already invoiced.")
        customer,rows,total = price_cart(ctx,data)
        if total != data["expected"]:
            raise ValidationError("Prices changed. Review the refreshed total.")
    else:
        visible = Receipt.objects.all() if ctx.owner else Receipt.objects.filter(document__actor=user)
        original = get_object_or_404(visible,business=ctx.business,document__in=ctx.documents(Document.objects.all()),
                                     document__operation="sale",document_id=data["invoice"])
        customer,source = original.document.contact, original.document
        total = money(data["cash"] + data["bank"] + card + wallet)
        if total <= 0 or total > outstanding(original):
            raise ValidationError("Collection exceeds the open invoice balance or is zero.")
    credit = data.get("credit", Decimal(0))
    if credit:
        from apps.corrections.returns import store_balance
        require_access(ctx.business,"corrections","write")
        if not customer or credit > store_balance(customer):
            raise ValidationError("Insufficient customer store credit.")
    if data["bank"] + card + wallet + credit + exchange_credit > total:
        raise ValidationError("Non-cash payment exceeds the total.")
    cash = min(data["cash"], total - data["bank"] - card - wallet - credit - exchange_credit)
    due = total - cash - data["bank"] - card - wallet - credit - exchange_credit
    if due:
        if not ctx.allows("pos.credit") or not customer:
            raise PermissionDenied("A credit grant and customer are required.")
        check_credit(customer,due)
    # A linked replacement belongs to the return's accounting day, even across midnight.
    posting_date = exchange_date if exchange_date is not None else timezone.localdate()
    require_open(ctx.business, posting_date)
    if wallet and approval is None:
        from apps.accounting.models import WalletEntry
        match = dict(business=ctx.business, provider=data["wallet"], reference=data["wallet_reference"])
        if (WalletEntry.objects.filter(**match).exists() or
                WalletRequest.objects.filter(**match).exclude(status="rejected").exists()):
            raise ValidationError("This wallet transaction was already recorded.")
        request = WalletRequest.objects.create(**match, operation=op, shift=shift, key=data["key"],
                                               digest=digest, payload=snapshot(data))
        audit(ctx, user, "wallet.pending", request.pk)
        return request
    doc = Document.objects.create(business=ctx.business,branch=ctx.branch,warehouse=shift.register.warehouse,
                                  actor=user,contact=customer,source=source,operation=op,key=data["key"],
                                  digest=digest,date=posting_date,total=total)
    if op == "sale":
        from apps.industry.tracking import prepare, finish
        # Replays return before document creation. Failures roll back this event.
        meter(ctx.business, "usage_units", 1, uuid5(NAMESPACE_URL, f"smarthisab:pos:sale:{doc.pk}"))
        prepare(doc, data.get("tracking"))
        issue_stock(doc,rows)
        finish(doc)
        from apps.engagement.benefits import earned
        earned(ctx,doc,rows)
        entry(doc,"Receivables","Sales",sum(row["net"] for row in rows))
        entry(doc,"Receivables","Output tax",sum(row["tax"] for row in rows))
    entry(doc,"Cash","Receivables",cash)
    entry(doc,"Bank","Receivables",data["bank"])
    entry(doc,"Card clearing","Receivables",card)
    if wallet:
        wallets.evidence(doc, data["wallet"], data["wallet_reference"], wallet, data["wallet_fee"])
        entry(doc, wallets.WALLETS[data["wallet"]], "Receivables", wallet - data["wallet_fee"])
        entry(doc, "Wallet fees", "Receivables", data["wallet_fee"])
    entry(doc,"Store credit","Receivables",credit)
    entry(doc,"Return clearing","Receivables",exchange_credit)
    receipt = Receipt.objects.create(business=ctx.business,document=doc,shift=shift,
        number=f"{shift.register.prefix}-{doc.pk}",cash=cash,bank=data["bank"],card=card,credit=credit+exchange_credit,due=due,change=data["cash"]-cash,
        snapshot=snapshot({"business":ctx.business.name,"branch":ctx.branch.name,"customer":customer.name if customer else "",
                           "notes":data.get("notes",""),"lines":rows,"discount":sum(r["invoice_discount"] for r in rows),
                           "promotion":data.get("promotion",""),
                           "tax":sum(row["tax"] for row in rows),"cash_received":data["cash"]}))
    if draft:
        draft.invoice = doc
        draft.save(update_fields=["invoice"])
    audit(ctx,user,op,doc.pk)
    PostingEvent.objects.create(business=ctx.business,document=doc)
    return receipt
