from collections import defaultdict
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation
from django.core.exceptions import ValidationError
from django.db.models import Q, Sum
from django.utils import timezone
from apps.subscriptions.policy import require_access
from .models import Identity, Trace, Tracking
from .policy import TRACE, enabled


def prepare(doc, text):
    rows = defaultdict(list)
    for line in (text or "").splitlines():
        if not line.strip():
            continue
        parts = [v.strip() for v in line.split("|")]
        try:
            if len(parts) not in (3, 4):
                raise ValueError
            sku, code, amount = parts[:3]
            qty = Decimal(amount)
            if not sku or not 0 < len(code) <= 80 or not qty.is_finite() or not 0 < qty <= 10**12 or qty.as_tuple().exponent < -6:
                raise ValueError
            expiry = date.fromisoformat(parts[3]) if len(parts) == 4 and parts[3] else None
            rows[sku.upper()].append((code.upper(), qty, expiry))
        except (InvalidOperation, ValueError):
            raise ValidationError("Use SKU | identifier | positive quantity | optional YYYY-MM-DD.")
    doc.trace_input = rows


def finish(doc):
    if getattr(doc, "trace_input", {}):
        raise ValidationError("A tracking row did not match a posted stock line.")


def valid_imei(code):
    if len(code) != 15 or not code.isascii() or not code.isdigit():
        return False
    digits = [int(c) * (2 if i % 2 else 1) for i, c in enumerate(code)]
    return sum(n // 10 + n % 10 for n in digits) % 10 == 0


def stock(identity, warehouse):
    return Trace.objects.filter(identity=identity, document__warehouse=warehouse).aggregate(v=Sum("delta"))["v"] or 0


def sources(doc, variant, source):
    return Trace.objects.filter(document=source, identity__variant=variant).select_related("identity").order_by("pk")


def allocate(doc, variant, signed, movement=None, *, discarded=False):
    rule = Tracking.objects.filter(variant=variant).first()
    if not rule:
        return
    require_access(doc.business, TRACE, "write")
    if TRACE not in enabled(doc.business):
        raise ValidationError("Tracking must be enabled for this stock.")
    rows = getattr(doc, "trace_input", {}).pop(variant.sku.upper(), [])
    origin = getattr(doc, "trace_origin", None) or doc.source
    replay = doc.operation in ("reverse", "transfer_in", "transfer_recall")
    returning = doc.operation in ("sale_return", "purchase_return")
    if replay:
        if rows:
            raise ValidationError("The source movement supplies the identifiers.")
        rows = [(t.identity.code, abs(t.delta), t.identity.expiry) for t in sources(doc, variant, origin)]
    if not rows and signed < 0 and rule.mode == "batch" and not returning:
        remaining = -signed
        lots = Identity.objects.filter(variant=variant).annotate(available=Sum(
            "trace__delta", filter=Q(trace__document__warehouse=doc.warehouse))
        ).filter(available__gt=0).order_by("expiry", "pk")
        if doc.operation == "sale":
            lots = lots.filter(expiry__gte=max(doc.date, timezone.localdate()))
        for lot in lots:
            take = min(remaining, lot.available)
            if take > 0:
                rows.append((lot.code, take, lot.expiry))
                remaining -= take
            if remaining == 0:
                break
    if sum((q for _, q, _ in rows), Decimal(0)) != abs(signed) or len({c for c, _, _ in rows}) != len(rows):
        raise ValidationError(f"Identify exactly {abs(signed)} units of {variant.sku}.")
    for code, qty, expiry in rows:
        identity = Identity.objects.filter(business=doc.business, variant=variant, code=code).first()
        unit = rule.mode != "batch"
        if unit and (qty != 1 or expiry or (rule.mode == "imei" and not valid_imei(code))):
            raise ValidationError("Serialized units require quantity one and a valid identifier.")
        if identity is None:
            if signed < 0 or returning or replay or (not unit and expiry is None):
                raise ValidationError("Unknown identifier or missing batch expiry.")
            if unit and Identity.objects.filter(business=doc.business, unique_unit=True, code=code).exists():
                raise ValidationError("Unit identifier already belongs to this business.")
            identity = Identity.objects.create(business=doc.business, variant=variant, code=code, unique_unit=unit, expiry=expiry)
        elif expiry and expiry != identity.expiry:
            raise ValidationError("Batch expiry differs from the recorded expiry.")
        elif unit and signed > 0 and not (returning or replay):
            last = Trace.objects.filter(identity=identity).select_related("document").order_by("-pk").first()
            allowed_prior = {"receive": {"reverse","purchase_return"}, "opening": {"reverse"},
                             "count": {"count","adjust"}, "adjust": {"count","adjust"}}.get(doc.operation, set())
            if not last or last.delta >= 0 or last.document.operation not in allowed_prior:
                raise ValidationError("Serial already registered. Use its linked return or transfer.")
        if doc.operation == "sale" and identity.expiry and identity.expiry < max(doc.date, timezone.localdate()):
            raise ValidationError("Expired stock cannot be sold.")
        if signed < 0 and stock(identity, doc.warehouse) < qty:
            raise ValidationError("Identifier unavailable at this warehouse.")
        if returning:
            original = sources(doc, variant, origin).filter(identity=identity).aggregate(v=Sum("delta"))["v"] or 0
            used = Trace.objects.filter(document__source=origin, identity=identity).aggregate(v=Sum("returned"))["v"] or 0
            if qty > abs(original) - used:
                raise ValidationError("Identifier exceeds its original return eligibility.")
        Trace.objects.create(identity=identity, document=doc, movement=movement,
            delta=0 if discarded else (qty if signed > 0 else -qty), returned=qty if returning else 0,
            warranty_until=doc.date + timedelta(days=rule.warranty_days) if doc.operation == "sale" and rule.warranty_days else None)
