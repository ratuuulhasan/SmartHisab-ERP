from uuid import uuid4
from decimal import Decimal, localcontext

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Sum
from django.http import Http404
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.catalogue.models import Variant
from apps.pos.services import outstanding, own_shifts
from apps.trading.models import Document
from apps.trading.services import KeyConflict, account_due
from config.api_errors import error_response
from .models import Action
from .returns import allocate
from .services import GRANTS, RETURNS, command, count_sheet, scope, visible

KINDS = {"sale_return":"Sales return", "exchange":"Product exchange","purchase_return":"Purchase return",
         "transfer":"Warehouse transfer","adjust":"Stock adjustment","count":"Physical count"}


def form_payload(form,kind):
    def lines(prefix, fields):
        keys = [k for k in fields if prefix+k in form]
        try:
            return [{k:v for k,v in zip(keys,row) if v!=""} for row in
                    zip(*(form.getlist(prefix+k) for k in keys),strict=True) if any(row)]
        except ValueError as exc:
            raise ValidationError("Line fields must match.") from exc
    data = {k:form[k] for k in ("key","warehouse","destination","source","payout","reason","cutoff_token") if k in form}
    data.update(kind=kind,lines=lines("",["variant","qty","disposition","recoverable","unit_cost"]))
    if form.get("loss_kind"):
        data["loss_kind"] = form["loss_kind"]
    if form.get("tracking"):
        data["tracking"] = form["tracking"]
    if kind=="exchange":
        data["replacement"] = {"lines":lines("new_",["variant","qty"]),
                               "cash":form.get("cash") or "0","bank":form.get("bank") or "0"}
        if form.get("replacement_tracking"):
            data["replacement"]["tracking"] = form["replacement_tracking"]
    return data


@login_required
def index(request,business,branch):
    ctx = scope(request.user,request.session,business,branch)
    rows = visible(ctx).select_related("warehouse","destination").order_by("-pk")
    return render(request,"corrections/index.html",{"ctx":ctx,"kinds":KINDS.items() if ctx.allows(GRANTS["create"]) else [],
                  "rows":Paginator(rows,30).get_page(request.GET.get("page")),
                  "transit":Action.objects.filter(request__in=rows.filter(state="dispatched"),name="dispatch")
                            .select_related("request__warehouse","request__destination").prefetch_related("document__movements__variant")})


@login_required
@require_http_methods(["GET","POST"])
def create(request,business,branch,kind):
    if kind not in KINDS:
        raise Http404
    ctx = scope(request.user,request.session,business,branch)
    if not ctx.allows(GRANTS["create"]):
        from django.core.exceptions import PermissionDenied
        raise PermissionDenied
    error = None
    key = request.POST.get("key") or uuid4()
    locations = ctx.locations()
    token = None
    if kind=="count":
        warehouse = request.POST.get("warehouse") or request.GET.get("warehouse")
        if not warehouse:
            return render(request,"corrections/count_start.html",{"locations":locations})
        if not str(warehouse).isdecimal():
            raise Http404
        locations = locations.filter(pk=warehouse)
        token = request.POST.get("cutoff_token") or count_sheet(ctx,request.user,warehouse)
    if request.method=="POST":
        try:
            action = command(request.user,request.session,business,branch,"create",form_payload(request.POST,kind))
            return redirect("correction-detail",business,branch,action.request_id)
        except (ValidationError,serializers.ValidationError) as exc:
            error = getattr(exc,"detail",None) or exc.messages
    variants = Variant.objects.filter(business=ctx.business).select_related("product").order_by("sku")
    return render(request,"corrections/form.html",{"ctx":ctx,"kind":kind,"label":KINDS[kind],"key":key,"error":error,
        "locations":locations,"token":token,
        "destinations":ctx.locations(across=True).select_related("branch"),
        "sources":Document.objects.filter(business=ctx.business,branch=ctx.branch,warehouse__in=ctx.locations(),operation="receive" if kind=="purchase_return" else "sale").exclude(followups__operation="reverse").order_by("-pk"),
        "variants":variants,"is_return":kind in RETURNS,"shop_wallets":settings.SHOP_WALLETS_ENABLED,"is_sale":kind in {"sale_return","exchange"}})


def detail_page(request,ctx,row,error=None):
    origin = row.warehouse.branch_id==ctx.branch.pk
    steps = []
    if row.state=="draft" and origin and ctx.allows(GRANTS["approve"]) and row.creator_id!=request.user.pk:
        steps += ["approve","reject"]
    if row.state in {"draft","approved"} and origin and (ctx.allows(GRANTS["approve"]) or row.creator_id==request.user.pk):
        steps.append("cancel")
    if (row.state=="approved" and origin and ctx.allows(GRANTS["post"])
            and (row.payload.get("payout") != "card" or ctx.owner)):
        steps.append("dispatch" if row.kind=="transfer" else "post")
    if row.state=="dispatched":
        if row.destination.branch_id==ctx.branch.pk and ctx.allows(GRANTS["receive"]):
            steps.append("receive")
        if origin and ctx.allows(GRANTS["recall"]):
            steps.append("recall")
    preview = None
    if row.kind in RETURNS and row.state in {"approved","draft"}:
        try:
            with localcontext() as precision:
                precision.prec=50
                lines = allocate(row)
                total = sum(l["net"]+l["tax"] for l in lines)
                due = account_due(row.source) if row.kind=="purchase_return" else outstanding(row.source.receipt)
                applied = min(total,due)
                exchange = min(total-applied,Decimal(row.payload.get("replacement",{}).get("expected",0)))
                preview = {"total":total,"applied":applied,"exchange":exchange,"payout":total-applied-exchange,"lines":lines}
        except ValidationError as exc:
            error = error or exc.messages
    return render(request,"corrections/detail.html",{"ctx":ctx,"row":row,"label":KINDS[row.kind],"steps":steps,"preview":preview,
        "key":uuid4(),"error":error,"shifts":own_shifts(ctx,request.user).filter(closed=None),
        "history":row.actions.select_related("document","actor","document__settlement").order_by("pk")})


@login_required
def detail(request,business,branch,pk):
    ctx = scope(request.user,request.session,business,branch)
    return detail_page(request,ctx,get_object_or_404(visible(ctx),pk=pk))


@login_required
@require_POST
def transition(request,business,branch,pk,name):
    data = {"key":request.POST.get("key")}
    if name == "post" and request.POST.get("card_verified") == "on":
        data["card_verified"] = True
    if name == "post" and request.POST.get("wallet_reference"):
        data["wallet_reference"] = request.POST["wallet_reference"]
    if name=="post" and request.POST.get("shift"):
        data["shift"] = request.POST["shift"]
    try:
        command(request.user,request.session,business,branch,name,data,pk)
    except (ValidationError,serializers.ValidationError) as exc:
        ctx = scope(request.user,request.session,business,branch)
        return detail_page(request,ctx,get_object_or_404(visible(ctx),pk=pk),getattr(exc,"detail",None) or exc.messages)
    return redirect("correction-detail",business,branch,pk)


@api_view(["POST"])
def api(request,business,branch,pk=None,name="create"):
    try:
        action = command(request.user,request.session,business,branch,name,request.data,pk)
    except KeyConflict as exc:
        return error_response("idempotency_conflict",exc.messages[0],409)
    except ValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc
    return Response({"request":action.request_id,"state":action.state,"document":action.document_id,"action":action.pk})


@api_view(["GET"])
def sheet(request,business,branch,pk):
    ctx = scope(request.user,request.session,business,branch)
    return Response({"cutoff_token":count_sheet(ctx,request.user,pk)})


@api_view(["GET"])
def eligible(request,business,branch,pk):
    ctx = scope(request.user,request.session,business,branch)
    source = get_object_or_404(Document.objects.filter(warehouse__in=ctx.locations(),operation__in=["sale","receive"]).exclude(followups__operation="reverse"),
                               business=ctx.business,branch=ctx.branch,pk=pk)
    used = dict(source.return_allocations.values_list("variant_id").annotate(total=Sum("qty")))
    if source.operation=="sale":
        original = [(line["variant"],Decimal(line["qty"])) for line in source.receipt.snapshot["lines"]]
    else:
        original = source.movements.values_list("variant_id","qty")
    return Response({"warehouse":source.warehouse_id,"lines":[{"variant":pk,"qty":str(qty-used.get(pk,0))}
                    for pk,qty in original if qty>used.get(pk,0)]})
