from django import forms
from dataclasses import replace
from functools import wraps
from contextlib import nullcontext
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache
from django.http import Http404
from django.db.models import Exists, OuterRef, Q, QuerySet
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework.renderers import JSONRenderer

from apps.subscriptions.policy import policy
from apps.trading.models import Contact, Document
from apps.trading.services import KeyConflict
from config.api_errors import error_response
from . import services, overview, money
from .chart import chart
from .forms import LABELS, date_field, form_for
from .models import Period
from .reports import REPORTS, report
from . import exports
from .templatetags.books_ui import ui
from apps.tenants.models import AccessEvent


class Filters(forms.Form):
    selected_branch = forms.TypedChoiceField(required=False,coerce=int,empty_value=None,label="Branch")
    start = date_field()
    end = date_field()
    account = forms.ChoiceField(required=False)
    contact = forms.TypedChoiceField(required=False,coerce=int,empty_value=None)
    all_branches = forms.BooleanField(required=False)


def results(ctx,kind,query,*,lazy_rows=False, interactive=True, download=False):
    today = timezone.localdate()
    values = {"start":today.replace(month=1,day=1),"end":today,**{k:query[k] for k in query}}
    filters = Filters(values)
    branches = ctx.visible_branches if ctx.subscription.permits("branch") else {ctx.branch.pk: ctx.branch}
    filters.fields["selected_branch"].choices = [("",ui("Active branch")),
                                                  *((b.pk,b.name) for b in branches.values())]
    if kind=="ledger" and (interactive or values.get("account")):
        filters.fields["account"].choices = [("",ui("All accounts")),*((n,n) for n in chart(ctx.business))]
    if kind in ("parties","ledger"):
        contacts = Contact.objects.filter(business=ctx.business)
        if not interactive:
            key = values.get("contact", "")
            if key and (not key.isascii() or not key.isdecimal() or len(key)>19 or int(key)>=2**63):
                contacts = contacts.none()
            else:
                contacts = contacts.filter(pk=key) if key else contacts.none()
        filters.fields["contact"].choices = [("",ui("All contacts")),*contacts.values_list("id","name")]
    if not ctx.owner and not query.get("all_branches"):
        filters.fields.pop("all_branches")
    if kind!="ledger":
        filters.fields.pop("account")
    if kind not in ("parties","ledger"):
        filters.fields.pop("contact")
    for name,field in filters.fields.items():
        field.label = ui(field.label or name.replace("_"," ").capitalize())
    if not filters.is_valid():
        return filters,[]
    if filters.cleaned_data["start"]>filters.cleaned_data["end"]:
        filters.add_error("end","End date precedes start date.")
        return filters,[]
    args = filters.cleaned_data.copy()
    selected = args.pop("selected_branch")
    filters.branch_label = ctx.branch.name
    if selected:
        if args.get("all_branches"):
            filters.add_error("selected_branch","Select one branch or all branches.")
            return filters,[]
        ctx = replace(ctx,branch=branches[selected])
        filters.branch_label = ctx.branch.name
    if args.get("all_branches"):
        filters.branch_label = ui("All branches")
    if (interactive or download) and not ctx.full_branch():
        filters.branch_label += f" ({ui('Assigned warehouses only')})"
    return filters,report(ctx,kind,lazy_rows=lazy_rows,**args)


@login_required
@require_http_methods(["GET","POST"])
def action(request,business,branch,op):
    if op not in LABELS:
        raise Http404
    ctx = services.scope(request.user,request.session,business,branch,op)
    form = form_for(ctx,op,request.POST if request.method=="POST" else None)
    guidance = money.guide(ctx, op, form)
    if op == "account" and request.GET.get("category") in ("expense", "income"):
        form.initial.update(kind=request.GET["category"], flow="operating")
    if op == "book_collect" and "source" in request.GET:
        choices = [(pk, text) for pk, text in form.fields["source"].choices if str(pk) == request.GET["source"]]
        if not choices:
            raise Http404
        form.fields["source"].choices = choices
        form.initial["source"] = choices[0][0]
    if request.method=="POST":
        try:
            obj = services.command(request.user,request.session,business,branch,op,request.POST)
        except ValidationError as exc:
            form.add_error(None,exc.messages)
        else:
            from django.urls import reverse
            return redirect(reverse("books",args=[business,branch,"bank" if op=="reconcile" else "ledger"])+f"?saved={obj.pk}")
    return render(request,"accounting/form.html",{"ctx":ctx,"title":LABELS[op],"form":form,
        **guidance, "confirm_final":op in {"lock","close","reconcile"}})


def report_snapshot(view):
    """Finish all reads under one snapshot, then check grants again before release."""
    @wraps(view)
    def read(request, business, branch, kind, fmt=None):
        exporting = fmt is not None
        args = (request.user, request.session, business, branch)
        outermost = connection.get_autocommit()
        with transaction.atomic():
            if outermost:
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            ctx = services.scope(*args, export=exporting, snapshot=True)
            allowed = ctx.visible_branches.keys()
            locations = set(ctx.locations(across=True).values_list("pk", flat=True)) if not ctx.owner else set()
            response = view(request, business, branch, kind, ctx, fmt) if exporting else view(
                request, business, branch, kind, ctx)
        try:
            # Export serialization and report SQL never hold the business write lock.
            with transaction.atomic() if exporting else nullcontext():
                fresh = services.scope(*args, export=exporting, lock=exporting, snapshot=True)
                if locations and not locations.issubset(fresh.locations(across=True).values_list("pk", flat=True)):
                    raise PermissionDenied
                if (ctx.owner != fresh.owner or not allowed <= fresh.visible_branches.keys()
                        or (request.GET.get("selected_branch") and not fresh.subscription.permits("branch")
                            and request.GET["selected_branch"] != str(branch))):
                    raise PermissionDenied
                if kind == "cash" and not exporting and request.GET.get("money") == "1":
                    fresh.require_full_branch()
                if kind == "overview" and not exporting and response.status_code == 200:
                    fresh.require_full_branch()
                    if not response.dashboard_access <= overview.access(fresh):
                        raise PermissionDenied
                if (kind == "employees" and ctx.allows("commissions.manage")
                        and ctx.subscription.permits("commissions")
                        and not (fresh.allows("commissions.manage") and fresh.subscription.permits("commissions"))):
                    raise PermissionDenied
                if exporting and response.status_code == 200:
                    AccessEvent.objects.create(business=fresh.business, actor=request.user,
                                               action=f"export.{kind}.{fmt}", target_id=branch)
        except Exception:
            if response.streaming:
                response.close()
            raise
        return response
    return read


@login_required
@report_snapshot
def books(request,business,branch,kind,ctx):
    if kind not in REPORTS:
        raise Http404
    if kind == "cash" and request.GET.get("money") == "1":
        return render(request, "accounting/money.html", money.workspace(ctx, request.GET))
    filters,tables = results(ctx,kind,request.GET,lazy_rows=True)
    actions = {k:v for k,v in LABELS.items() if ctx.owner or
               (k=="reconcile" and ctx.allows("books.bank")) or (k not in services.SETUP|{"reconcile"} and ctx.allows("books.post"))}
    series = []
    if kind=="dashboard" and tables:
        series = [[d.isoformat(),str(s),str(p)] for d,s,p in tables[1]["rows"]]
    for index,t in enumerate(tables):
        key = f"page_{index}"
        page = Paginator(t["rows"],25).get_page(request.GET.get(key))
        t["page"] = page
        query = request.GET.copy()
        for direction,available in (("previous",page.has_previous()),("next",page.has_next())):
            if available:
                query[key] = page.number + (1 if direction=="next" else -1)
                t[direction] = query.urlencode()
    if kind == "tax" and tables:
        # Keep existing pagination keys while presenting rates before the long sales ledger.
        output, ledger, period, closing, rates, purchases = tables
        tables = [period, closing, rates, output, purchases, ledger]
    reports = REPORTS
    if not ctx.full_branch():
        actions = {}
        reports = {name: REPORTS[name] for name in ("dashboard", "inventory")}
    return render(request,"accounting/books.html",{"ctx":ctx,"reports":reports,"actions":actions,"title":REPORTS[kind],
        "kind":kind,"series":series,"export_formats":("csv","xlsx","pdf","print"),"can_export":ctx.allows("books.export") and ctx.subscription.permits("accounting","export"),
        "filters":filters,"tables":tables,"periods":Period.objects.filter(business=ctx.business).order_by("-start") if ctx.owner else []})


@login_required
@never_cache
@require_http_methods(["GET"])
@report_snapshot
def export_report(request,business,branch,kind,ctx,fmt):
    if kind not in REPORTS or fmt not in {*exports.MIME,"print"}:
        raise Http404
    filters,tables = results(ctx,kind,request.GET,lazy_rows=True,interactive=False,download=True)
    if filters.errors:
        return render(request,"accounting/export_error.html",{"filters":filters},status=400)
    scope = [ctx.business.name,filters.branch_label,filters.cleaned_data["start"],filters.cleaned_data["end"],"BDT"]
    if fmt=="print":
        return render(request,"accounting/print.html",{"title":REPORTS[kind],"scope":scope,"tables":tables})
    for table in tables:
        if isinstance(table["rows"], QuerySet):
            table["rows"] = table["rows"].iterator(chunk_size=256)
    return exports.download(fmt,kind,ui(REPORTS[kind]),scope,tables)


@api_view(["POST"])
def api_action(request,business,branch,op):
    try:
        obj = services.command(request.user,request.session,business,branch,op,request.data)
    except ValidationError as exc:
        return error_response("conflict" if isinstance(exc,KeyConflict) else "invalid_input"," ".join(exc.messages),409 if isinstance(exc,KeyConflict) else 400)
    return Response({"id":obj.pk,"action":op})


@never_cache
@api_view(["GET"])
@report_snapshot
def api_report(request,business,branch,kind,ctx):
    if kind == "overview":
        return overview.read(ctx, request.query_params)
    if kind not in REPORTS:
        raise Http404
    form,tables = results(ctx,kind,request.query_params,lazy_rows=True,interactive=False)
    if form.errors:
        return error_response("invalid_input","Invalid report filters.",400,form.errors)
    if kind == "tax":
        # Preserve the original three v1 tables, append the new summaries and rate breakdown.
        tables = [*tables[:2], tables[-1], *tables[2:-1]]
    payload = {"currency": "BDT", "tables": []}
    if kind == "ledger" or (kind == "inventory" and "page" in request.query_params):
        value = request.query_params.get("page", "1")
        if not value.isascii() or not value.isdecimal() or len(value) > 9 or int(value) < 1:
            return error_response("invalid_input", "Invalid report page.", 400)
        paginator = Paginator(tables[0]["rows"], 25)
        if int(value) > paginator.num_pages:
            raise Http404
        page = paginator.page(int(value))
        tables[0]["rows"] = page.object_list
        payload.update(count=paginator.count, page=page.number, page_size=paginator.per_page,
                       next=page.next_page_number() if page.has_next() else None,
                       previous=page.previous_page_number() if page.has_previous() else None)
    elif kind == "inventory":
        # Legacy clients expect the full JSON object. Serialize bounded batches
        # within the snapshot, without retaining the queryset or a second copy.
        table = tables[0]
        renderer = JSONRenderer()
        def write_inventory(stream):
            stream.write(b'{"currency":"BDT","tables":[{')
            stream.write(b'"title":' + renderer.render(table["title"]))
            stream.write(b',"headings":' + renderer.render(table["headings"]) + b',"rows":[')
            for index, row in enumerate(table["rows"].iterator(chunk_size=256)):
                if index:
                    stream.write(b",")
                stream.write(renderer.render([str(v) for v in row]))
            stream.write(b"]}]}")
        return exports.buffered_response("application/json", write_inventory)
    for table in tables:
        payload["tables"].append({**table, "rows": [[str(v) for v in row] for row in table["rows"]]})
    return Response(payload)


@login_required
@never_cache
@require_http_methods(["GET", "POST"])
def monthly_expenses(request, business, branch):
    from . import recurring

    args = (request.user, request.session, business, branch)
    ctx = recurring.owner(*args)
    error = None
    action = request.POST.get("action")
    if request.method == "POST":
        try:
            recurring.change(*args, action, request.POST)
        except ValidationError as exc:
            if exc.messages == ["This accounting period is locked."]:
                error = recurring.label("This accounting period is locked. Ask your accountant.",
                                        "এই সময়ের হিসাব বন্ধ। হিসাবরক্ষকের সঙ্গে কথা বলুন।")
            else:
                error = exc.messages[0]
        else:
            request.session["monthly_notice"] = [business, branch, action]
            return redirect("monthly-expenses", business, branch)

    notice = request.session.pop("monthly_notice", [])
    items = recurring.drafts(ctx).select_related("schedule__category")
    history = items.filter(decided_at__isnull=False).filter(
        Q(document__isnull=True) | Q(document__business=ctx.business, document__branch=ctx.branch)
    ).select_related("document").annotate(reversed_entry=Exists(
        Document.objects.filter(business=ctx.business, branch=ctx.branch, source_id=OuterRef("document_id"),
                                operation="reverse"))).order_by("-decided_at", "-pk")

    def page(query, key):
        return Paginator(query, 12).get_page(request.GET.get(key))

    return render(request, "accounting/monthly.html", {
        "ctx": ctx, "today": timezone.localdate(), "error": error,
        "notice": notice[2] if notice[:2] == [business, branch] and len(notice) == 3 else None,
        "can_write": policy(ctx.business).permits("accounting", "write"),
        "form": recurring.ScheduleForm(ctx, request.POST if action == "create" else None),
        "pending": page(items.filter(decided_at=None).order_by("due", "pk"), "pending"),
        "schedules": page(recurring.schedules(ctx).select_related("category").order_by("-active", "next_due", "pk"), "plans"),
        "history": page(history, "history"),
    })
