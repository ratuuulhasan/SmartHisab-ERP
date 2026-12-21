from datetime import timedelta
from decimal import Decimal

from django import forms
from django.contrib.auth.decorators import login_required
from django.core.exceptions import ValidationError
from django.core.paginator import Paginator
from django.db.models import Case, F, Q, Sum, When
from django.http import HttpResponseNotAllowed
from django.shortcuts import redirect, render
from django.utils import timezone
from django.views.decorators.http import require_http_methods

from apps.engagement.models import CustomerGroup, Profile
from apps.subscriptions.policy import policy
from apps.trading.models import JournalTransfer
from . import operations as ops
from .models import Workday, SalesTarget, Recipe, ProductionRun


class Segment(forms.Form):
    group = forms.ModelChoiceField(CustomerGroup.objects.none(), required=False)
    enrolled = forms.BooleanField(required=False)
    consent = forms.ChoiceField(choices=[("", "Any"),("email","Email"),("sms","SMS")], required=False)
    since = forms.DateField(required=False, widget=forms.DateInput(attrs={"type":"date"}))
    minimum = forms.DecimalField(min_value=0, decimal_places=2, max_digits=18, required=False)


def segments(ctx, query):
    form = Segment(query)
    form.fields["group"].queryset = CustomerGroup.objects.filter(branch=ctx.branch, business=ctx.business)
    if not form.is_valid():
        return form, []
    filters = form.cleaned_data
    profiles = Profile.objects.filter(branch=ctx.branch, business=ctx.business, contact__business=ctx.business)
    if filters["group"]:
        profiles = profiles.filter(group=filters["group"])
    if filters["enrolled"]:
        profiles = profiles.filter(enrolled=True)
    if filters["consent"]:
        profiles = profiles.filter(**{filters["consent"]+"_consent":True})
    entries = sales(ctx, filters["since"], timezone.localdate())
    spend = dict(entries.values_list("document__contact_id").annotate(total=Sum("net")))
    rows = profiles.select_related("contact","group").order_by("pk")
    return form, [(p.contact.name, p.group or "—", spend.get(p.contact_id, 0)) for p in rows
                  if filters["minimum"] is None or spend.get(p.contact_id, 0) >= filters["minimum"]]


def sales(ctx, start, end):
    entries = JournalTransfer.objects.filter(business=ctx.business, document__branch=ctx.branch,
        document__postingevent__isnull=False, document__date__lte=end,
        document__operation__in=["sale","sale_return"]).filter(Q(credit__name="Sales") | Q(debit__name="Sales"))
    if start:
        entries = entries.filter(document__date__gte=start)
    return entries.annotate(net=Case(When(credit__name="Sales",then=F("amount")),default=-F("amount")))


def history(ctx, op, query):
    if op == "staff":
        return ["ID","Member","Position"], ops.employees(ctx).order_by("pk").values_list(
            "id","member__user__email","title")
    if op == "attendance":
        return ["Day","Employee","Attendance"], Workday.objects.filter(employee__in=ops.employees(ctx)).order_by(
            "-day","pk").values_list("day","employee__member__user__email","status")
    if op == "target":
        month = forms.DateField(input_formats=["%Y-%m"]).clean(query.get("month") or timezone.localdate().strftime("%Y-%m"))
        end = (month + timedelta(days=32)).replace(day=1) - timedelta(days=1)
        entries = sales(ctx, month, end).annotate(person=Case(
            When(document__operation="sale_return",then=F("document__source__actor_id")),default=F("document__actor_id")))
        totals = dict(entries.values_list("person").annotate(total=Sum("net")))
        targets = SalesTarget.objects.filter(employee__in=ops.employees(ctx),month=month).select_related("employee__member__user")
        return ["Month","Employee","Target","Net sales","Remaining"], [
            (month, t.employee, t.target, actual, t.target-actual) for t in targets.order_by("pk")
            for actual in [totals.get(t.employee.member.user_id, Decimal(0))]]
    if op in ("prepare","review"):
        rows = ops.payments(ctx).order_by("-pk")
        return ["ID","Employee","Month","Salary","Allowance","Withheld","Net","Tender","Maker","First","Second","Status"], [
            (r.pk, r.employee, r.month, r.salary, r.allowance, r.withheld, r.net, r.tender, r.maker_id,
             r.first_id or "—", r.second_id or "—", "Rejected" if r.rejected_by_id else
             f"Paid #{r.payment_id}" if r.payment_id else "Pending") for r in rows]
    if op == "recipe":
        rows = Recipe.objects.filter(branch=ctx.branch).order_by("-pk").select_related("output")
        labels = dict(ops.parts(ctx).values_list("pk","sku"))
        return ["ID","Recipe","Output","Materials per unit"], [(r.pk,r.name,r.output.sku,
            ", ".join(f"{labels.get(int(pk), pk)} × {qty}" for pk,qty in r.materials.items())) for r in rows]
    return ["Document","Date","Warehouse","Recipe","Units","Stock value"], ProductionRun.objects.filter(
        recipe__branch=ctx.branch,document__warehouse__in=ctx.locations()).order_by("-pk").values_list(
        "document_id","document__date","document__warehouse__name","recipe__name","units","document__total")


@login_required
@require_http_methods(["GET","POST"])
def workspace(request, business, branch, op):
    args = request.user, request.session, business, branch, op
    ctx = ops.scope(*args)
    terms = policy(ctx.business)
    can_write = all(terms.permits(f,"write") for f in ops.features(op)) and terms.workspace_writable
    if op == "segments":
        if request.method != "GET":
            return HttpResponseNotAllowed(["GET"])
        form, rows = segments(ctx, request.GET)
        headings = ["Customer","Group","Net sales"]
    else:
        form = ops.form_for(ctx, op, request.POST if request.method == "POST" else None)
        if request.method == "POST":
            try:
                ops.command(*args, request.POST)
            except ValidationError as exc:
                form.add_error(None, exc)
            else:
                return redirect("operations", business, branch, op)
        try:
            headings, rows = history(ctx, op, request.GET)
        except ValidationError as exc:
            from django.http import HttpResponseBadRequest
            return HttpResponseBadRequest('Invalid month.')
    return render(request, "industry/operations.html", {
        "ctx":ctx, "links":ops.available(ctx,terms), "title":ops.ACTIONS[op][1], "op":op,
        "form":form, "can_write":can_write, "headings":headings,
        "page":Paginator(rows,25).get_page(request.GET.get("page"))})
