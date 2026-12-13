from datetime import timedelta
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.authentication.models import User
from apps.website.forms import png
from .billing import lock_business, operator, owner
from .models import Reply, SupportGrant, Ticket
from .policy import audit


@transaction.atomic
def grant(actor, business_id, values):
    business = lock_business(business_id)
    owner(actor, business.pk)
    staff = User.objects.filter(email=values["staff_email"].lower(), is_staff=True, is_active=True).first()
    if not staff or not 1 <= values["hours"] <= 24:
        raise ValidationError("Choose an active platform staff account and a duration up to 24 hours.")
    row = SupportGrant.objects.create(business=business, approved_by=actor, operator=staff,
        purpose=values["purpose"], ends=timezone.now()+timedelta(hours=values["hours"]))
    audit(actor, business, "support.authorize", row.pk)
    return row


@transaction.atomic
def inspect(actor, grant_id):
    row = get_object_or_404(SupportGrant.objects.select_for_update(), pk=grant_id, operator=actor,
        operator__is_active=True, operator__is_staff=True, ends__gt=timezone.now(), revoked=False, business__active=True)
    audit(actor, row.business, "support.read_summary", row.pk)
    return {"business": row.business.name, "branches": row.business.branch_set.count(),
            "warehouses": row.business.warehouse_set.count(), "purpose": row.purpose}


@transaction.atomic
def ticket(actor, business_id, values):
    business = owner(actor, business_id)
    row = Ticket(business=business, subject=values["subject"], category=values.get("category") or "general",
                 priority=values.get("priority") or "normal")
    row.full_clean()
    row.save()
    _reply(row, actor, values["body"], False, values.get("attachment"))
    audit(actor, business, "support.open", row.pk)
    return row


@transaction.atomic
def respond(actor, pk, business_id, body=None, attachment=None):
    rows = Ticket.objects.select_for_update()
    if business_id is None:
        operator(actor)
    else:
        rows = rows.filter(business=owner(actor, business_id))
    row = get_object_or_404(rows, pk=pk)
    if row.closed:
        raise ValidationError("Ticket already closed.")
    if body:
        _reply(row, actor, body, business_id is None, attachment)
    else:
        row.closed = True
        row.save(update_fields=["closed"])
    audit(actor, row.business, "support.reply" if body else "support.close", row.pk)


def _reply(row, actor, body, platform, upload):
    if not body.strip() or len(body) > 4000:
        raise ValidationError("Enter a message up to 4000 characters.")
    Reply.objects.create(ticket=row, author=actor, body=body, from_platform=platform,
                         attachment=png(upload, "proof") if upload else None)
