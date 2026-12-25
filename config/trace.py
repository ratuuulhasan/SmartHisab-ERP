"""Operational references only. Keep payloads, identifiers from clients and exceptions out."""
from contextvars import ContextVar
import logging

from django.db import transaction

request_id = ContextVar("audit_request_id", default=None)
logger = logging.getLogger("smarthisab.operations.trace")

# Only registered model events may add fields to the production formatter.
FIELDS = {
    "tenants.accessevent": ("access", None),
    "subscriptions.event": ("platform", None),
    "integrations.job": ("integrations", "state"),
    "engagement.delivery": ("messages", "state"),
    "subscriptions.sandboxattempt": ("sandbox", "state"),
    "subscriptions.expirynotice": ("reminders", "delivery"),
    "accounting.expensedraft": ("expenses", None),
}
QUEUES = {"integrations", "messages", "sandbox", "reminders", "expenses"}
OUTCOMES = {
    "committed", "pending", "running", "review", "done", "blocked", "waiting",
    "checking", "matched", "failed", "cancelled", "suppressed", "sent", "sending",
    "portal", "queued", "uncertain", "unconfigured", "simulated", "attention", "clear",
}
WARNINGS = {"review", "blocked", "failed", "uncertain", "unconfigured", "attention"}


def record(stream, outcome, row=None, *, actor=None, business=None, count=None, using=None):
    if outcome not in OUTCOMES:
        return
    level = logging.WARNING if outcome in WARNINGS else logging.INFO
    if not logger.isEnabledFor(level):
        return
    fields = {"stream": stream, "outcome": outcome, "trace_id": request_id.get(),
              "row_id": row, "actor_id": actor, "business": business, "count": count}

    def publish():
        try:
            logger.log(level, "operation", extra=fields)
        except Exception:
            # A failed sink must not turn a committed payment into a retry.
            pass

    transaction.on_commit(publish, using=using)


def saved(sender, instance, created, raw, using, update_fields, **kwargs):
    if raw:
        return
    stream, field = FIELDS[sender._meta.label_lower]
    if not created and (not field or (update_fields is not None and field not in update_fields)):
        return
    data = vars(instance)
    record(stream, data.get(field) if field else "committed", instance.pk,
           actor=data.get("actor_id"), business=data.get("business_id"), using=using)
