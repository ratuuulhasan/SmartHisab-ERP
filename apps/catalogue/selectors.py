from decimal import Decimal
from django import forms
from django.core.exceptions import ValidationError
from django.db.models import Prefetch, Q
from django.utils import timezone
from .models import Brand, Category, Kind, PriceGroup, PriceRule, Product, Selection, Variant


class Filters(forms.Form):
    q = forms.CharField(required=False, max_length=160, label="Name, SKU or barcode")
    kind = forms.ChoiceField(required=False, choices=[("", "All types"), *Kind.choices])
    category = forms.ModelChoiceField(queryset=Category.objects.none(), required=False)
    brand = forms.ModelChoiceField(queryset=Brand.objects.none(), required=False)
    group = forms.ModelChoiceField(queryset=PriceGroup.objects.none(), required=False)
    quantity = forms.DecimalField(required=False, max_digits=18, decimal_places=6, min_value=Decimal(".000001"))
    status = forms.ChoiceField(required=False, choices=[("", "Active"), ("archived", "Archived"), ("all", "All")])

    def __init__(self, data, ctx):
        super().__init__(data)
        for field, model in (("category",Category), ("brand",Brand), ("group",PriceGroup)):
            self.fields[field].queryset = model.objects.filter(business=ctx.business).order_by("name")


def products(ctx, filters):
    rows = Product.objects.filter(business=ctx.business).select_related("category","brand","unit")
    if filters.get("status") != "all":
        rows = rows.filter(active=filters.get("status") != "archived")
    for field in ("kind","category","brand"):
        if filters.get(field):
            rows = rows.filter(**{field: filters[field]})
    if term := filters.get("q"):
        rows = rows.filter(Q(name__icontains=term) | Q(variants__sku__icontains=term)
                           | Q(variants__barcode__icontains=term)).distinct()
    return rows.order_by("name","pk")


def variants(ctx, group=None, quantity=Decimal(1), at=None):
    if quantity <= 0 or (group and group.business_id != ctx.business.pk):
        raise ValidationError("Invalid pricing group or quantity.")
    at = at or timezone.localdate()
    rules = PriceRule.objects.filter(business=ctx.business, min_quantity__lte=quantity, starts__lte=at)
    rules = rules.filter(Q(ends__isnull=True) | Q(ends__gt=at))
    rules = rules.filter(Q(branch__isnull=True) | Q(branch=ctx.branch), Q(group__isnull=True) | Q(group=group))
    # Explicit decisions do not depend on backend-specific NULL sort order.
    options = Selection.objects.filter(business=ctx.business, option__business=ctx.business,
                                       option__attribute__business=ctx.business).select_related("option__attribute").order_by("option__attribute__name")
    return Variant.objects.filter(business=ctx.business, product__business=ctx.business).select_related("product").order_by("sku").prefetch_related(
        Prefetch("rules", queryset=rules, to_attr="applicable_rules"),
        Prefetch("selections", queryset=options, to_attr="attributes"))


def selling_price(variant, *, quantity=None):
    rules = variant.applicable_rules
    if quantity is not None:
        rules = (rule for rule in rules if rule.min_quantity <= quantity)
    best = max(rules, default=None,
               key=lambda r: (r.branch_id is not None, r.group_id is not None, r.min_quantity, r.starts, r.pk))
    return best.amount if best else variant.retail


def variant_data(ctx, variant):
    data = {"id":variant.pk, "sku":variant.sku, "barcode":variant.barcode, "retail":str(variant.retail),
            "price":str(selling_price(variant)), "options":{s.option.attribute.name:s.option.name for s in variant.attributes}}
    if ctx.allows("product.cost"):
        data["cost"] = str(variant.cost) if variant.cost is not None else None
    return data
