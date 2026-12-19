import hashlib
import json
from collections import Counter
from collections.abc import Mapping
from uuid import uuid5
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone
from apps.catalogue.models import Variant
from apps.pos import services as pos
from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.trading.models import Document, Movement
from apps.trading.services import KeyConflict
from .models import CaseEvent, CommandLog, DiningTable, Identity, ServiceCase, Settings, Ticket, TicketLine, Trace, Tracking
from .policy import DINING, GRANTS, SECTORS, SERVICE, TRACE, access, can_setup, visible


def scope(user, session, business, branch, write=False):
    ctx = resolve(user, session, lock=write)
    if ctx.business.pk != business or not ctx.branch or ctx.branch.pk != branch or not (visible(ctx) or can_setup(ctx)):
        raise PermissionDenied
    return ctx


def configure(ctx, data):
    if not can_setup(ctx):
        raise PermissionDenied
    return _apply_settings(ctx, data)


def apply_template(ctx, kind):
    from .templates import defaults, starter_units

    if not ctx.owner:
        raise PermissionDenied
    terms = require_access(ctx.business, "business", "write")
    profile = _apply_settings(ctx, defaults(kind, terms.term.edition.features))
    if terms.permits("catalogue", "write"):
        starter_units(ctx.business, kind)
    return profile


def _apply_settings(ctx, data):
    require_access(ctx.business, "business", "write")
    modules = set(data["modules"])
    if not modules.issubset(SECTORS[data["sector"]]) or (SERVICE in modules and TRACE not in modules):
        raise ValidationError("Choose compatible modules. Service requires unit tracking.")
    for feature in modules:
        require_access(ctx.business, feature, "write")
    rules = Tracking.objects.filter(variant__business=ctx.business)
    if rules.exists() and TRACE not in modules:
        raise ValidationError("Existing tracked variants require continued tracking.")
    if data["sector"] not in ("mobile", "electronics", "mixed") and rules.exclude(mode="batch").exists():
        raise ValidationError("Serialized stock requires an electronics, mobile or mixed profile.")
    if SERVICE not in modules and ServiceCase.objects.filter(branch__business=ctx.business).exclude(state="closed").exists():
        raise ValidationError("Close active service cases first.")
    if DINING not in modules and Ticket.objects.filter(table__branch__business=ctx.business, state__in=["open","sent","served"]).exists():
        raise ValidationError("Close active kitchen tickets first.")
    return Settings.objects.update_or_create(business=ctx.business, defaults={"sector":data["sector"], "modules":sorted(modules)})[0]


def set_rule(ctx, data):
    variant = get_object_or_404(Variant, business=ctx.business, pk=data["variant"], product__kind__in=["simple","variable"])
    mode, days = data["mode"], data["days"]
    if mode != "batch" and Settings.objects.get(business=ctx.business).sector not in ("electronics","mobile","mixed"):
        raise ValidationError("Serial and IMEI tracking require an electronics, mobile or mixed profile.")
    if days and mode == "batch":
        raise ValidationError("Warranty coverage requires an individually identified unit.")
    rule = Tracking.objects.filter(variant=variant).first()
    if Movement.objects.filter(variant=variant).exists() and (not rule or mode != rule.mode):
        raise ValidationError("Choose tracking before the first stock movement.")
    return Tracking.objects.update_or_create(variant=variant, defaults={"mode": mode, "warranty_days": days})[0]


def case_action(ctx, op, data):
    if op == "case":
        sale = get_object_or_404(Trace, identity__business=ctx.business, identity__unique_unit=True,
            identity__code=data["identifier"].upper(), document__branch=ctx.branch, document__warehouse__in=ctx.locations(), document__operation="sale",
            document_id=data["sale"])
        latest = Trace.objects.filter(identity=sale.identity).order_by("-pk").first()
        if latest != sale or (data["kind"] == "warranty" and (not sale.warranty_until or sale.warranty_until < timezone.localdate())):
            raise ValidationError("Unit is returned, resold or outside the selected warranty.")
        if ServiceCase.objects.filter(identity=sale.identity).exclude(state="closed").exists():
            raise ValidationError("This unit already has an active case.")
        case = ServiceCase.objects.create(branch=ctx.branch, sale=sale.document, identity=sale.identity,
                                          kind=data["kind"], problem=data["note"])
    else:
        case = get_object_or_404(ServiceCase, branch=ctx.branch, sale__warehouse__in=ctx.locations(), pk=data["case"])
        if data["state"] not in {"open": ("assessed", "declined"), "assessed": ("repairing", "ready", "declined"),
                                 "repairing": ("ready",), "ready": ("closed",), "declined": ("closed",)}.get(case.state, ()):
            raise ValidationError("Invalid service transition.")
        case.state = data["state"]
        case.save(update_fields=["state"])
    CaseEvent.objects.create(case=case, actor=ctx.membership.user, state=case.state, note=data["note"])
    return case


def dining(ctx, op, data, session):
    if op == "table":
        return DiningTable.objects.get_or_create(branch=ctx.branch, name=data["name"])[0]
    if op == "open":
        table = get_object_or_404(DiningTable, branch=ctx.branch, pk=data["table"])
        if Ticket.objects.filter(table=table, state__in=["open","sent","served"]).exists():
            raise ValidationError("This table already has an active ticket.")
        return Ticket.objects.create(table=table)
    ticket = get_object_or_404(Ticket, table__branch=ctx.branch, pk=data["ticket"])
    if op == "item" and ticket.state == "open":
        variant = get_object_or_404(Variant, business=ctx.business, pk=data["variant"], product__active=True)
        if ticket.ticketline_set.count() >= 100:
            raise ValidationError("Ticket line limit reached.")
        return TicketLine.objects.create(ticket=ticket, variant=variant, qty=data["qty"], modifier=data["modifier"])
    if op == "send" and ticket.state == "open" and ticket.ticketline_set.exists():
        ticket.state = "sent"
    elif op == "serve" and ticket.state == "sent":
        ticket.state = "served"
    elif op == "cancel" and ticket.state in ("open", "sent"):
        ticket.state = "cancelled"
    elif op == "bill" and ticket.state == "served":
        lines = Counter()
        for line in ticket.ticketline_set.all():
            lines[line.variant_id] += line.qty
        if data["cash"] < data["expected"]:
            raise ValidationError("Table settlement requires full payment.")
        cart = {"shift":data["shift"], "key":str(uuid5(data["key"], "table-bill")), "cash":data["cash"],
                "expected":data["expected"], "lines":[{"variant":pk, "qty":qty} for pk,qty in sorted(lines.items())]}
        if data.get("tracking"):
            cart["tracking"] = data["tracking"]
        if Document.objects.filter(business=ctx.business, key=cart["key"]).exists():
            raise KeyConflict("Kitchen settlement key already belongs to a posting.")
        receipt = pos.post(ctx.membership.user, session, ctx.business.pk, ctx.branch.pk, "sale", cart)
        ticket.invoice, ticket.state = receipt.document, "billed"
    else:
        raise ValidationError("This action is unavailable in the current kitchen state.")
    ticket.save(update_fields=["state","invoice"])
    return ticket


@transaction.atomic
def command(user, session, business, branch, op, raw):
    from .forms import action_form
    ctx = scope(user, session, business, branch, True)
    if op == "setup":
        if not can_setup(ctx):
            raise PermissionDenied
    elif op == "rule":
        access(ctx, TRACE, "write", "industry.setup")
    else:
        access(ctx, SERVICE if op in ("case","progress") else DINING, "write")
    form = action_form(op, raw)
    if not isinstance(raw, Mapping) or set(raw) - set(form.fields) - {"csrfmiddlewaretoken"}:
        raise ValidationError("Unexpected action fields.")
    if not form.is_valid():
        raise ValidationError(form.errors.as_text())
    data = form.cleaned_data
    digest = hashlib.sha256(json.dumps([op, data], default=str, sort_keys=True).encode()).hexdigest()
    previous = CommandLog.objects.filter(branch=ctx.branch, key=data["key"]).first()
    if previous:
        if previous.actor_id != user.pk or previous.digest != digest:
            raise KeyConflict("Request key already used.")
        if op in ("case", "progress"):
            get_object_or_404(ServiceCase, branch=ctx.branch, pk=previous.target,
                              sale__warehouse__in=ctx.locations())
        if op == "bill":
            get_object_or_404(Ticket, table__branch=ctx.branch, pk=previous.target,
                              invoice__warehouse__in=ctx.locations())
        return previous
    if op == "setup":
        row = configure(ctx, data)
    elif op == "rule":
        row = set_rule(ctx, data)
    elif op in ("case","progress"):
        row = case_action(ctx, op, data)
    else:
        row = dining(ctx, op, data, session)
    return CommandLog.objects.create(branch=ctx.branch, actor=user, key=data["key"], digest=digest, operation=op, target=row.pk)
