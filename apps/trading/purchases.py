"""Read-only presentation of authorized supplier documents."""
from django import forms
from django.core.paginator import Paginator
from django.db.models import Exists, F, OuterRef, Sum
from django.db.models.functions import Coalesce

from apps.subscriptions.policy import policy
from .models import Contact, Document
from .services import GRANTS

BILLS = ("receive", "opening_ap")
KINDS = (*BILLS, "order", "payment", "book_pay", "purchase_return")


class Filters(forms.Form):
    start = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    end = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    number = forms.IntegerField(required=False, min_value=1, max_value=2**63 - 1)
    supplier = forms.IntegerField(required=False, min_value=1, max_value=2**63 - 1)
    kind = forms.ChoiceField(required=False, choices=[(v, v) for v in
        ("order", "bills", "due", "paid", "payments", "purchase_return", "reversed")])


def permissions(ctx):
    plan = policy(ctx.business)
    writable = plan.permits("purchasing", "write")
    return {
        "actions_allowed": [op for op, grant in GRANTS.items() if writable and ctx.allows(grant)],
        "can_return": ctx.allows("correct.request") and plan.permits("corrections", "write"),
        "can_edit": writable and ctx.allows("contact.edit"),
        "supplier_credit": plan.permits("corrections", "write"),
    }


def history(request, ctx, documents):
    result = {"ctx": ctx, **permissions(ctx),
              "suppliers": Contact.objects.filter(business=ctx.business, supplier=True).order_by("name", "pk")}
    form = Filters(request.GET)
    if not form.is_valid():
        return result
    data = form.cleaned_data
    if data["start"] and data["end"] and data["start"] > data["end"]:
        return result
    rows = documents.filter(operation__in=KINDS)
    for field, key in (("number", "pk"), ("supplier", "contact_id"), ("start", "date__gte"), ("end", "date__lte")):
        if data[field]:
            rows = rows.filter(**{key: data[field]})

    # Same allocation rules as account_due. Sum separately before paginating
    # so multiple payments and returns cannot multiply one another.
    links = Document.objects.filter(business=ctx.business, source_id=OuterRef("pk"))
    payments = links.filter(operation__in=["payment", "book_pay", "book_collect"]).exclude(
        followups__operation="reverse")
    returns = links.filter(operation="purchase_return")

    def amount(query, column):
        sums = query.order_by().values("source_id").annotate(v=Sum(column)).values("v")
        return Coalesce(sums, 0, output_field=Document._meta.get_field("total"))

    rows = rows.annotate(voided=Exists(links.filter(operation="reverse")),
                         has_return=Exists(returns),
                         remaining=F("total") - amount(payments, "total") - amount(returns, "settlement__applied_due"))
    kind = data["kind"]
    if kind in ("bills", "due", "paid"):
        rows = rows.filter(operation__in=BILLS, voided=False)
        if kind == "due":
            rows = rows.filter(remaining__gt=0)
        if kind == "paid":
            rows = rows.filter(remaining=0)
    elif kind == "payments":
        rows = rows.filter(operation__in=["payment", "book_pay"], voided=False)
    elif kind == "reversed":
        rows = rows.filter(voided=True)
    elif kind:
        rows = rows.filter(operation=kind)
    rows = rows.select_related("contact", "warehouse").order_by("-date", "-pk")
    result["purchases"] = Paginator(rows, 25).get_page(request.GET.get("page"))
    result["bills"] = BILLS
    return result
