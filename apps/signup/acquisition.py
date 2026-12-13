"""Platform-owned inquiries, attribution and verified trial cohort."""
import re
from decimal import Decimal

from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Count, Exists, OuterRef, Q
from django.shortcuts import get_object_or_404

from apps.subscriptions.billing import operator
from apps.subscriptions.models import Coverage, Payment
from apps.subscriptions.policy import audit
from .models import Application, Referral, SalesLead, SalesNote


def initial(request):
    # An URL hint is never consent. Do not persist it in a cookie or session.
    lead = None
    if request.session.get("sales_inquiry"):
        lead = SalesLead.objects.select_related("referral").filter(
            pk=request.session["sales_inquiry"], tracking_consent=True).first()
    result = {}
    for field, key, limit in (("referral", "ref", 32), ("campaign", "campaign", 50)):
        value = request.GET.get(key, "")
        if value and len(value) <= limit and re.fullmatch(r"[A-Za-z0-9_-]+", value):
            result[field] = value
        elif lead:
            if field == "campaign":
                result[field] = lead.campaign
            elif lead.referral and lead.referral.active:
                result[field] = lead.referral.code
    return result


def attribution(data, signup=False):
    if not data.get("tracking_consent"):
        return {}
    code = data.get("referral")
    if code and not Referral.objects.filter(pk=code.pk, active=True).exists():
        raise ValidationError("Referral is no longer available.")
    fields = dict(referral=code, campaign=data.get("campaign", ""), tracking_consent=True)
    if signup and data.get("lead_session"):
        fields["lead"] = SalesLead.objects.filter(pk=data["lead_session"], tracking_consent=True,
            email=data["email"].lower()).first()
    return fields


@transaction.atomic
def capture(data, source):
    if source not in ("contact", "demo") or not data["consent"]:
        raise ValidationError("Contact permission required.")
    lead = SalesLead.objects.create(**attribution(data), name=data["name"], business_name=data["business_name"],
        email=data["email"].lower(), message=data["message"], kind=data["kind"], source=source)
    audit(None, None, "sales.inquiry", lead.pk)
    return lead


@transaction.atomic
def follow(actor, pk, data):
    operator(actor)
    lead = get_object_or_404(SalesLead.objects.select_for_update(), pk=pk)
    if lead.version != data["version"]:
        raise ValidationError("The inquiry changed. Reload before adding a follow-up.")
    lead.status = data["status"]
    lead.version += 1
    lead.save(update_fields=["status", "version"])
    SalesNote.objects.create(lead=lead, author=actor, note=data["note"])
    audit(actor, None, "sales.follow", pk)


@transaction.atomic
def change_code(actor, data=None, pk=None):
    operator(actor)
    if pk is None:
        code, created = Referral.objects.get_or_create(code=data["code"], defaults={"label": data["label"]})
        if not created:
            raise ValidationError("Code already exists.")
    else:
        code = get_object_or_404(Referral.objects.select_for_update(), pk=pk)
        if not code.active:
            return
        code.active = False
        code.save(update_fields=["active"])
    audit(actor, None, "sales.code_create" if pk is None else "sales.code_disable", code.pk)


def cohort(actor):
    operator(actor)
    trials = Coverage.objects.filter(business_id=OuterRef("business_id"), kind="trial")
    settled = Payment.objects.filter(invoice__business_id=OuterRef("business_id"),
        invoice__coverage__business_id=OuterRef("business_id"), invoice__coverage__kind="paid",
        invoice__status="paid", status="verified", reviewed_at__gte=OuterRef("verified"))
    return Application.objects.filter(Exists(trials), verified__isnull=False).annotate(converted=Exists(settled))


def metrics(actor):
    rows = cohort(actor)
    counts = dict(trials=Count("pk"), paid=Count("pk", filter=Q(converted=True)))
    totals = rows.aggregate(**counts)
    totals["rate"] = (Decimal(100) * totals["paid"] / totals["trials"]).quantize(Decimal("0.01")) if totals["trials"] else None
    groups = rows.filter(tracking_consent=True).values("referral__code", "campaign").annotate(
        **counts).order_by("-trials", "referral__code", "campaign")
    return totals, groups
