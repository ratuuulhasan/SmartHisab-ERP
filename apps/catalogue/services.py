from io import BytesIO
from uuid import uuid4

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from PIL import Image, ImageOps, UnidentifiedImageError

from apps.subscriptions.policy import meter, require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from . import forms
from .models import Attribute, Brand, Category, Component, Kind, Option, PriceGroup, PriceRule, Product, ProductImage, Selection, Unit, Variant

MASTERS = {"category": Category, "brand": Brand, "group": PriceGroup, "attribute": Attribute,
           "option": Option, "unit": Unit}


def context(user, session, business_id, grant="product.view", mode="read", *, lock=False):
    ctx = resolve(user, session, lock=lock)
    if ctx.business.pk != business_id or not ctx.allows("product.view") or not ctx.allows(grant):
        raise PermissionDenied
    require_access(ctx.business, "catalogue", mode)
    return ctx


def fetch(model, ctx, pk):
    return get_object_or_404(model, business=ctx.business, pk=pk)


def save(row):
    row.full_clean()
    row.save()
    return row


def validate_variant(ctx, kind, data, product=None, current=None):
    options = list(data["options"])
    axes = {v.attribute_id for v in options}
    if (kind == Kind.VARIABLE) != bool(options) or len(options) != len(axes) or len(options) > 10:
        raise ValidationError("Variable products require one value for each of 1–10 distinct attributes. Other types use no attributes.")
    signature = ",".join(str(k) for k in sorted(v.pk for v in options))
    if product:
        first = product.variants.order_by("pk").first()
        if first and set(first.selections.values_list("option__attribute_id", flat=True)) != axes:
            raise ValidationError("Match the attribute set used by the first variant.")
        if product.variants.exclude(pk=current).filter(combination=signature).exists():
            raise ValidationError("This product already has that variant combination.")
    rows = Variant.objects.filter(business=ctx.business).exclude(pk=current)
    if rows.filter(sku=data["sku"]).exists() or rows.filter(barcode=data["barcode"]).exists():
        raise ValidationError("SKU or barcode is already used in this business.")
    return signature, options


def component_rows(ctx, data):
    if (data["kind"] == Kind.COMBO) != bool(data["components"]):
        raise ValidationError("A combo requires components. Other product types cannot contain components.")
    result = []
    for sku, qty in data["components"]:
        variant = Variant.objects.filter(business=ctx.business, sku=sku, product__active=True,
                                        product__kind__in=[Kind.SIMPLE, Kind.VARIABLE]).first()
        if not variant:
            raise ValidationError(f"Component {sku} must be an active stock item in this business.")
        result.append((variant, qty))
    return result


def write_variant(ctx, product, data, existing=None):
    signature, options = validate_variant(ctx, product.kind, data, product, existing.pk if existing else None)
    row = existing or Variant(business=ctx.business, product=product)
    for key in ("sku", "barcode", "retail", "minimum", "cost"):
        if key in data:
            setattr(row, key, data[key])
    if existing and row.rules.filter(amount__lt=row.minimum).exists():
        raise ValidationError("Existing price rules fall below this minimum.")
    row.combination = signature
    save(row)
    row.selections.all().delete()
    Selection.objects.bulk_create([Selection(business=ctx.business, variant=row, option=opt) for opt in options])
    return row


def form_for(ctx, action, *args, **kwargs):
    if action == "remove-image":
        return forms.RemovalForm(*args, **kwargs)
    if action in ("category","brand","group","attribute"):
        return forms.NameForm(*args, **kwargs)
    if action == "image":
        return forms.ImageForm(*args, **kwargs)
    cls = {"option": forms.OptionForm, "unit": forms.UnitForm, "create": forms.NewProductForm,
           "edit": forms.EditProductForm, "variant": forms.VariantForm, "edit-variant": forms.VariantForm,
           "price": forms.PriceForm, "edit-price": forms.PriceForm, "components": forms.ComponentsForm}[action]
    return cls(*args, ctx=ctx, **kwargs)


def action_grant(action):
    if action in ("price", "edit-price", "group"):
        return "product.price"
    return "product.edit"


@transaction.atomic
def change(user, session, business_id, expected_branch, action, data, files=None, target=None):
    ctx = context(user, session, business_id, action_grant(action), "write", lock=True)
    if expected_branch != str(session.get("branch") or ""):
        raise PermissionDenied("Active branch changed. Reload the page.")
    if action == "patch":
        product = fetch(Product, ctx, target)
        merged = {"name":product.name,"category":product.category_id,"brand":product.brand_id,"active":product.active}
        merged.update({key:data.get(key) for key in merged if key in data})
        action, data = "edit", merged
    form = form_for(ctx, action, data, files)
    if not form.is_valid():
        return form, None
    try:
        with transaction.atomic():
            result = _apply(ctx, action, form.cleaned_data, target)
    except ValidationError as exc:
        form.add_error(None, " ".join(exc.messages))
        return form, None
    AccessEvent.objects.create(business=ctx.business, actor=user, action=f"product.{action}", target_id=result.pk)
    return form, result


def _apply(ctx, action, data, target):
    if action in MASTERS:
        return save(MASTERS[action](business=ctx.business, **data))
    if action == "create":
        components = component_rows(ctx, data)
        product = save(Product(business=ctx.business, **{k: data[k] for k in ("name","kind","unit","brand","category")}))
        write_variant(ctx, product, data)
        Component.objects.bulk_create([Component(business=ctx.business, product=product, variant=v, quantity=q)
                                      for v,q in components])
        return product
    if action == "edit":
        product = fetch(Product, ctx, target)
        if not data["active"] and Component.objects.filter(variant__product=product, product__active=True).exists():
            raise ValidationError("Archive or update the active combos that use this product first.")
        if data["active"] and product.components.filter(variant__product__active=False).exists():
            raise ValidationError("All components must be active before this combo can be activated.")
        for key in ("name","category","brand","active"):
            setattr(product, key, data[key])
        return save(product)
    if action == "variant":
        product = fetch(Product, ctx, target)
        if product.kind != Kind.VARIABLE:
            raise ValidationError("Only variable products accept additional variants.")
        return write_variant(ctx, product, data)
    if action == "edit-variant":
        variant = fetch(Variant, ctx, target)
        return write_variant(ctx, variant.product, data, variant)
    if action == "price":
        return write_rule(ctx, fetch(Variant, ctx, target), data)
    if action == "edit-price":
        rule = fetch(PriceRule, ctx, target)
        check_price_scope(ctx, rule)
        return write_rule(ctx, rule.variant, data, rule)
    if action == "components":
        product = get_object_or_404(Product, pk=target, business=ctx.business, kind=Kind.COMBO)
        parts = component_rows(ctx, {"kind":product.kind, **data})
        product.components.all().delete()
        Component.objects.bulk_create([Component(business=ctx.business, product=product, variant=v, quantity=q) for v,q in parts])
        return product
    if action == "image":
        product = fetch(Product, ctx, target)
        jpeg = image_bytes(data["image"])
        meter(ctx.business, "storage_bytes", len(jpeg), uuid4())
        return ProductImage.objects.create(business=ctx.business, product=product, jpeg=jpeg, alt=data["alt"])
    if action == "remove-image":
        row = fetch(ProductImage, ctx, target)
        product = row.product
        meter(ctx.business, "storage_bytes", -len(row.jpeg), uuid4())
        row.delete()
        return product
    raise ValueError("Unknown catalogue command")


def check_price_scope(ctx, rule):
    if rule.branch_id and rule.branch_id != (ctx.branch.pk if ctx.branch else None):
        raise PermissionDenied
    if not rule.branch_id and not ctx.owner:
        raise PermissionDenied


def write_rule(ctx, variant, data, existing=None):
    branch = ctx.branch if data["scope"] == "branch" else None
    if data["scope"] == "branch" and not branch:
        raise ValidationError("Select a branch first.")
    if not ctx.owner and not branch:
        raise PermissionDenied("Only the owner can set prices for all branches.")
    if data["amount"] < variant.minimum or (data["ends"] and data["ends"] <= data["starts"]):
        raise ValidationError("Check the minimum selling price and effective dates.")
    rows = variant.rules.filter(branch=branch, group=data["group"], min_quantity=data["min_quantity"])
    rows = rows.filter(Q(ends__isnull=True) | Q(ends__gt=data["starts"]))
    if data["ends"]:
        rows = rows.filter(starts__lt=data["ends"])
    if rows.exclude(pk=existing.pk if existing else None).exists():
        raise ValidationError("A rule for this tier and scope already covers those dates.")
    row = existing or PriceRule(business=ctx.business, variant=variant)
    row.branch = branch
    for field in ("group","min_quantity","amount","starts","ends"):
        setattr(row, field, data[field])
    return save(row)


def image_bytes(upload):
    if upload.size > 5 * 1024**2:
        raise ValidationError("Image exceeds 5 MiB.")
    try:
        with Image.open(upload, formats=["JPEG", "PNG", "WEBP"]) as source:
            if source.width * source.height > 8_000_000 or getattr(source, "is_animated", False):
                raise ValidationError("Use a still image of at most 8 megapixels.")
            source.load()
            frame = ImageOps.exif_transpose(source).convert("RGB")
            frame.thumbnail((1600, 1600))
            output = BytesIO()
            frame.save(output, format="JPEG", quality=85)
            return output.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError, UnidentifiedImageError) as exc:
        raise ValidationError("Upload a valid JPEG, PNG or WebP image.") from exc
