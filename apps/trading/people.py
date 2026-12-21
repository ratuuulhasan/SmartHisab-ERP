"""Directory and ledger projections over an already authorized document scope."""
from decimal import Decimal

from django import forms
from django.core.paginator import Paginator
from django.db.models import Case, F, OuterRef, Sum, When
from django.db.models.functions import Coalesce

from apps.subscriptions.policy import policy
from .models import Contact, Document, JournalTransfer


class DirectoryFilters(forms.Form):
    q = forms.CharField(required=False, max_length=160)
    role = forms.ChoiceField(required=False, choices=[(v, v) for v in ("customer", "supplier", "both")])
    balance = forms.ChoiceField(required=False, choices=[(v, v) for v in ("receive", "pay", "clear")])


class LedgerFilters(forms.Form):
    start = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    end = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    number = forms.IntegerField(required=False, min_value=1, max_value=2**63 - 1)


def postings(ctx, documents):
    return JournalTransfer.objects.filter(business=ctx.business, document__in=documents)


def net(account):
    positive, negative = ("debit", "credit") if account == "Receivables" else ("credit", "debit")
    return Sum(Case(When(**{positive + "__name": account}, then=F("amount")),
                    When(**{negative + "__name": account}, then=-F("amount"))))


def navigation(ctx):
    terms = policy(ctx.business)
    return {
        "ctx": ctx,
        "partial_scope": not ctx.full_branch(),
        "edit": ctx.allows("contact.edit") and terms.permits("purchasing", "write"),
        "sales": ctx.allows("pos.sell") and terms.permits("pos"),
        "pay": ctx.allows("purchase.pay") and terms.permits("purchasing", "write"),
    }


def directory(request, ctx, documents):
    result = navigation(ctx)
    form = DirectoryFilters(request.GET)
    if not form.is_valid():
        return result
    data = form.cleaned_data
    people = Contact.objects.filter(business=ctx.business)
    if data["q"]:
        people = people.filter(name__icontains=data["q"])
    if data["role"] in ("customer", "both"):
        people = people.filter(customer=True)
    if data["role"] in ("supplier", "both"):
        people = people.filter(supplier=True)
    grouped = postings(ctx, documents).filter(document__contact_id=OuterRef("pk")).order_by().values("document__contact_id")

    def amount(account):
        return Coalesce(grouped.annotate(total=net(account)).values("total"), Decimal("0.00"))

    people = people.annotate(receivable=amount("Receivables"), payable=amount("Payables"))
    if data["balance"] == "receive":
        people = people.filter(receivable__gt=0)
    elif data["balance"] == "pay":
        people = people.filter(payable__gt=0)
    elif data["balance"] == "clear":
        people = people.filter(receivable=0, payable=0)
    result["page"] = Paginator(people.order_by("name", "pk"), 25).get_page(request.GET.get("page"))
    return result


def statement(request, ctx, party, documents):
    result = navigation(ctx)
    entries = postings(ctx, documents).filter(document__contact=party)
    totals = entries.aggregate(receivable=net("Receivables"), due=net("Payables"))
    result.update({name: value or Decimal("0.00") for name, value in totals.items()})
    result["allocate"] = (party.customer and result["receivable"] > 0 and not result["partial_scope"]
                          and ctx.allows("books.view") and ctx.allows("books.post")
                          and policy(ctx.business).permits("accounting", "write"))
    form = LedgerFilters(request.GET)
    if not form.is_valid():
        return result
    data = form.cleaned_data
    if data["start"] and data["end"] and data["start"] > data["end"]:
        return result
    for field, lookup in (("start", "document__date__gte"), ("end", "document__date__lte"), ("number", "document_id")):
        if data[field]:
            entries = entries.filter(**{lookup: data[field]})
    rows = entries.select_related("document", "debit", "credit").order_by("-document__date", "-pk")
    result["entries"] = Paginator(rows, 25).get_page(request.GET.get("page"))
    if result["allocate"]:
        payments = Document.objects.filter(business=ctx.business, source_id=OuterRef("pk"),
            operation="book_collect").exclude(followups__operation="reverse").order_by().values("source_id")
        settled = payments.annotate(total=Sum("total")).values("total")
        result["openings"] = set(documents.filter(contact=party, operation="opening_ar",
            postingevent__isnull=False).exclude(followups__operation="reverse").filter(
            total__gt=Coalesce(settled, Decimal("0.00"))).values_list("pk", flat=True))
    return result
