from dataclasses import dataclass
from datetime import datetime, timedelta

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Exists, Sum
from django.utils import timezone

from apps.tenants.models import Branch, Business, Membership, Warehouse
from .models import Account, Coverage, Event, MeterEvent, PlatformSettings


class MaintenancePaused(PermissionDenied):
    """A temporary write pause, distinct from lost membership or permission."""


def maintenance_active():
    return PlatformSettings.objects.filter(pk=1, maintenance=True).exists()


@dataclass(frozen=True)
class Policy:
    state: str
    term: Coverage | None
    next_check: datetime | None = None

    @property
    def workspace_writable(self):
        return self.permits(mode="write") and not maintenance_active()

    def permits(self, feature=None, mode="read"):
        if not self.term or self.state in ("cancelled", "suspended", "pending"):
            return False
        if feature and feature not in self.term.edition.features:
            return False
        if self.state == "expired":
            return {"read": self.term.edition.expired_read, "export": self.term.edition.expired_export}.get(mode, False)
        return mode in ("read", "write", "export")


def policy(business, at=None):
    at = at or timezone.now()
    cancelled = Account.objects.filter(business=business, cancelled=True)
    # Read cancellation and current coverage at the same statement snapshot.
    term = (Coverage.objects.filter(business=business, starts__lte=at)
            .annotate(account_cancelled=Exists(cancelled))
            .select_related("edition__package").order_by("-starts", "-pk").first()) if business.active else None
    is_cancelled = term.account_cancelled if term is not None else cancelled.exists()
    if is_cancelled:
        return Policy("cancelled", None)
    if not business.active:
        return Policy("suspended", None)
    return term_policy(term, at)


def term_policy(term, at):
    if not term:
        return Policy("pending", None)
    if term.ends is None or at < term.ends:
        return Policy(term.kind, term, term.ends)
    grace_end = term.ends + timedelta(days=term.edition.grace_days)
    if at < grace_end:
        return Policy("grace", term, grace_end)
    return Policy("expired", term)


def require_access(business, feature=None, mode="read"):
    current = policy(business)
    if mode == "write" and maintenance_active():
        raise MaintenancePaused("Platform maintenance is in progress.")
    if not current.permits(feature, mode):
        raise PermissionDenied("Your subscription does not allow this action.")
    return current


def audit(actor, business, action, detail):
    Event.objects.create(actor=actor, business=business, action=action, detail=str(detail)[:250])


def refresh(business, at=None):
    # Caller holds the business row lock.
    current = policy(business, at)
    account = Account.objects.get(business=business)
    if account.state != current.state:
        audit(None, business, "subscription.transition", f"{account.state} -> {current.state}")
    account.state = current.state
    account.next_check = current.next_check
    account.save(update_fields=["state", "next_check"])
    return current


def trial_available(settings, at):
    return bool(settings and not settings.maintenance and settings.trial_id
                and settings.trial.sellable and settings.trial.published <= at
                and settings.trial.trial_days > 0)


def onboard(business, *, trial_edition=None, self_service=False):
    Account.objects.create(business=business)
    settings = PlatformSettings.objects.select_related("trial").filter(pk=1).first()
    if settings and settings.maintenance:
        raise MaintenancePaused("Platform maintenance is in progress.")
    start = timezone.now()
    if self_service:
        from apps.signup.models import Offer
        from django.conf import settings as config
        if (config.REQUIRE_VERIFIED_TRIAL or config.SIGNUP_VERIFY_PHONE or Offer.objects.exists()
                or Coverage.objects.filter(business__owner=business.owner, kind="trial").exists()):
            return
    edition = trial_edition or (settings.trial if trial_available(settings, start) else None)
    if edition:
        if not edition.sellable or edition.published > start or not edition.trial_days:
            raise ValidationError("Trial unavailable.")
        Coverage.objects.create(business=business, edition=edition, kind="trial", starts=start,
                                ends=start + timedelta(days=edition.trial_days))
        refresh(business, start)


def check_mutation(ctx, action, values, target):
    current = require_access(ctx.business, {"role": "team", "member": "team"}.get(action, action), "write")
    limits = current.term.edition.limits
    if action == "member" and values["active"]:
        members = Membership.objects.filter(business=ctx.business, active=True)
        if not members.filter(user__email=values["email"].strip().lower()).exists():
            check_limit(limits, "users", members.count() + 1)
    if not target and action in ("branch", "warehouse"):
        model, key = (Branch, "branches") if action == "branch" else (Warehouse, "warehouses")
        check_limit(limits, key, model.objects.filter(business=ctx.business).count() + 1)


def check_limit(limits, resource, proposed):
    maximum = limits.get(resource)
    if maximum is not None and proposed > maximum:
        label = "POS sales this term" if resource == "usage_units" else resource
        raise ValidationError(f"The subscription limit for {label} is {maximum}.")


def usage(business, current):
    if not current.term:
        return []
    events = MeterEvent.objects.filter(business=business)
    counts = {
        "users": Membership.objects.filter(business=business, active=True).count(),
        "branches": Branch.objects.filter(business=business).count(),
        "warehouses": Warehouse.objects.filter(business=business).count(),
        "storage_bytes": events.filter(resource="storage_bytes").aggregate(n=Sum("delta"))["n"] or 0,
        "usage_units": events.filter(resource="usage_units", coverage=current.term).aggregate(n=Sum("delta"))["n"] or 0,
    }
    return [(resource, amount, current.term.edition.limits.get(resource)) for resource, amount in counts.items()]


@transaction.atomic
def meter(business, resource, delta, key):
    """Internal producer contract. Call inside the transaction storing the tenant object."""
    business = Business.objects.select_for_update().get(pk=business.pk)
    if resource not in ("storage_bytes", "usage_units") or not isinstance(delta, int) or not delta:
        raise ValidationError("Invalid metered resource change.")
    if resource == "usage_units" and delta < 0:
        raise ValidationError("Usage must be positive.")
    current = require_access(business, mode="write")
    existing = MeterEvent.objects.filter(business=business, key=key).first()
    if existing:
        if (existing.resource, existing.delta) != (resource, delta):
            raise ValidationError("Meter key conflict.")
        return existing
    events = MeterEvent.objects.filter(business=business, resource=resource)
    if resource == "usage_units":
        events = events.filter(coverage=current.term)
    if resource == "usage_units" and resource not in current.term.edition.limits:
        return MeterEvent.objects.create(business=business, coverage=current.term, key=key, resource=resource, delta=delta)
    proposed = (events.aggregate(n=Sum("delta"))["n"] or 0) + delta
    if proposed < 0:
        raise ValidationError("Stored bytes cannot be negative.")
    if delta > 0:
        check_limit(current.term.edition.limits, resource, proposed)
    return MeterEvent.objects.create(business=business, coverage=current.term, key=key, resource=resource, delta=delta)
