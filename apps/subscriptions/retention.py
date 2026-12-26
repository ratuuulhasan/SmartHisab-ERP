"""Read-only calendar-month cohorts for the platform operator."""
from collections import Counter, defaultdict
from datetime import timedelta
from decimal import Decimal

from django.db.models import Count, Min, Q
from django.utils import timezone

from .billing import add_months, operator
from .models import Coverage, Event, Payment

MONTHS = 6
ACTIONS = {"business.activate": "active", "business.suspend": "suspended", "business.cancel": "cancelled"}


def _timeline(rows, field, first):
    # Keep only the last fact before the window, then all changes inside it.
    prior = rows.filter(**{field + "__lt": first}).order_by(
        "business_id", "-" + field, "-pk").distinct("business_id").values("pk")
    return rows.filter(Q(pk__in=prior) | Q(**{field + "__gte": first})).order_by(
        "business_id", field, "pk")


def _payments(starts, now):
    """Count payers, not receipts. A first-time payer can also renew this month."""
    buckets = [Counter() for _ in starts]
    counts = {}
    for i, start in enumerate(starts):
        end = Q(reviewed_at__lt=starts[i+1]) if i+1 < len(starts) else Q()
        counts[f"n{i}"] = Count("pk", filter=Q(reviewed_at__gte=start) & end)
    receipts = Payment.objects.filter(status="verified", reviewed_at__lte=now).values(
        "invoice__business_id").annotate(first=Min("reviewed_at"), **counts)
    for payer in receipts.iterator():
        for i, start in enumerate(starts):
            n = payer[f"n{i}"]
            if n:
                first = int(payer["first"] >= start)
                buckets[i]["first"] += first
                buckets[i]["renewed"] += int(n > first)
    return buckets


def _percent(part, whole):
    return Decimal(100) * part / whole if whole else None


def monthly_retention(actor, now):
    operator(actor)
    current = timezone.localtime(now, timezone.get_default_timezone()).replace(
        day=1, hour=0, minute=0, second=0, microsecond=0)
    with timezone.override(timezone.get_default_timezone()):
        starts = [add_months(current, i) for i in range(1 - MONTHS, 1)]
    # Events exactly at midnight belong to the new month.
    cuts = [day - timedelta(microseconds=1) for day in starts] + [now]
    paid = Coverage.objects.filter(kind="paid", starts__lte=now)
    customers = paid.values("business_id", "business__active", "business__account__cancelled").annotate(
        first=Min("starts"))
    current_access = {}
    first_paid = {}
    for row in customers.iterator():
        pk = row["business_id"]
        first_paid[pk] = row["first"]
        current_access[pk] = ("cancelled" if row["business__account__cancelled"] else
                              "active" if row["business__active"] else "suspended")

    # Default at registration is active. Audit actions, not delayed cron status,
    # determine access at historical boundaries.
    access = defaultdict(lambda: ["active"] * len(cuts))
    events = Event.objects.filter(action__in=ACTIONS, at__lte=now, business_id__in=paid.values("business_id"))
    for pk, at, action in _timeline(events, "at", starts[0]).values_list("business_id", "at", "action").iterator():
        for i, cut in enumerate(cuts):
            if at <= cut:
                access[pk][i] = ACTIONS[action]
    gaps = 0
    for pk, actual in current_access.items():
        gaps += int(access[pk][-1] != actual)
        access[pk][-1] = actual

    active = [set() for _ in cuts]
    terms = Coverage.objects.filter(starts__lte=now, business_id__in=paid.values("business_id"))
    history = _timeline(terms, "starts", starts[0]).values_list("business_id", "starts", "ends", "kind")
    for pk, start, end, kind in history.iterator():
        if pk not in current_access:
            continue
        for i, cut in enumerate(cuts):
            if start <= cut:
                if kind == "paid" and (not end or end > cut) and access[pk][i] == "active":
                    active[i].add(pk)
                else:
                    active[i].discard(pk)

    payments = _payments(starts, now)
    rows = []
    for i, start in enumerate(starts):
        opening, closing = active[i:i+2]
        lost = opening - closing
        gained = closing - opening
        returned = sum(first_paid[pk] < start for pk in gained)
        retained = len(opening & closing)
        rows.append({
            "month": start.date(), "partial": i == MONTHS-1, "opening": len(opening), "closing": len(closing),
            "new_active": len(gained) - returned, "returned": returned,
            "first_payments": payments[i]["first"], "renewed": payments[i]["renewed"],
            "retained": retained, "lost": len(lost),
            "suspended": sum(access[pk][i+1] == "suspended" for pk in lost),
            "cancelled": sum(access[pk][i+1] == "cancelled" for pk in lost),
            "retention": _percent(retained, len(opening)), "churn": _percent(len(lost), len(opening)),
        })
    return {"months": rows[::-1], "history_gaps": gaps}
