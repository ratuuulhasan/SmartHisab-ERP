from django import forms
from dataclasses import replace
from functools import wraps
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection, transaction
from django.core.paginator import Paginator
from django.views.decorators.cache import never_cache
from django.http import Http404
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods
from rest_framework.decorators import api_view
from rest_framework.response import Response

from apps.trading.models import Contact
from apps.trading.services import KeyConflict
from config.api_errors import error_response
from . import services
from .chart import chart
from .forms import LABELS, date_field, form_for
from .models import Period
from .reports import REPORTS, report
from . import exports
from .templatetags.books_ui import ui
from apps.subscriptions.policy import policy
from apps.tenants.models import AccessEvent


class Filters(forms.Form):
    selected_branch = forms.TypedChoiceField(required=False,coerce=int,empty_value=None,label="Branch")
    start = date_field()
    end = date_field()
    account = forms.ChoiceField(required=False)
    contact = forms.TypedChoiceField(required=False,coerce=int,empty_value=None)
    all_branches = forms.BooleanField(required=False)


def results(ctx,kind,query,*,lazy_rows=False):
    today = timezone.localdate()
    values = {"start":today.replace(month=1,day=1),"end":today,**{k:query[k] for k in query}}
    filters = Filters(values)
    branches = ctx.branches() if policy(ctx.business).permits("branch") else ctx.branches().filter(pk=ctx.branch.pk)
    filters.fields["selected_branch"].choices = [("",ui("Active branch")),*branches.values_list("pk","name")]
    if kind=="ledger":
        filters.fields["account"].choices = [("",ui("All accounts")),*((n,n) for n in chart(ctx.business))]
    if kind in ("parties","ledger"):
        filters.fields["contact"].choices = [("",ui("All contacts")),*Contact.objects.filter(business=ctx.business).values_list("id","name")]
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
        ctx = replace(ctx,branch=branches.get(pk=selected))
        filters.branch_label = ctx.branch.name
    if args.get("all_branches"):
        filters.branch_label = ui("All branches")
    if not ctx.full_branch():
        filters.branch_label += f" ({ui('Assigned warehouses only')})"
    return filters,report(ctx,kind,lazy_rows=lazy_rows,**args)


@login_required
@require_http_methods(["GET","POST"])
def action(request,business,branch,op):
    if op not in LABELS:
        raise Http404
    ctx = services.scope(request.user,request.session,business,branch,op)
    form = form_for(ctx,op,request.POST if request.method=="POST" else None)
    if request.method=="POST":
        try:
            obj = services.command(request.user,request.session,business,branch,op,request.POST)
        except ValidationError as exc:
            form.add_error(None,exc.messages)
        else:
            from django.urls import reverse
            return redirect(reverse("books",args=[business,branch,"bank" if op=="reconcile" else "ledger"])+f"?saved={obj.pk}")
    return render(request,"accounting/form.html",{"ctx":ctx,"title":LABELS[op],"form":form,
        "confirm_final":op in {"lock","close","reconcile"}})


def report_snapshot(view):
    """Materialize an internally consistent read without blocking business writes."""
    @wraps(view)
    def read(request, business, branch, kind):
        outermost = connection.get_autocommit()
        with transaction.atomic():
            if outermost:
                with connection.cursor() as cursor:
                    cursor.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
            ctx = services.scope(request.user, request.session, business, branch)
            allowed = set(ctx.branches().values_list("pk", flat=True))
            locations = set(ctx.locations(across=True).values_list("pk", flat=True)) if not ctx.owner else set()
            response = view(request, business, branch, kind, ctx)
        # A membership, branch grant or subscription may have changed while reading.
        fresh = services.scope(request.user, request.session, business, branch)
        if locations and not locations.issubset(fresh.locations(across=True).values_list("pk", flat=True)):
            raise PermissionDenied
        if (ctx.owner != fresh.owner or not allowed.issubset(fresh.branches().values_list("pk", flat=True))
                or (request.GET.get("selected_branch") and not policy(fresh.business).permits("branch")
                    and request.GET["selected_branch"] != str(branch))):
            raise PermissionDenied
        return response
    return read


@login_required
@report_snapshot
def books(request,business,branch,kind,ctx):
    if kind not in REPORTS:
        raise Http404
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
    reports = REPORTS
    if not ctx.full_branch():
        actions = {}
        reports = {name: REPORTS[name] for name in ("dashboard", "inventory")}
    return render(request,"accounting/books.html",{"ctx":ctx,"reports":reports,"actions":actions,"title":REPORTS[kind],
        "kind":kind,"series":series,"export_formats":("csv","xlsx","pdf","print"),"can_export":ctx.allows("books.export") and policy(ctx.business).permits("accounting","export"),
        "filters":filters,"tables":tables,"periods":Period.objects.filter(business=ctx.business).order_by("-start") if ctx.owner else []})


@login_required
@never_cache
@require_http_methods(["GET"])
def export_report(request,business,branch,kind,fmt):
    if kind not in REPORTS or fmt not in {*exports.MIME,"print"}:
        raise Http404
    with transaction.atomic():
        ctx = services.scope(request.user,request.session,business,branch,export=True,lock=True)
        filters,tables = results(ctx,kind,request.GET)
        if filters.errors:
            return render(request,"accounting/export_error.html",{"filters":filters},status=400)
        scope = [ctx.business.name,filters.branch_label,filters.cleaned_data["start"],filters.cleaned_data["end"],"BDT"]
        AccessEvent.objects.create(business=ctx.business,actor=request.user,action=f"export.{kind}.{fmt}",target_id=branch)
    if fmt=="print":
        return render(request,"accounting/print.html",{"title":REPORTS[kind],"scope":scope,"tables":tables})
    return exports.download(fmt,kind,ui(REPORTS[kind]),scope,tables)


@api_view(["POST"])
def api_action(request,business,branch,op):
    try:
        obj = services.command(request.user,request.session,business,branch,op,request.data)
    except ValidationError as exc:
        return error_response("conflict" if isinstance(exc,KeyConflict) else "invalid_input"," ".join(exc.messages),409 if isinstance(exc,KeyConflict) else 400)
    return Response({"id":obj.pk,"action":op})


@api_view(["GET"])
@report_snapshot
def api_report(request,business,branch,kind,ctx):
    if kind not in REPORTS:
        raise Http404
    form,tables = results(ctx,kind,request.query_params,lazy_rows=True)
    if form.errors:
        return error_response("invalid_input","Invalid report filters.",400,form.errors)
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
    for table in tables:
        payload["tables"].append({**table, "rows": [[str(v) for v in row] for row in table["rows"]]})
    return Response(payload)
