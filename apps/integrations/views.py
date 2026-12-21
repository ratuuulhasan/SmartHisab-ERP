import hashlib
import json
from uuid import uuid4
from django import forms
from django.conf import settings
from django.http import Http404
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from django.utils import timezone
from apps.tenants.models import AccessEvent
from .adapters import Conflict
from .models import Connection, Job, Mapping, MockObject
from .services import CONNECTION_TYPES, OPERATIONS, connect, enqueue, reconcile_message, branch_scope, submit


class Action(forms.Form):
    action = forms.ChoiceField(choices=[(k, k) for k in ("connect", "disable", "enable", *OPERATIONS,
                                                        "reconcile", "retry", "message-accepted", "message-failed")])
    provider = forms.ChoiceField(choices=[(k, k) for k in CONNECTION_TYPES])
    target = forms.IntegerField(required=False, min_value=1, max_value=2**63-1,
                                help_text="ERP product, contact, receipt or review job ID")
    remote = forms.CharField(required=False, max_length=64, label="WooCommerce customer ID or message evidence reference")
    key = forms.UUIDField(widget=forms.HiddenInput)


def revision(payload):
    return hashlib.sha256(json.dumps(payload, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


@login_required
@require_http_methods(["GET", "POST"])
def mapping_detail(request, business, branch, pk):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    write = request.method == "POST"
    with transaction.atomic():
        ctx = branch_scope(request.user, request.session, business, branch, "write" if write else "read", lock=write)
        rows = Mapping.objects.select_for_update() if write else Mapping.objects.all()
        row = get_object_or_404(rows, pk=pk, connection__branch=ctx.branch)
        remote = MockObject.objects.select_for_update().filter(connection=row.connection, kind=row.kind,
                                                               reference=row.local).first()
        digest = revision([row.snapshot, remote.payload]) if remote else ""
        can_accept = bool(remote and row.kind in ("product", "variation") and remote.payload != row.snapshot)
        if write and can_accept and request.POST.get("revision") == digest:
            row.snapshot = remote.payload
            row.save(update_fields=["snapshot"])
            AccessEvent.objects.create(business=ctx.business, actor=request.user,
                                       action="integration.baseline", target_id=row.pk)
            return redirect("integrations", business, branch)
        return render(request, "integrations/mapping.html", {"row": row, "remote": remote, "digest": digest,
                      "can_accept": can_accept}, status=409 if write else 200)


@login_required
@require_http_methods(["GET", "POST"])
def workspace(request, business, branch):
    write = request.method == "POST"
    ctx = branch_scope(request.user, request.session, business, branch, "write" if write else "read")
    form = Action(request.POST if write else None, initial={"key": uuid4()})
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        form.fields["provider"].choices = [("messaging", "messaging")]
        form.fields["action"].choices = [(v,v) for v in (
            "connect", "enable", "disable", "message-accepted", "message-failed")]
        form.fields["remote"].label = "Message evidence reference"
        form.fields["target"].help_text = "Uncertain delivery ID"
    if write and form.is_valid():
        data = form.cleaned_data
        op, provider = data["action"], data["provider"]
        try:
            with transaction.atomic():
                ctx = branch_scope(request.user, request.session, business, branch, lock=True)
                if op == "connect":
                    connect(ctx, provider)
                elif op in ("disable", "enable"):
                    connection = get_object_or_404(Connection.objects.select_for_update(), branch=ctx.branch, provider=provider)
                    connection.enabled = op == "enable"
                    connection.operator = request.user
                    connection.save(update_fields=["enabled", "operator"])
                    AccessEvent.objects.create(business=ctx.business, actor=request.user,
                                               action="integration."+op, target_id=connection.pk)
                elif op == "reconcile":
                    if provider == "messaging":
                        raise ValidationError("Review the uncertain delivery and record its confirmed outcome")
                    connection = get_object_or_404(Connection, branch=ctx.branch, provider=provider, enabled=True)
                    enqueue(connection, request.user, str(data["key"]), op, {})
                elif op == "retry":
                    job = get_object_or_404(Job.objects.select_for_update(), pk=data["target"],
                        connection__branch=ctx.branch, connection__provider=provider, state__in=["blocked", "review"])
                    job.state, job.ready, job.detail = "pending", timezone.now(), ""
                    job.save(update_fields=["state", "ready", "detail"])
                    AccessEvent.objects.create(business=ctx.business, actor=request.user,
                                               action="integration.retry", target_id=job.pk)
                elif op in ("message-accepted", "message-failed") and provider == "messaging":
                    reconcile_message(ctx, data["target"], data["remote"], op == "message-accepted")
                elif data["target"] and OPERATIONS.get(op) == provider:
                    submit(ctx, op, data["target"], data["key"], data["remote"])
                else:
                    raise ValidationError("Choose the matching provider and supply the target ID")
        except (Conflict, ValidationError) as exc:
            form.add_error(None, exc if isinstance(exc, ValidationError) else str(exc))
        else:
            return redirect("integrations", business, branch)
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        return render(request, "integrations/workspace.html", {"form": form, "messages_only": True,
            "connections": Connection.objects.filter(branch=ctx.branch, provider="messaging")})
    return render(request, "integrations/workspace.html", {"form": form, "connections": Connection.objects.filter(branch=ctx.branch),
        "jobs": Job.objects.filter(connection__branch=ctx.branch).select_related("connection").order_by("-pk")[:50],
        "mappings": Mapping.objects.filter(connection__branch=ctx.branch).order_by("-pk")[:50]})
