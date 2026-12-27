from datetime import timedelta
import secrets

from django.conf import settings
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from . import billing
from .gateways import Mismatch, Retry, available, digest
from .models import Account, Invoice, SandboxAttempt, SandboxEvent
from .policy import audit, maintenance_active


def verifiable(invoice):
    return (invoice.status == "open" and invoice.currency == "BDT" and invoice.business.active
            and not Account.objects.get(business=invoice.business).cancelled
            and not invoice.payment_set.filter(status="pending").exists())


def eligible(invoice):
    return verifiable(invoice) and not maintenance_active()


@transaction.atomic
def reserve(user, session, pk, target, provider):
    if session.get("business") != pk:
        raise PermissionDenied
    billing.owner(user, pk)
    shop = billing.lock_business(pk)
    billing.owner(user, pk)
    invoice = get_object_or_404(Invoice, pk=target, business=shop)
    adapter = available(pk).get(provider)
    if not adapter or not eligible(invoice):
        raise PermissionDenied
    attempt, created = SandboxAttempt.objects.get_or_create(invoice=invoice, provider=provider, defaults={
        "reference": secrets.token_hex(14), "merchant": digest(adapter.store),
        "due": timezone.now() + timedelta(minutes=2)})
    if created:
        audit(user, shop, "sandbox.reserved", attempt.pk)
    return attempt, adapter, created


def start(user, session, pk, target, provider):
    attempt, adapter, created = reserve(user, session, pk, target, provider)
    if not created:
        return None
    try:
        return adapter.checkout(attempt)
    except (Mismatch, Retry, ValueError):
        # Never repeat ambiguous external initiation. Query the original reference.
        SandboxAttempt.objects.filter(pk=attempt.pk, state="waiting").update(reason="initiation uncertain")
        return None


@transaction.atomic
def notify(provider, merchant, reference, identity, fingerprint):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise PermissionDenied
    attempt = get_object_or_404(SandboxAttempt.objects.select_for_update(of=("self",)), provider=provider,
                                invoice__business_id=int(settings.SUBSCRIPTION_SANDBOX_BUSINESS),
                                reference=reference, merchant=digest(merchant))
    event, created = SandboxEvent.objects.get_or_create(identity=digest(provider + ":" + identity),
        defaults={"attempt": attempt, "digest": fingerprint})
    if event.attempt_id != attempt.pk or event.digest != fingerprint:
        raise ValidationError("Conflicting event")
    if created:
        if attempt.state == "waiting":
            attempt.due = timezone.now()
            attempt.save(update_fields=["due", "updated"])
        audit(None, attempt.invoice.business, "sandbox.notification", event.pk)


@transaction.atomic
def requeue(actor, pk):
    billing.operator(actor)
    attempt = get_object_or_404(SandboxAttempt.objects.select_for_update(), pk=pk)
    if (attempt.state not in ("review", "failed", "cancelled") or not eligible(attempt.invoice)
            or attempt.provider not in available(attempt.invoice.business_id)):
        raise PermissionDenied
    attempt.state, attempt.reason, attempt.tries, attempt.due = "waiting", "", 0, timezone.now()
    attempt.save()
    audit(actor, attempt.invoice.business, "sandbox.requeue", pk)


@transaction.atomic
def claim():
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        return None
    now = timezone.now()
    candidates = SandboxAttempt.objects.select_for_update(skip_locked=True).filter(
        due__lte=now, state__in=["waiting", "checking"])
    # Native verification may execute a payment. Retain its queue position and retry budget.
    if maintenance_active():
        candidates = candidates.exclude(provider="bkash")
    attempt = candidates.order_by("due", "pk").first()
    if not attempt:
        return None
    attempt.state = "checking"
    attempt.tries += 1
    attempt.due = now + timedelta(minutes=2)
    attempt.save()
    return attempt


def reconcile_one():
    attempt = claim()
    if not attempt:
        return False
    invoice = attempt.invoice
    adapter = available(invoice.business_id).get(attempt.provider)
    reference = ""
    try:
        if not adapter or not verifiable(invoice) or attempt.tries > 5:
            state, reason = "review", "scope, configuration or lease"
        else:
            state, reference = adapter.verify(attempt)
            reason = ""
    except Retry:
        state, reason = ("waiting" if attempt.tries < 5 else "review"), "pending or unavailable"
    except (Mismatch, ValueError, TypeError, KeyError):
        state, reason = "review", "provider mismatch"
    with transaction.atomic():
        shop = billing.lock_business(invoice.business_id)
        current = SandboxAttempt.objects.select_for_update().get(pk=attempt.pk)
        if current.state != "checking" or current.due != attempt.due:
            return True
        if not verifiable(current.invoice):
            state, reason, reference = "review", "invoice or account unavailable", ""
        current.due = timezone.now() + timedelta(minutes=2 ** attempt.tries) if state == "waiting" else None
        current.state, current.reason, current.transaction_hash = state, reason, reference
        try:
            with transaction.atomic():
                current.save()
        except IntegrityError as exc:
            if getattr(getattr(exc.__cause__, "diag", None), "constraint_name", "") != "sandbox_transaction_once":
                raise
            current.state, current.reason, current.transaction_hash = "review", "duplicate transaction", ""
            current.save()
        audit(None, shop, "sandbox." + current.state, current.pk)
    return True
