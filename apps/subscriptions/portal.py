from math import ceil
from uuid import uuid4

from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.utils import timezone

from . import billing, support
from .models import Account, BillingProfile, Coverage, ExpiryNotice, Feature, Price, Ticket
from .plans import compare
from .policy import audit
from .reminders import DEFAULT_DAYS, OPTIONS


def preferences(business):
    profile = BillingProfile.objects.filter(business=business).first()
    if not profile:
        return {"reminder_days": DEFAULT_DAYS}
    return {key: getattr(profile, key) for key in ("name", "address", "reminder_days", "email_reminders")}


def locked_owner(user, pk):
    billing.owner(user, pk)
    shop = billing.lock_business(pk)
    billing.owner(user, pk)
    if Account.objects.get(business=shop).cancelled:
        raise PermissionDenied
    return shop


@transaction.atomic
def update(user, pk, values):
    shop = locked_owner(user, pk)
    days = sorted(set(values["reminder_days"]), reverse=True)
    if not set(days).issubset(OPTIONS):
        raise PermissionDenied
    row = BillingProfile(business=shop, name=values["name"], address=values["address"],
                         reminder_days=days, email_reminders=values["email_reminders"])
    row.clean_fields(exclude=["reminder_days"])
    BillingProfile.objects.update_or_create(business=shop, defaults={
        "name": row.name, "address": row.address, "email_reminders": row.email_reminders,
        "reminder_days": days})
    audit(user, shop, "billing.preferences", pk)


@transaction.atomic
def cancel_request(user, pk, reason):
    shop = locked_owner(user, pk)
    subject = "Subscription cancellation request"
    row = Ticket.objects.filter(business=shop, subject=subject, closed=False).first()
    billing.recurring(user, pk, None, 0)
    if not row:
        row = support.ticket(user, pk, {"subject": subject, "body": reason})
        audit(user, shop, "subscription.cancel_requested", row.pk)
    return row


def details(business, terms):
    now = timezone.now()
    account = Account.objects.select_related("renewal_price__edition__package").get(business=business)
    term = terms.term
    upcoming = list(Coverage.objects.filter(business=business, starts__gt=now)
                    .select_related("edition__package").order_by("starts", "pk"))
    last = upcoming[-1] if upcoming else term
    days = max(0, ceil((term.ends - now).total_seconds() / 86400)) if term and term.ends else None
    return {
        "account": account, "upcoming": upcoming, "last": last, "days": days, "now": now,
        "features": [label for key, label in Feature.choices if terms.permits(key, "read")],
        "writable": terms.workspace_writable,
        "notices": ExpiryNotice.objects.filter(coverage__business=business)
                    .select_related("coverage__edition__package").order_by("-created")[:6],
    }


def choices(last):
    prices = Price.objects.filter(edition__sellable=True, edition__published__lte=timezone.now()
        ).select_related("edition__package").order_by("edition__package__name", "months", "currency")
    for price in prices:
        kind, changes = compare(last.edition if last else None, price.edition)
        yield price, kind, changes, uuid4()
