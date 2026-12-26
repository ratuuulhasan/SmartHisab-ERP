from decimal import Decimal

from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.shortcuts import get_object_or_404
from rest_framework import serializers

from apps.catalogue.selectors import selling_price, variants
from apps.trading.models import Contact
from apps.trading.services import money
from apps.onboarding.models import Progress


def currency(**kwargs):
    return serializers.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal(0), **kwargs)


class Item(serializers.Serializer):
    def to_internal_value(self, data):
        attrs = super().to_internal_value(data)
        if set(data) - set(self.fields):
            raise serializers.ValidationError("Unexpected sale line fields.")
        return attrs

    variant = serializers.IntegerField(min_value=1)
    qty = serializers.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"))
    discount = currency(default=Decimal("0.00"))


class Cart(serializers.Serializer):
    tracking = serializers.CharField(max_length=16000, required=False)
    promotion = serializers.RegexField(r"^[A-Za-z0-9-]+$",max_length=40,required=False)
    lines = Item(many=True, allow_empty=False, max_length=100)
    discount = currency(default=Decimal("0.00"))
    customer = serializers.IntegerField(min_value=1, allow_null=True, default=None)
    notes = serializers.CharField(max_length=500, allow_blank=True, default="")

    def validate_lines(self, rows):
        if len({row["variant"] for row in rows}) != len(rows):
            raise serializers.ValidationError("Combine duplicate variants.")
        return sorted(rows, key=lambda row: row["variant"])


class WalletInput(serializers.Serializer):
    card = currency(required=False)
    wallet = serializers.ChoiceField(choices=("bkash", "nagad"), required=False)
    wallet_amount = currency(required=False)
    wallet_fee = currency(required=False)
    wallet_reference = serializers.RegexField(r"^[A-Za-z0-9_-]{4,64}$", required=False)


class Checkout(Cart, WalletInput):
    credit = currency(required=False)
    key = serializers.UUIDField()
    shift = serializers.IntegerField(min_value=1)
    cash = currency(default=Decimal("0.00"))
    bank = currency(default=Decimal("0.00"))
    expected = currency()
    draft = serializers.IntegerField(min_value=1, required=False)
    revision = serializers.IntegerField(min_value=1, required=False)

    def validate(self, data):
        if ("draft" in data) != ("revision" in data):
            raise serializers.ValidationError("Supply the saved cart and revision together.")
        return data


class Collection(WalletInput):
    key = serializers.UUIDField()
    shift = serializers.IntegerField(min_value=1)
    invoice = serializers.IntegerField(min_value=1)
    cash = currency(default=Decimal("0.00"))
    bank = currency(default=Decimal("0.00"))


def validated(serializer, raw):
    form = serializer(data=raw)
    form.is_valid(raise_exception=True)
    if set(raw) - set(form.fields):
        raise ValidationError("Unexpected input fields.")
    return form.validated_data


def price_cart(ctx, data):
    customer = None
    if data["customer"]:
        customer = get_object_or_404(Contact.objects.select_related('price_group'), business=ctx.business, customer=True, pk=data["customer"])
    if (data["discount"] or any(item["discount"] for item in data["lines"])) and not ctx.allows("pos.discount"):
        raise PermissionDenied("Discount permission is required.")
    rows = []
    subtotal = Decimal(0)
    default_tax = Progress.objects.filter(business=ctx.business).only("rate", "inclusive").first()
    # Fetch eligible tiers once, then apply each line's own quantity.
    quantities = {item["variant"]: item["qty"] for item in data["lines"]}
    items = variants(ctx, group=customer.price_group if customer else None,
                     quantity=max(quantities.values())).filter(
        product__active=True, pk__in=quantities).select_related("product__producttax")
    by_id = {v.pk: v for v in items}
    if len(by_id) != len(quantities):
        raise Http404
    for item in data["lines"]:
        v = by_id[item["variant"]]
        price = selling_price(v, quantity=item["qty"])
        gross = money(price * item["qty"])
        base = gross - item["discount"]
        if base < 0:
            raise ValidationError("Line discount exceeds the extended price.")
        tax = getattr(v.product, "producttax", None)
        if not tax or tax.business_id != ctx.business.pk:
            tax = default_tax
        rows.append({"variant":v.pk, "sku":v.sku, "name":v.product.name, "kind":v.product.kind,
                     "options": {s.option.attribute.name:s.option.name for s in v.attributes},
                     "qty":item["qty"], "price":price, "gross":gross, "discount":item["discount"],
                     "base":base, "minimum":money(v.minimum * item["qty"]),
                     "rate":tax.rate if tax else Decimal(0), "inclusive":bool(tax and tax.inclusive)})
        subtotal += base
    invoice_discount = data["discount"]
    if data.get("promotion"):
        from apps.engagement.benefits import discount
        invoice_discount += discount(ctx,data["promotion"],customer,subtotal)
    if invoice_discount > subtotal:
        raise ValidationError("Invoice discount exceeds the subtotal.")
    cumulative = allocated = Decimal(0)
    for row in rows:
        cumulative += row["base"]
        target = money(invoice_discount * cumulative / subtotal) if subtotal else Decimal(0)
        row["invoice_discount"] = target - allocated
        allocated = target
        discounted = row.pop("base") - row["invoice_discount"]
        if discounted < row.pop("minimum"):
            raise ValidationError("Discounted price is below the minimum selling price.")
        if row["inclusive"]:
            net = money(discounted * 100 / (100 + row["rate"]))
            tax = discounted - net
        else:
            net = discounted
            tax = money(net * row["rate"] / 100)
        row.update(net=net, tax=tax, total=money(net + tax))
    return customer, rows, money(sum(row["total"] for row in rows))
