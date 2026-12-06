from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.db import transaction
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


class Filters(forms.Form):
    start = date_field()
    end = date_field()
    account = forms.ChoiceField(required=False)
    contact = forms.TypedChoiceField(required=False,coerce=int,empty_value=None)
    all_branches = forms.BooleanField(required=False)


def results(ctx,kind,query):
    today = timezone.localdate()
    values = {"start":today.replace(month=1,day=1),"end":today,**{k:query[k] for k in query}}
    filters = Filters(values)
    filters.fields["account"].choices = [("","All accounts"),*((n,n) for n in chart(ctx.business))]
    filters.fields["contact"].choices = [("","All contacts"),*Contact.objects.filter(business=ctx.business).values_list("id","name")]
    if not ctx.owner and not query.get("all_branches"):
        filters.fields.pop("all_branches")
    if kind!="ledger":
        filters.fields.pop("account")
    if kind not in ("parties","ledger"):
        filters.fields.pop("contact")
    if not filters.is_valid():
        return filters,[]
    if filters.cleaned_data["start"]>filters.cleaned_data["end"]:
        filters.add_error("end","End date precedes start date.")
        return filters,[]
    return filters,report(ctx,kind,**filters.cleaned_data)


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


@login_required
@transaction.atomic
def books(request,business,branch,kind):
    if kind not in REPORTS:
        raise Http404
    ctx = services.scope(request.user,request.session,business,branch,lock=True)
    filters,tables = results(ctx,kind,request.GET)
    actions = {k:v for k,v in LABELS.items() if ctx.owner or
               (k=="reconcile" and ctx.allows("books.bank")) or (k not in services.SETUP|{"reconcile"} and ctx.allows("books.post"))}
    return render(request,"accounting/books.html",{"ctx":ctx,"reports":REPORTS,"actions":actions,"title":REPORTS[kind],
        "filters":filters,"tables":tables,"periods":Period.objects.filter(business=ctx.business).order_by("-start") if ctx.owner else []})


@api_view(["POST"])
def api_action(request,business,branch,op):
    try:
        obj = services.command(request.user,request.session,business,branch,op,request.data)
    except ValidationError as exc:
        return error_response("conflict" if isinstance(exc,KeyConflict) else "invalid_input"," ".join(exc.messages),409 if isinstance(exc,KeyConflict) else 400)
    return Response({"id":obj.pk,"action":op})


@api_view(["GET"])
@transaction.atomic
def api_report(request,business,branch,kind):
    if kind not in REPORTS:
        raise Http404
    ctx = services.scope(request.user,request.session,business,branch,lock=True)
    form,tables = results(ctx,kind,request.query_params)
    if form.errors:
        return error_response("invalid_input","Invalid report filters.",400,form.errors)
    return Response({"currency":"BDT","tables":[{**t,"rows":[[str(v) for v in row] for row in t["rows"]]} for t in tables]})
