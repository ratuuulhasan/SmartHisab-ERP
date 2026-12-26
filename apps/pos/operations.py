from decimal import localcontext
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers

from apps.catalogue.models import Product
from .models import ProductTax, Register, SavedCart, Shift
from .pricing import Cart, currency, price_cart, validated
from .services import audit, own_shifts, scope, shift_cash, snapshot


class NewRegister(serializers.Serializer):
    warehouse = serializers.IntegerField(min_value=1)
    name = serializers.CharField(max_length=80)
    prefix = serializers.SlugField(max_length=16, default="INV")


class TaxRule(serializers.Serializer):
    product = serializers.IntegerField(min_value=1)
    rate = serializers.DecimalField(max_digits=6, decimal_places=3, min_value=0, max_value=100)
    inclusive = serializers.BooleanField(default=False)


class OpenShift(serializers.Serializer):
    register = serializers.IntegerField(min_value=1)
    opening = currency()


class CloseShift(serializers.Serializer):
    shift = serializers.IntegerField(min_value=1)
    counted = currency()


class SaveCart(serializers.Serializer):
    cart = Cart()
    kind = serializers.ChoiceField(choices=["held","quote","order"])
    label = serializers.CharField(max_length=100)
    draft = serializers.IntegerField(min_value=1, required=False)
    revision = serializers.IntegerField(min_value=1, required=False)


@transaction.atomic
def operate(user,session,business,branch,op,raw):
    ctx = scope(user,session,business,branch,True,"pos.setup" if op in {"register","tax"} else "pos.sell")
    form = {"register":NewRegister,"tax":TaxRule,"open":OpenShift,"close":CloseShift,"save":SaveCart}[op]
    data = validated(form,raw)
    if op == "register":
        warehouse = get_object_or_404(ctx.locations(),pk=data["warehouse"])
        if Register.objects.filter(warehouse=warehouse,name=data["name"]).exists():
            raise ValidationError("Register already exists at this warehouse.")
        row = Register.objects.create(business=ctx.business,warehouse=warehouse,name=data["name"],prefix=data["prefix"])
    elif op == "tax":
        product = get_object_or_404(Product,business=ctx.business,pk=data["product"])
        row,_ = ProductTax.objects.update_or_create(business=ctx.business,product=product,
                                                   defaults={"rate":data["rate"],"inclusive":data["inclusive"]})
    elif op == "open":
        register = get_object_or_404(Register,business=ctx.business,warehouse__in=ctx.locations(),pk=data["register"])
        if Shift.objects.filter(business=ctx.business,cashier=user,closed=None).exists() or Shift.objects.filter(register=register,closed=None).exists():
            raise ValidationError("Cashier or register already has an open shift.")
        row = Shift.objects.create(business=ctx.business,cashier=user,register=register,opening=data["opening"])
    elif op == "close":
        row = get_object_or_404(own_shifts(ctx,user).select_for_update(),pk=data["shift"],closed=None)
        if row.walletrequest_set.filter(status="pending").exists():
            raise ValidationError("Ask the owner to review pending wallet payments before closing.")
        row.expected = shift_cash(row)
        row.counted = data["counted"]
        row.closed = timezone.now()
        row.save(update_fields=["expected","counted","closed"])
    else:
        with localcontext() as precision:
            precision.prec = 50
            _,lines,total = price_cart(ctx,data["cart"])
        payload = snapshot({"cart":data["cart"], "lines":lines,"total":total})
        if "draft" in data:
            row = get_object_or_404(SavedCart,business=ctx.business,branch=ctx.branch,cashier=user,pk=data["draft"])
            if row.invoice_id or row.revision != data.get("revision"):
                raise ValidationError("Saved cart has changed.")
            if row.kind == "order" and data["kind"] != "order":
                raise ValidationError("A confirmed order must remain an order.")
            row.revision += 1
        else:
            row = SavedCart(business=ctx.business,branch=ctx.branch,cashier=user)
        row.kind,row.label,row.payload = data["kind"],data["label"],payload
        row.save()
    audit(ctx,user,op,row.pk)
    return row
