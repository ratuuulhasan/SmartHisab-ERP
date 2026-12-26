from decimal import localcontext
from collections.abc import Mapping
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import OuterRef, Q
from django.http import Http404
from django.shortcuts import get_object_or_404, render
from django.urls import reverse
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.catalogue.models import Product, ProductImage
from apps.catalogue.stock import can_read_stock, on_hand, options
from apps.catalogue.selectors import selling_price, variants
from apps.subscriptions.policy import policy
from apps.trading.models import Contact, Document
from apps.trading.services import KeyConflict
from config.api_errors import error_response
from .models import Receipt, Register, SavedCart
from django.conf import settings
from .operations import operate
from .pricing import Cart, price_cart, validated
from .services import outstanding, own_shifts, post, scope, shift_cash, snapshot


@login_required
def station(request,business,branch):
    ctx = scope(request.user,request.session,business,branch)
    receipts = Receipt.objects.filter(business=ctx.business, document__in=ctx.documents(Document.objects.all()))
    if not ctx.owner:
        receipts = receipts.filter(document__actor=request.user)
    if request.GET.get("sales") == "1":
        from .history import history
        return render(request, "pos/history.html", history(request, ctx, receipts))
    selected = None
    if "collect" in request.GET:
        if not policy(ctx.business).permits("pos", "write"):
            raise PermissionDenied
        key = request.GET["collect"]
        if not key.isascii() or not key.isdigit() or len(key) > 19 or int(key) >= 2**63:
            raise Http404
        selected = get_object_or_404(receipts.select_related("document"), document_id=key, document__operation="sale")
        selected.balance = outstanding(selected)
        if selected.balance <= 0:
            raise Http404
    shifts = own_shifts(ctx,request.user)
    active = shifts.filter(closed=None).first()
    drafts = SavedCart.objects.filter(
        Q(invoice__isnull=True) | Q(invoice__in=ctx.documents(Document.objects.all())),
        business=ctx.business, branch=ctx.branch, cashier=request.user)
    from apps.onboarding.links import linked_setup
    return render(request,"pos/station.html",{"ctx":ctx,"setup_return":linked_setup(request, ctx, 12),"shop_wallets":settings.SHOP_WALLETS_ENABLED,"selected":selected,"shift":active,"expected":shift_cash(active) if active else None,
        "last":shifts.exclude(closed=None).order_by("-closed").first(), "setup":ctx.allows("pos.setup"),
        "card_enabled":policy(ctx.business).permits("accounting","write"),
        "rewards":policy(ctx.business).permits("rewards","write"),
        "can_credit":ctx.allows("pos.credit"), "can_print":ctx.allows("pos.print"), "discounts":ctx.allows("pos.discount"), "registers":Register.objects.filter(business=ctx.business,warehouse__in=ctx.locations()),
        "warehouses":ctx.locations(),
        "customers":Contact.objects.filter(business=ctx.business,customer=True).order_by("name"),
        "products":Product.objects.filter(business=ctx.business,active=True).order_by("name") if ctx.allows("pos.setup") else [],
        "drafts":Paginator(drafts.order_by("-pk"),25).get_page(request.GET.get("draft_page")),
        "receipts":Paginator(receipts.select_related("document").order_by("-pk"),25).get_page(request.GET.get("invoice_page"))})


@api_view(["GET"])
def lookup(request,business,branch):
    ctx = scope(request.user,request.session,business,branch)
    group = None
    if value := request.query_params.get("customer"):
        pk = serializers.IntegerField(min_value=1, max_value=2**63-1).run_validation(value)
        group = get_object_or_404(Contact.objects.select_related("price_group"),
                                  business=ctx.business, customer=True, pk=pk).price_group
    rows = variants(ctx, group=group).filter(product__active=True)
    if code := request.query_params.get("barcode"):
        rows = rows.filter(barcode__iexact=code.strip())
    elif query := request.query_params.get("q","").strip():
        rows = rows.filter(Q(product__name__icontains=query[:160])|Q(sku__icontains=query[:160])|Q(barcode=query[:160]))
    plan = policy(ctx.business)
    photos = ctx.allows("product.view") and plan.permits("catalogue", "read")
    if photos:
        covers = ProductImage.objects.filter(business=ctx.business, product_id=OuterRef("product_id"))
        rows = rows.annotate(cover=covers.order_by("pk").values("pk")[:1])
    items = list(rows[:40])
    amounts = {}
    if items and can_read_stock(ctx, plan):
        warehouse = own_shifts(ctx, request.user).filter(
            closed=None, register__business=ctx.business
        ).values_list("register__warehouse_id", flat=True).first()
        if warehouse:
            amounts = on_hand(ctx, items, warehouse)
    results = []
    for v in items:
        item = {"variant": v.pk, "sku": v.sku, "name": v.product.name, "price": str(selling_price(v)),
                "options": ", ".join(s.option.name for s in v.attributes), "choices": options(v)}
        if photos and v.cover:
            item["thumbnail"] = reverse("catalogue-image", args=[business, v.cover]) + "?size=pos"
        if v.pk in amounts:
            item["on_hand"] = format(amounts[v.pk], ".6f").rstrip("0").rstrip(".")
        results.append(item)
    return Response(results, headers={"Cache-Control": "private, no-store"})


@api_view(["GET"])
def draft(request,business,branch,pk):
    ctx = scope(request.user,request.session,business,branch)
    row = get_object_or_404(SavedCart,business=ctx.business,branch=ctx.branch,cashier=request.user,pk=pk,invoice=None)
    return Response({"id":row.pk,"revision":row.revision,"label":row.label,"kind":row.kind,**row.payload})


@api_view(["POST"])
def command(request,business,branch,operation):
    try:
        if operation in {"checkout","collect"}:
            data = request.data
            if header := request.headers.get("Idempotency-Key"):
                if not isinstance(data, Mapping) or ("key" in data and str(data["key"]) != header):
                    raise ValidationError("Idempotency key does not match the request.")
                data = data.copy()
                data["key"] = header
            can_print = scope(request.user,request.session,business,branch).allows("pos.print")
            result = post(request.user,request.session,business,branch,
                          "sale" if operation == "checkout" else "collection",data)
            from .models import WalletRequest
            if isinstance(result, WalletRequest):
                return Response({"status": result.status, "request": result.pk,
                                 "url": reverse("pos-wallets", args=[business, branch])},
                                status=202 if result.status == "pending" else 200)
            return Response({"id":result.document_id,"number":result.number,"total":str(result.document.total),
                "due":str(result.due), "can_print":can_print,
                "url":reverse("pos-receipt",args=[business,branch,result.document_id,"80mm"]) if can_print
                      else reverse("pos",args=[business,branch])})
        if operation == "preview":
            ctx = scope(request.user,request.session,business,branch)
            with localcontext() as precision:
                precision.prec = 50
                _,rows,total = price_cart(ctx,validated(Cart,request.data))
            return Response(snapshot({"lines":rows,"total":total,"tax":sum(row["tax"] for row in rows)}))
        if operation not in {"register","tax","open","close","save"}:
            raise Http404
        row = operate(request.user,request.session,business,branch,operation,request.data)
        return Response({"id":row.pk})
    except KeyConflict as exc:
        return error_response("idempotency_conflict",exc.messages[0],409)
    except ValidationError as exc:
        raise serializers.ValidationError(exc.messages) from exc


@login_required
def receipt(request,business,branch,pk,paper):
    ctx = scope(request.user,request.session,business,branch)
    if not ctx.allows("pos.print"):
        raise PermissionDenied
    if paper not in {"58mm","80mm","a4"}:
        raise Http404
    rows = Receipt.objects.filter(business=ctx.business,document__in=ctx.documents(Document.objects.all()))
    if not ctx.owner:
        rows = rows.filter(document__actor=request.user)
    row = get_object_or_404(rows,document_id=pk)
    from apps.industry.models import Trace
    return render(request,"pos/receipt.html",{"row":row,"doc":row.document,"paper":paper,"ctx":ctx,
                                               "identifiers":Trace.objects.filter(document=row.document).select_related("identity__variant"),
                                               "outstanding":outstanding(row),"sizes":["58mm","80mm","a4"]})
