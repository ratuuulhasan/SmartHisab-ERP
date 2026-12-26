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


def validate_loss(warehouse, data):
    """Validate the exact lots before review and again inside the posting lock."""
    from django.db.models import Q, Sum
    from django.utils import timezone
    from apps.industry.models import Identity, Tracking
    from apps.industry.policy import TRACE, enabled
    from apps.industry.tracking import prepare, finish
    from apps.subscriptions.policy import require_access
    from apps.trading.models import Document

    business = warehouse.business
    expiry = data["loss_kind"] == "expiry"
    draft = Document(business=business, warehouse=warehouse)
    prepare(draft, data.get("tracking"))
    tracked = {rule.variant_id: rule for rule in Tracking.objects.filter(
        variant__business=business, variant_id__in=[row["variant"] for row in data["lines"]]
    ).select_related("variant")}
    if tracked:
        require_access(business, TRACE, "write")
        if TRACE not in enabled(business):
            raise ValidationError("Tracking must be enabled for this stock.")
    for row in data["lines"]:
        rule = tracked.get(row["variant"])
        if expiry and (not rule or rule.mode != "batch"):
            raise ValidationError("Select a batch-tracked product for expiry.")
        if not rule:
            continue
        rows = draft.trace_input.pop(rule.variant.sku.upper(), [])
        codes = {code for code, _, _ in rows}
        if len(codes) != len(rows) or sum(q for _, q, _ in rows) != -Decimal(row["qty"]):
            raise ValidationError("Identify the exact lost quantities by batch or serial number.")
        lots = {lot.code: lot for lot in Identity.objects.filter(
            business=business, variant=rule.variant, code__in=codes
        ).annotate(available=Sum("trace__delta", filter=Q(trace__document__warehouse=warehouse)))}
        for code, qty, supplied in rows:
            lot = lots.get(code)
            if (not lot or (lot.available or 0) < qty or (supplied and supplied != lot.expiry)
                    or (rule.mode != "batch" and qty != 1)):
                raise ValidationError("Check the identifier, date and available quantity in this warehouse.")
            if expiry and (not lot.expiry or lot.expiry >= timezone.localdate()):
                raise ValidationError("Only batches past their recorded expiry date can be written off as expired.")
    finish(draft)
