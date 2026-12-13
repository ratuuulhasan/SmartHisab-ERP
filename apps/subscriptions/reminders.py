"""Durable subscription notices and optional owner email."""
from datetime import timedelta
from smtplib import SMTPException

from django.core.mail import send_mail
from django.db import transaction
from django.db.models import Exists, F, OuterRef, Q
from django.utils import timezone

from .billing import lock_business
from .models import BillingProfile, Coverage, ExpiryNotice
from .policy import audit

DEFAULT_DAYS = (7, 3, 1, 0)
OPTIONS = (30, 14, *DEFAULT_DAYS)


def eligible(days, now):
    # A lead of one is the final 24 hours. Zero begins at the actual cutoff.
    end = now + timedelta(days=days)
    preference = Q(business__billingprofile__reminder_days__contains=[days])
    if days in DEFAULT_DAYS:
        preference |= Q(business__billingprofile__isnull=True)
    later = Coverage.objects.filter(business_id=OuterRef("business_id"), starts__gt=OuterRef("starts"))
    return Coverage.objects.filter(preference, ~Exists(later), starts__lte=now,
        ends__gt=end - timedelta(days=1), ends__lte=end, business__active=True,
        business__account__cancelled=False, business__owner__is_active=True,
        business__membership__user=F("business__owner"), business__membership__active=True)


def schedule(limit, now):
    count = 0
    for days in reversed(OPTIONS):
        issued = ExpiryNotice.objects.filter(coverage_id=OuterRef("pk"), days=days)
        due = eligible(days, now).filter(~Exists(issued)).order_by("ends", "pk")
        for pk, business_id in list(due.values_list("pk", "business_id")[:limit-count]):
            with transaction.atomic():
                shop = lock_business(business_id)
                if not eligible(days, now).filter(pk=pk, business=shop).exists():
                    continue
                email = BillingProfile.objects.filter(business=shop, email_reminders=True).exists()
                notice, created = ExpiryNotice.objects.get_or_create(coverage_id=pk, days=days,
                    defaults={"delivery": "queued" if email else "portal", "created": now})
                if created:
                    audit(None, shop, "expiry.notice", notice.pk)
                    count += 1
            if count >= limit:
                return count
    return count


def deliver_one(now):
    # Do not automatically resend an ambiguous SMTP handoff after a crash.
    with transaction.atomic():
        item = (ExpiryNotice.objects.select_for_update(skip_locked=True, of=("self",))
                .select_related("coverage__business__owner").filter(delivery="queued").order_by("pk").first())
        if not item:
            return False
        shop = item.coverage.business
        if (not eligible(item.days, now).filter(pk=item.coverage_id,
                business__billingprofile__email_reminders=True).exists() or not shop.owner.email):
            item.delivery = "suppressed"
            item.save(update_fields=["delivery"])
            return True
        item.claimed, item.delivery = now, "sending"
        item.save(update_fields=["claimed", "delivery"])
    cutoff = timezone.localtime(item.coverage.ends).strftime("%Y-%m-%d %H:%M %Z")
    try:
        sent = send_mail("SmartHisab subscription reminder",
            f"Business #{shop.pk} coverage {'ends' if item.days else 'ended'} at {cutoff}. "
            "Open Subscription and support to review your renewal and grace period.",
            None, [shop.owner.email])
    except (SMTPException, OSError, ValueError):
        sent = 0
    with transaction.atomic():
        item.delivery = "sent" if sent == 1 else "review"
        item.save(update_fields=["delivery"])
        audit(None, shop, "expiry." + item.delivery, item.pk)
    return True
