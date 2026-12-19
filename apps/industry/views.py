from django.contrib.auth.decorators import login_required
from django import forms
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.paginator import Paginator
from django.db.models import Q, Sum
from django.utils import timezone
from datetime import timedelta
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods
from rest_framework.exceptions import ValidationError as InputError
from rest_framework.decorators import api_view
from rest_framework.response import Response
from apps.trading.services import KeyConflict
from config.api_errors import error_response
from .forms import action_form
from .models import DiningTable, ServiceCase, Settings, Ticket, Trace, Tracking
from apps.subscriptions.policy import policy
from apps.catalogue.models import Variant
from apps.pos.services import own_shifts
from .policy import DINING, SERVICE, TRACE, access, can_setup, enabled, visible
from .services import command, scope

LABELS = {"setup":"Business type and modules", "rule":"Configure variant tracking", "case":"Open warranty or repair case",
          "progress":"Update service case", "table":"Create table", "open":"Open kitchen ticket", "item":"Add menu item",
          "send":"Send to kitchen", "serve":"Mark served", "cancel":"Cancel ticket", "bill":"Settle table at POS"}


@login_required
@require_http_methods(["GET","POST"])
def workspace(request, business, branch, op=None):
    ctx = scope(request.user, request.session, business, branch)
    features = visible(ctx)
    actions = []
    if can_setup(ctx):
        actions.append("setup")
        if TRACE in enabled(ctx.business) and policy(ctx.business).permits(TRACE):
            actions.append("rule")
    if SERVICE in features:
        actions.extend(["case","progress"])
    if DINING in features:
        actions.extend(["table","open","item","send","serve","cancel","bill"])
    form = None
    if op:
        if op not in actions:
            raise PermissionDenied
        form = action_form(op, request.POST if request.method == "POST" else None)
        if op == "bill" and TRACE not in enabled(ctx.business):
            form.fields.pop("tracking")
        if op == "setup":
            current = Settings.objects.filter(business=ctx.business).values("modules", "sector").first()
            if current:
                form.initial.update(current)
        if "variant" in form.fields:
            items = Variant.objects.filter(business=ctx.business, product__active=True)
            if op == "rule":
                items = items.filter(product__kind__in=["simple","variable"])
            form.fields["variant"].widget = forms.Select(choices=[(v.pk, f"{v.product.name} · {v.sku}")
                for v in items.select_related("product").order_by("sku")])
        if "table" in form.fields:
            form.fields["table"].widget = forms.Select(choices=DiningTable.objects.filter(
                branch=ctx.branch).order_by("name").values_list("pk","name"))
        if "ticket" in form.fields:
            tickets = Ticket.objects.filter(table__branch=ctx.branch, state__in=["open","sent","served"])
            form.fields["ticket"].widget = forms.Select(choices=[(t.pk, f"#{t.pk} · {t.table.name} · {t.state}")
                for t in tickets.select_related("table").order_by("pk")])
        if "shift" in form.fields:
            form.fields["shift"].widget = forms.Select(choices=own_shifts(ctx, request.user).filter(
                closed=None).values_list("pk","register__name"))
        if request.method == "POST":
            try:
                command(request.user, request.session, business, branch, op, request.POST)
                return redirect("industry", business, branch)
            except (ValidationError, InputError) as exc:
                form.is_valid()
                form.add_error(None, str(exc))
    elif request.method == "POST":
        raise PermissionDenied
    data = {"ctx":ctx,"form":form,"title":LABELS.get(op),"actions":[(a,LABELS[a]) for a in actions]}
    if TRACE in features:
        rows = Trace.objects.filter(document__branch=ctx.branch, document__warehouse__in=ctx.locations()).select_related("identity__variant","document__warehouse")
        data["expiry"] = rows.filter(identity__expiry__lte=timezone.localdate()+timedelta(days=30)).values(
            "document__warehouse__name","identity__code","identity__variant__sku","identity__expiry"
        ).annotate(remaining=Sum("delta")).filter(remaining__gt=0).order_by("identity__expiry","identity__code")[:100]
        if term := request.GET.get("code"):
            rows = rows.filter(identity__code=term.strip().upper())
        data["traces"] = Paginator(rows.order_by("-pk"), 50).get_page(request.GET.get("page"))
        data["rules"] = Tracking.objects.filter(variant__business=ctx.business).select_related("variant").order_by("variant_id")[:100]
    if SERVICE in features:
        data["cases"] = ServiceCase.objects.filter(branch=ctx.branch, sale__warehouse__in=ctx.locations()).prefetch_related("caseevent_set").order_by("-pk")[:50]
    if DINING in features:
        data["tables"] = DiningTable.objects.filter(branch=ctx.branch).order_by("name")
        data["can_print"] = (ctx.allows("pos.sell") and ctx.allows("pos.print")
                             and policy(ctx.business).permits("pos"))
        data["tickets"] = Ticket.objects.filter(Q(invoice__isnull=True) | Q(invoice__warehouse__in=ctx.locations()), table__branch=ctx.branch).select_related("table", "invoice").order_by("-pk")[:50]
    return render(request, "industry/workspace.html", data)


@login_required
def kitchen(request, business, branch, pk):
    ctx = scope(request.user, request.session, business, branch)
    access(ctx, DINING)
    ticket = get_object_or_404(Ticket.objects.filter(Q(invoice__isnull=True) | Q(invoice__warehouse__in=ctx.locations())), pk=pk, table__branch=ctx.branch)
    return render(request, "industry/kitchen.html", {"ticket":ticket, "lines":ticket.ticketline_set.select_related("variant__product").order_by("pk")})


@api_view(["POST"])
def api_action(request, business, branch, op):
    try:
        event = command(request.user, request.session, business, branch, op, request.data)
    except KeyConflict as exc:
        return error_response("idempotency_conflict", exc.messages[0], 409)
    except ValidationError as exc:
        return error_response("invalid_input", " ".join(exc.messages), 400)
    return Response({"event":event.pk, "id":event.target})
