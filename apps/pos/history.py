"""Read-only context for the existing cashier-scoped receipt queryset."""
from django import forms
from django.core.paginator import Paginator
from django.db.models import Exists, F, OuterRef, Sum
from django.db.models.functions import Coalesce

from apps.subscriptions.policy import policy
from apps.trading.models import Document


class SalesFilters(forms.Form):
    invoice = forms.CharField(required=False, max_length=48)
    customer = forms.IntegerField(required=False, min_value=0, max_value=2**63 - 1)
    start = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    end = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    payment = forms.ChoiceField(required=False, choices=[
        ("paid", "Paid"), ("partial", "Partial"), ("unpaid", "Outstanding"), ("due", "Due"), ("returned", "Returned")
    ])
    sort = forms.ChoiceField(required=False, choices=[("old", "Oldest"), ("new", "Newest")])


def history(request, ctx, receipts):
    sales = receipts.filter(document__operation="sale")
    customers = sales.filter(document__contact__business=ctx.business).order_by(
        "document__contact__name", "document__contact_id"
    ).values_list("document__contact_id", "document__contact__name").distinct()
    result = {
        "ctx": ctx, "customers": customers, "can_collect": policy(ctx.business).permits("pos", "write"), "can_print": ctx.allows("pos.print"),
        "can_return": ctx.allows("correct.request") and policy(ctx.business).permits("corrections", "write"),
    }
    filters = SalesFilters(request.GET)
    if not filters.is_valid():
        return result
    data = filters.cleaned_data
    if data["start"] and data["end"] and data["start"] > data["end"]:
        return result
    if data["invoice"]:
        sales = sales.filter(number__icontains=data["invoice"])
    if data["customer"] is not None:
        sales = sales.filter(document__contact_id=data["customer"] or None)
    if data["start"]:
        sales = sales.filter(document__date__gte=data["start"])
    if data["end"]:
        sales = sales.filter(document__date__lte=data["end"])

    # Mirror outstanding() in SQL before pagination. Independent sums prevent
    # multiple payments and returns from multiplying one another in a join.
    linked = Document.objects.filter(business=ctx.business, source_id=OuterRef("document_id"))
    collections = linked.filter(operation__in=["collection", "book_collect"]).exclude(
        followups__operation="reverse")
    returns = linked.filter(operation="sale_return")

    def amount(rows, field):
        subtotal = rows.order_by().values("source_id").annotate(value=Sum(field)).values("value")
        return Coalesce(subtotal, 0, output_field=Document._meta.get_field("total"))

    sales = sales.annotate(
        balance=F("due") - amount(collections, "total") - amount(returns, "settlement__applied_due"),
        has_return=Exists(returns),
    )
    if data["payment"] == "paid":
        sales = sales.filter(balance=0)
    elif data["payment"] == "unpaid":
        sales = sales.filter(balance__gt=0)
    elif data["payment"] == "partial":
        sales = sales.filter(balance__gt=0, balance__lt=F("document__total"))
    elif data["payment"] == "due":
        sales = sales.filter(balance__gt=0, balance=F("document__total"))
    elif data["payment"] == "returned":
        sales = sales.filter(has_return=True)
    order = "" if data["sort"] == "old" else "-"
    rows = sales.select_related("document").order_by(order + "document__date", order + "pk")
    result["invoices"] = Paginator(rows, 25).get_page(request.GET.get("page"))
    return result
