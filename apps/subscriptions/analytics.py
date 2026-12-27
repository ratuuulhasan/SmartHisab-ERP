"""Operator-only SaaS measures. Never mix tenant journals or sandbox attempts into cash."""
from collections import Counter, defaultdict
from datetime import timedelta
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Sum
from django.utils import timezone

from apps.signup.acquisition import metrics
from apps.tenants.models import Business
from .billing import operator
from .models import ConfirmedRefund, Coverage, Invoice, Payment
from .policy import audit, term_policy
from .retention import monthly_retention


@transaction.atomic
def record_refund(actor, payment, reference, amount, confirmed):
    operator(actor)
    receipt = Payment.objects.select_for_update().filter(pk=payment, status="verified").first()
    if not receipt or not confirmed:
        raise ValidationError("Check the verified payment and external confirmation.")
    # Direct service callers must follow the same rules as the operator form.
    if not isinstance(reference, str):
        raise ValidationError("Check the external refund reference.")
    reference = ConfirmedRefund._meta.get_field("reference").clean(reference.strip(), None).upper()
    amount = ConfirmedRefund._meta.get_field("amount").clean(amount, None)
    refunds = ConfirmedRefund.objects.filter(payment=receipt)
    prior = refunds.filter(reference=reference, amount=amount).first()
    if prior:
        return prior
    if amount <= 0 or amount + refunds.aggregate(total=Sum("amount", default=0))["total"] > receipt.amount:
        raise ValidationError("Refund exceeds the remaining verified amount or is not positive.")
    row, created = ConfirmedRefund.objects.get_or_create(reference=reference, defaults={
        "amount": amount, "payment": receipt, "recorded_by": actor})
    if not created:
        raise ValidationError("This refund reference is already recorded.")
    audit(actor, receipt.invoice.business, "subscription.refund_recorded", row.pk)
    return row


def snapshot(actor, now):
    operator(actor)
    terms = Coverage.objects.filter(starts__lte=now).select_related(
        "edition", "invoice__price").order_by("business_id", "-starts", "-pk").distinct("business_id")
    latest = {term.business_id: term for term in terms}
    states = Counter()
    monthly = defaultdict(Decimal)
    paid = set()
    for pk, active, cancelled in Business.objects.values_list("pk", "active", "account__cancelled").iterator():
        term = latest.get(pk)
        state = "cancelled" if cancelled else "suspended" if not active else term_policy(term, now).state
        states[state] += 1
        if state == "paid":
            paid.add(pk)
            invoice = getattr(term, "invoice", None)
            if invoice and invoice.status == "paid":
                monthly[invoice.currency] += (invoice.total - invoice.setup_fee) / invoice.price.months
    return states, monthly, paid


def report(actor):
    now = timezone.now()
    start = now - timedelta(days=30)
    states, monthly, paid = snapshot(actor, now)
    opening = set(Coverage.objects.filter(kind="paid", starts__lte=start, ends__gt=start)
                  .values_list("business_id", flat=True))
    lost = len(opening - paid)
    totals = defaultdict(Counter)
    segments = defaultdict(Counter)
    for currency, value in monthly.items():
        totals[currency].update(mrr=value, arr=value * 12)
    for row in Invoice.objects.filter(status="open").values("currency").annotate(n=Count("pk"), value=Sum("total")):
        totals[row["currency"]].update(outstanding=row["value"], invoices=row["n"])

    verified = Payment.objects.filter(status="verified")
    window = verified.filter(reviewed_at__range=(start, now))
    for rows, prefix, field in (
        (window, "invoice__", "gross"),
        (ConfirmedRefund.objects.filter(recorded__range=(start, now)), "payment__invoice__", "refunds"),
    ):
        fields = [prefix + path for path in ("currency", "price__edition__package__name",
                                              "business__settings__sector", "business__application__sector")]
        for currency, plan, sector, original, amount in rows.values_list(*fields).annotate(value=Sum("amount")):
            for bucket in (totals[currency], segments["Plan", plan, currency],
                           segments["Business type", sector or original or "Unspecified", currency]):
                bucket[field] += amount
                bucket["net"] += amount if field == "gross" else -amount

    new = window.exclude(invoice__business_id__in=verified.filter(reviewed_at__lt=start)
                         .values("invoice__business_id")).values("invoice__business_id").distinct().count()
    return {
        **monthly_retention(actor, now),
        "start": start, "now": now, "registered": sum(states.values()), "trials": states["trial"],
        "active": states["paid"], "expired": states["expired"], "grace": states["grace"],
        "new": new, "renewals": window.count() - new, "conversion": metrics(actor)[0],
        "failed": Payment.objects.filter(status="rejected", reviewed_at__range=(start, now)).count(),
        "lost": lost, "opening": len(opening), "churn": Decimal(100) * lost / len(opening) if opening else None,
        "totals": sorted(totals.items()), "segments": sorted(segments.items()),
    }
