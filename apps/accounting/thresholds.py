"""Owner stock alert settings. Never change quantities or stock ledger rows."""
from decimal import Decimal

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.db.models import OuterRef, Q, Subquery
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods

from apps.catalogue.models import Kind, Product
from apps.subscriptions.policy import require_access
from apps.tenants.models import AccessEvent
from apps.trading.models import StockThreshold
from .services import scope


class Limit(forms.Form):
    minimum = forms.DecimalField(required=False, min_value=Decimal(0), max_digits=18, decimal_places=6)
    previous = forms.DecimalField(required=False, min_value=Decimal(0), max_digits=18, decimal_places=6)


def products(ctx):
    return Product.objects.filter(business=ctx.business, active=True, kind__in=(Kind.SIMPLE, Kind.VARIABLE))


def owner_scope(request, business, branch, *, write=False):
    ctx = scope(request.user, request.session, business, branch, lock=write, snapshot=True)
    if not ctx.owner:
        raise PermissionDenied
    for feature in ("catalogue", "warehouse", "purchasing"):
        require_access(ctx.business, feature, "write" if write else "read")
    if write:
        require_access(ctx.business, "accounting", "write")
    return ctx


@transaction.atomic
def update(request, business, branch, warehouse_id, product_id, form):
    ctx = owner_scope(request, business, branch, write=True)
    warehouse = get_object_or_404(ctx.locations(), pk=warehouse_id)
    product = get_object_or_404(products(ctx), pk=product_id)
    rows = StockThreshold.objects.filter(business=ctx.business, warehouse=warehouse, product=product)
    current = rows.select_for_update().first()
    value = None if request.POST.get("clear") == "yes" else form.cleaned_data["minimum"]
    old = current.minimum if current else None
    if old == value:
        return True
    if old != form.cleaned_data["previous"]:
        return False
    if value is None:
        target = current.pk
        current.delete()
    else:
        saved, _ = StockThreshold.objects.update_or_create(
            business=ctx.business, product=product, warehouse=warehouse, defaults={"minimum": value})
        target = saved.pk
    AccessEvent.objects.create(business=ctx.business, actor=request.user,
                               action="stock.limit.clear" if value is None else "stock.limit.save",
                               target_id=target)
    return True


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def settings(request, business, branch):
    ctx = owner_scope(request, business, branch)
    warehouses = ctx.locations().order_by("name", "pk")
    warehouse_id = request.GET.get("warehouse")
    if warehouse_id and not valid_id(warehouse_id):
        raise PermissionDenied
    warehouse = get_object_or_404(warehouses, pk=warehouse_id) if warehouse_id else warehouses.first()
    error = ""
    if request.method == "POST":
        product = request.POST.get("product")
        if not warehouse_id or not valid_id(product) or "minimum" not in request.POST:
            raise PermissionDenied
        form = Limit(request.POST)
        if not form.is_valid() or (form.cleaned_data["minimum"] is None and request.POST.get("clear") != "yes"):
            error = "invalid"
        elif not update(request, business, branch, warehouse.pk, product, form):
            error = "conflict"
        else:
            return redirect(request.get_full_path() + "#product-" + product)
    search = request.GET.get("q", "").strip()[:120]
    rows = products(ctx).select_related("unit").order_by("name", "pk")
    if search:
        rows = rows.filter(Q(name__icontains=search) | Q(variants__sku__icontains=search)).distinct()
    limits = StockThreshold.objects.filter(business=ctx.business, warehouse=warehouse, product_id=OuterRef("pk"))
    page = Paginator(rows.annotate(limit=Subquery(limits.values("minimum")[:1])), 20).get_page(request.GET.get("page"))
    return render(request, "accounting/thresholds.html", {
        "ctx": ctx, "warehouse": warehouse, "warehouses": warehouses, "page": page,
        "search": search, "error": error, "writable": ctx.subscription.workspace_writable,
    }, status=409 if error == "conflict" else 400 if error else 200)


def valid_id(value):
    return value and value.isascii() and value.isdecimal() and len(value) <= 19 and int(value) < 2**63
