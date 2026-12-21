"""Stock workspace selectors. The caller has resolved trade.view and purchasing."""
from datetime import timedelta

from django import forms
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db.models import Exists, F, OuterRef, Prefetch, Q, Sum, Value
from django.db.models.functions import Coalesce
from django.utils import timezone

from apps.catalogue.models import Kind, Selection, Variant
from apps.industry.models import Trace
from apps.industry.policy import TRACE, enabled
from apps.subscriptions.policy import policy
from .models import Balance, StockThreshold


class Filters(forms.Form):
    warehouse = forms.IntegerField(required=False, min_value=1, max_value=2**63 - 1)
    q = forms.CharField(max_length=160, required=False)
    stock = forms.ChoiceField(choices=[(k, k) for k in ("items", "low", "expiry")])


def low_stock(ctx, locations, variants):
    # Match by product first. A search for one size must not change the total.
    products = variants.filter(product__active=True, product__kind__in=[Kind.SIMPLE, Kind.VARIABLE]).values("product_id")
    limits = StockThreshold.objects.filter(business=ctx.business, warehouse__in=locations, product_id__in=products)
    balances = Balance.objects.filter(business=ctx.business, warehouse__in=locations,
                                      variant__business=ctx.business, variant__product_id__in=products)
    fields = ("item", "place", "unit", "available", "minimum", "product_key", "store_key")
    configured = limits.annotate(
        item=F("product__name"), place=F("warehouse__name"), unit=F("product__unit__name"),
        product_key=F("product_id"), store_key=F("warehouse_id"),
        available=Coalesce(balances.filter(warehouse_id=OuterRef("warehouse_id"),
                           variant__product_id=OuterRef("product_id")).order_by().values("warehouse_id")
                           .annotate(total=Sum("qty")).values("total"), 0,
                           output_field=Balance._meta.get_field("qty")),
    ).filter(available__lte=F("minimum")).values(*fields)
    empty = balances.filter(~Exists(limits.filter(warehouse_id=OuterRef("warehouse_id"),
                             product_id=OuterRef("variant__product_id")))).values(
        item=F("variant__product__name"), place=F("warehouse__name"), unit=F("variant__product__unit__name"),
        product_key=F("variant__product_id"), store_key=F("warehouse_id"),
    ).annotate(available=Sum("qty"), minimum=Value(None, output_field=StockThreshold._meta.get_field("minimum"))
               ).filter(available=0).values(*fields)
    return configured.union(empty, all=True).order_by("available", "item", "product_key", "store_key")


def stock_context(request, ctx):
    plan = policy(ctx.business)
    can_catalogue = ctx.allows("product.view") and plan.permits("catalogue")
    alerts = can_catalogue and ctx.allows("warehouse.view") and plan.permits("warehouse")
    expiry = alerts and ctx.allows("industry.trace") and plan.permits(TRACE) and TRACE in enabled(ctx.business)
    locations = ctx.locations()
    result = dict(ctx=ctx, locations=locations, alerts=alerts, expiry=expiry, catalogue=can_catalogue,
                  corrections=ctx.allows("correct.request") and plan.permits("corrections", "write"),
                  opening=ctx.allows("stock.open") and plan.permits("purchasing", "write"))
    filters = Filters(request.GET)
    if not filters.is_valid():
        return result
    data = filters.cleaned_data
    if data["warehouse"]:
        locations = locations.filter(pk=data["warehouse"])
        if not locations.exists():
            raise PermissionDenied
    kind = data["stock"]
    if (kind == "low" and not alerts) or (kind == "expiry" and not expiry):
        raise PermissionDenied
    variants = Variant.objects.filter(business=ctx.business, product__business=ctx.business)
    if term := data["q"]:
        match = Q(sku__icontains=term)
        if can_catalogue:
            match |= Q(product__name__icontains=term) | Q(barcode__icontains=term)
        variants = variants.filter(match)
    if kind == "low":
        rows = low_stock(ctx, locations, variants)
    elif kind == "expiry":
        today = timezone.localdate()
        result["today"] = today
        rows = Trace.objects.filter(
            identity__business=ctx.business, identity__variant__in=variants, document__business=ctx.business,
            document__branch=ctx.branch, document__warehouse__in=locations, document__postingevent__isnull=False,
            identity__expiry__lte=today + timedelta(days=30),
        ).values("identity_id", "document__warehouse_id", "document__warehouse__name", "identity__variant__sku",
                 "identity__variant__product__name", "identity__code", "identity__expiry").annotate(
                     remaining=Sum("delta")).filter(remaining__gt=0).order_by(
                     "identity__expiry", "identity_id", "document__warehouse_id")
    else:
        rows = Balance.objects.filter(business=ctx.business, warehouse__in=locations, variant__in=variants
                 ).select_related("warehouse", "variant").order_by("variant__sku", "warehouse__name", "pk")
        if can_catalogue:
            selections = Selection.objects.filter(business=ctx.business).select_related("option__attribute")
            rows = rows.select_related("variant__product__unit").prefetch_related(
                Prefetch("variant__selections", queryset=selections, to_attr="attributes"))
    result["page"] = Paginator(rows, 25).get_page(request.GET.get("page"))
    return result
