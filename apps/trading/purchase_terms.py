"""Receipt-only calculations. Called inside the existing Decimal posting context."""
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.utils.translation import get_language


def invalid(en, bn):
    raise ValidationError(bn if get_language() == "bn" else en)


def price_receipt(data, lines, money):
    rate = data.get("vat_rate", Decimal(0))
    costs, terms = [], {}
    subtotal = vat = Decimal(0)
    for spec, (variant, qty, cost, gross) in zip(data["lines"], lines, strict=True):
        if spec["variant"] != variant.pk:
            raise ValidationError("Receipt lines changed during pricing.")
        discount = spec.get("discount", Decimal(0))
        percent = spec.get("discount_percent", Decimal(0))
        if discount and percent:
            invalid("Choose only one discount per item.", "প্রতি পণ্যে টাকা বা শতাংশে ছাড় দিন, দুটো একসঙ্গে নয়।")
        if percent:
            discount = money(gross * percent / 100)
        if discount > gross:
            invalid("Discount exceeds the received line value.", "ছাড়ের অঙ্ক ওই পণ্যের মোট দামের চেয়ে বেশি।")
        net = gross - discount
        subtotal += net
        target = money(subtotal * rate / 100)
        if rate or discount or percent:
            terms[variant.pk] = {
                "gross": str(gross), "discount": str(discount), "discount_percent": str(percent),
                "net": str(net), "vat_rate": str(rate), "input_vat": str(target - vat),
            }
        vat = target
        costs.append((variant, qty, cost, net))
    return costs, terms, subtotal, vat
