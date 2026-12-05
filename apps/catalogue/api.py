from collections.abc import Mapping

from django.db.models import Prefetch
from rest_framework import serializers
from rest_framework.decorators import api_view
from rest_framework.pagination import PageNumberPagination
from rest_framework.response import Response
from . import services
from .forms import identifier
from .models import Product
from .selectors import Filters, products, variant_data, variants
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404


def active(request):
    return services.context(request.user, request.session, request.session.get("business"))


def product_data(ctx, product):
    return {"id":product.pk, "name":product.name, "kind":product.kind, "unit_id":product.unit_id,
            "category_id":product.category_id, "brand_id":product.brand_id, "active":product.active,
            "variants":[variant_data(ctx, v) for v in product.items]}


def filters(request, ctx):
    form = Filters(request.query_params, ctx)
    if not form.is_valid():
        raise serializers.ValidationError(form.errors)
    return form.cleaned_data


def mutate(request, ctx, action, payload, pk=None):
    if not isinstance(payload, Mapping):
        raise serializers.ValidationError("Expected an object.")
    if action == "patch":
        if set(payload) - {"name", "brand", "category", "active", "business_id", "branch_id"}:
            raise serializers.ValidationError("Only product metadata can be patched.")
        if "active" in payload and payload["active"] not in (True, False, "true", "false"):
            raise serializers.ValidationError({"active": "Expected a boolean."})
    if str(ctx.business.pk) != str(request.data.get("business_id")):
        raise serializers.ValidationError({"business_id":"Identify the active business."})
    branch = request.data.get("branch_id")
    form, row = services.change(request.user, request.session, ctx.business.pk, str(branch or ""),
                                action, payload, target=pk)
    if row is None:
        raise serializers.ValidationError(form.errors)
    return row


@api_view(["GET","POST"])
def collection(request):
    ctx = active(request)
    if request.method == "POST":
        row = mutate(request, ctx, "create", request.data)
        return Response({"id": row.pk}, status=201)
    f = filters(request, ctx)
    rows = products(ctx, f).prefetch_related(Prefetch("variants", queryset=variants(ctx, f["group"], f["quantity"] or 1), to_attr="items"))
    pager = PageNumberPagination()
    pager.page_size = 25
    return pager.get_paginated_response([product_data(ctx, p) for p in pager.paginate_queryset(rows, request)])


@api_view(["GET","PATCH"])
def resource(request, pk):
    ctx = active(request)
    if request.method == "PATCH":
        row = mutate(request, ctx, "patch", request.data, pk)
        return Response({"id":row.pk})
    product = services.fetch(Product, ctx, pk)
    product.items = variants(ctx).filter(product=product)
    return Response(product_data(ctx, product))


@api_view(["GET"])
def lookup(request):
    ctx = active(request)
    f = filters(request, ctx)
    try:
        code = identifier(request.query_params.get("code","").strip())
    except ValidationError as exc:
        raise serializers.ValidationError({"code":exc.messages}) from exc
    row = get_object_or_404(variants(ctx, f["group"], f["quantity"] or 1), barcode=code, product__active=True)
    return Response({"product_id":row.product_id, "name":row.product.name, **variant_data(ctx,row)})
