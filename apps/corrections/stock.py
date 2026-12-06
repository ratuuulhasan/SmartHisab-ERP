from decimal import Decimal, ROUND_HALF_UP
from django.core.exceptions import ValidationError
from django.shortcuts import get_object_or_404

from apps.catalogue.models import Variant
from apps.trading.models import Balance, Movement
from apps.trading.services import entry, money, move

MICRO = Decimal(".000001")


def stock_item(business,pk):
    return get_object_or_404(Variant,business=business,pk=pk,product__kind__in=["simple","variable"])


def balance(warehouse,variant):
    return Balance.objects.select_for_update().filter(business=warehouse.business,warehouse=warehouse,variant=variant).first()


def cutoff(warehouse,variant):
    return Movement.objects.filter(warehouse=warehouse,variant=variant).order_by("-pk").values_list("pk",flat=True).first() or 0


def movement(doc,v,qty,value):
    if qty:
        move(doc,v,qty,value,(value / qty).quantize(MICRO,rounding=ROUND_HALF_UP),0)


def issue(doc,v,qty):
    current = balance(doc.warehouse,v)
    if not current or current.qty < qty:
        raise ValidationError(f"Insufficient stock for {v.sku}.")
    value = current.issue_cost(qty)
    movement(doc,v,-qty,-value)
    return value


def plan(req,action):
    if action in {"receive","recall"}:
        dispatch = req.actions.get(name="dispatch").document
        return [(m.variant,-m.qty,-m.value) for m in dispatch.movements.select_related("variant").order_by("variant_id")]
    changes = []
    for line in req.payload["lines"]:
        v = stock_item(req.business,line["variant"])
        qty = Decimal(line["qty"])
        current = balance(req.warehouse,v)
        if action=="dispatch":
            qty = -qty
        if req.kind=="count":
            if cutoff(req.warehouse,v)!=line["cutoff"]:
                raise ValidationError(f"{v.sku} moved since the count. Cancel and recount.")
            qty -= Decimal(line["book"])
        if qty < 0:
            if not current or current.qty < -qty:
                raise ValidationError(f"Insufficient stock for {v.sku}.")
            changes.append((v,qty,-current.issue_cost(-qty)))
        elif qty > 0:
            if current and current.qty:
                cost = current.average
            elif "unit_cost" in line:
                cost = Decimal(line["unit_cost"])
            else:
                raise ValidationError(f"Supply a unit cost for the first stock of {v.sku}.")
            value = money(qty*cost)
            changes.append((v,qty,value))
    return changes


def post_stock(doc,action,changes):
    for v,qty,value in changes:
        movement(doc,v,qty,value)
        if action=="dispatch":
            entry(doc,"Stock in transit","Stock",-value)
        elif action in {"receive","recall"}:
            entry(doc,"Stock","Stock in transit",value)
        elif qty < 0:
            entry(doc,"Stock loss","Stock",-value)
        else:
            entry(doc,"Stock","Stock gain",value)
