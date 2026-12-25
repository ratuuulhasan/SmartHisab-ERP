"""Aggregate platform diagnostics. Never read request data, job payloads or host logs."""
from datetime import timedelta
from time import perf_counter

from django.db import connection, transaction
from django.db.models import Q, Sum
from django.utils import timezone

from apps.accounting.models import ExpenseSchedule
from apps.engagement.models import Delivery
from apps.integrations.models import Job
from .models import ExpiryNotice, HealthSample, SandboxAttempt

QUEUES = ("integrations", "messages", "reminders", "sandbox", "expenses")
LIMITS = {"monitor": timedelta(minutes=30), "backup": timedelta(hours=26), "restore": timedelta(days=90)}
ERRORS = ("http500", "http502", "http503", "http504", "other5xx")


def queue_counts(now, minutes=30, *, expenses=True):
    cutoff = now - timedelta(minutes=minutes)
    results = {
        "integrations": Job.objects.filter(
            Q(state__in=["blocked", "review"]) | Q(state="running", ready__lt=now)
            | Q(state="pending", ready__lt=cutoff)).count(),
        "messages": Delivery.objects.filter(
            Q(state__in=["failed", "uncertain", "unconfigured"]) | Q(state="sending", claimed__lt=cutoff)
            | (Q(state="pending", due__lt=cutoff) &
               (Q(next_attempt__isnull=True) | Q(next_attempt__lt=cutoff)))).count(),
        "reminders": ExpiryNotice.objects.filter(
            Q(delivery="review") | Q(delivery="sending", claimed__lt=cutoff)
            | Q(delivery="queued", created__lt=cutoff)).count(),
        "sandbox": SandboxAttempt.objects.filter(
            Q(state="review") | Q(state__in=["waiting", "checking"], due__lt=cutoff)).count(),
    }
    if expenses:
        # Do not count outstanding owner decisions as job failures.
        results["expenses"] = ExpenseSchedule.objects.filter(
            active=True, business__active=True, next_due__lt=timezone.localdate(now)).count()
    return results


@transaction.atomic
def _store(kind, count, now, *, hourly=False):
    # One week of reusable hourly slots. Checkpoints keep only the latest outcome.
    start = now.replace(minute=0, second=0, microsecond=0) if hourly else now
    slot = int(start.timestamp() // 3600) % 168 if hourly else 0
    row, created = HealthSample.objects.select_for_update().get_or_create(
        kind=kind, slot=slot, defaults={"started": start, "seen": now, "count": count})
    if created or row.started > start:
        return
    if hourly and row.started == start:
        # Queue snapshots are peaks, not a sum of repeated observations.
        count = row.count + count if kind in ERRORS else max(count, row.count)
    row.count, row.started, row.seen = count, start, max(now, row.seen)
    row.save(update_fields=["started", "seen", "count"])


def record_http(status):
    kind = f"http{status}"
    _store(kind if kind in ERRORS else "other5xx", 1, timezone.now(), hourly=True)


@transaction.atomic
def record_monitor(counts, now):
    for key in QUEUES:
        if counts[key]:
            _store(key, counts[key], now, hourly=True)
    _store("monitor", sum(counts.values()), now)


def record_recovery(kind, failed):
    if kind not in {"backup", "restore"}:
        raise ValueError("Unknown recovery checkpoint")
    _store(kind, int(failed), timezone.now())


def summary(now):
    current = queue_counts(now)
    marks = {row.kind: row for row in HealthSample.objects.filter(kind__in=LIMITS)}
    checkpoints = []
    for kind, age in LIMITS.items():
        row = marks.get(kind)
        if not row:
            status = "unknown"
        elif row.seen > now or now - row.seen > age:
            status = "stale"
        elif row.count:
            status = "attention" if kind == "monitor" else "failed"
        else:
            status = "reported"
        checkpoints.append({"kind": kind, "status": status, "seen": row.seen if row else None,
                            "last_failed": bool(row and row.count)})
    since = now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=23)
    errors = HealthSample.objects.filter(kind__in=ERRORS, started__gte=since, seen__lte=now)
    failures = errors.aggregate(n=Sum("count"))["n"] or 0
    return {"checked": now, "queues": current, "pending": sum(current.values()),
            "checkpoints": checkpoints, "errors": failures,
            "attention": bool(failures or any(current.values()) or
                              any(item["status"] != "reported" for item in checkpoints))}


def details():
    start = perf_counter()
    with connection.cursor() as cursor:
        cursor.execute("SELECT 1")
        ok = connection.vendor == "postgresql" and cursor.fetchone()[0] == 1
    elapsed = round((perf_counter() - start) * 1000, 2)
    now = timezone.now()
    recent = HealthSample.objects.filter(kind__in=ERRORS + QUEUES, seen__lte=now,
        started__gte=now.replace(minute=0, second=0, microsecond=0) - timedelta(hours=167)
    ).order_by("-seen", "kind")[:40]
    return {**summary(now), "database_ok": ok, "elapsed": elapsed, "recent": recent}
