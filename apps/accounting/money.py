"""Read-only, active-branch cash and bank presentation for report_snapshot."""
from datetime import timedelta
from decimal import Decimal

from django import forms
from django.core.paginator import Paginator
from django.db.models import Case, F, Q, Sum, When
from django.utils import timezone
from django.utils.translation import get_language

from apps.trading.models import JournalTransfer
from django.conf import settings
from .chart import LIQUID
from .models import Statement, WalletEntry


class Filters(forms.Form):
    start = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    end = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    account = forms.ChoiceField(required=False, choices=[(name, name) for name in LIQUID])
    flow = forms.ChoiceField(required=False, choices=[(k, k) for k in ("in", "out", "transfer")])
    q = forms.CharField(required=False, max_length=160)


def balance(account):
    return Sum(Case(When(debit__name=account, then=F("amount")),
                    When(credit__name=account, then=-F("amount"))), default=Decimal("0.00"))


def workspace(ctx, query):
    ctx.require_full_branch()
    today = timezone.localdate()
    incoming = Q(debit__name__in=LIQUID)
    outgoing = Q(credit__name__in=LIQUID)
    rows = JournalTransfer.objects.filter(
        incoming | outgoing, business=ctx.business, document__business=ctx.business,
        document__branch=ctx.branch, document__date__lte=today, document__postingevent__isnull=False,
    )
    result = rows.aggregate(cash=balance("Cash"), bank=balance("Bank"),
                            bkash=balance("bKash wallet"), nagad=balance("Nagad wallet"))
    result["card_pending"] = JournalTransfer.objects.filter(
        business=ctx.business, document__business=ctx.business, document__branch=ctx.branch,
        document__date__lte=today, document__postingevent__isnull=False,
    ).filter(Q(debit__name="Card clearing") | Q(credit__name="Card clearing")).aggregate(
        net=balance("Card clearing"))["net"]
    from apps.subscriptions.policy import policy
    result["can_view_cards"] = ctx.owner and policy(ctx.business).permits("pos", "read")
    result.update(ctx=ctx, shop_wallets=settings.SHOP_WALLETS_ENABLED, today=today, week=today - timedelta(days=6), month=today.replace(day=1),
                  can_post=ctx.allows("books.post"), can_match=ctx.allows("books.bank"))
    if settings.SHOP_WALLETS_ENABLED or result["bkash"] or result["nagad"]:
        evidence = (WalletEntry.objects.filter(
            business=ctx.business, document__branch=ctx.branch, document__date__lte=today,
            document__postingevent__isnull=False)
            .exclude(document__followups__operation="reverse"))
        values = evidence.values("provider").annotate(net=Sum(Case(
            When(document__operation__in=("sale", "collection"), then=F("amount") - F("fee")),
            default=-F("amount"))))
        recorded = {row["provider"]: row["net"] for row in values}
        result["wallet_mismatch"] = any(result[key] != recorded.get(key, 0) for key in ("bkash", "nagad"))
    form = Filters(query)
    if not form.is_valid():
        return result
    data = form.cleaned_data
    end = data["end"] or today
    if end > today or (data["start"] and data["start"] > end):
        return result
    rows = rows.filter(document__date__lte=end)
    if data["start"]:
        rows = rows.filter(document__date__gte=data["start"])
    if account := data["account"]:
        rows = rows.filter(Q(debit__name=account) | Q(credit__name=account))
    if term := data["q"]:
        match = (Q(document__memo__reason__icontains=term) | Q(document__contact__name__icontains=term)
                 | Q(debit__name__icontains=term) | Q(credit__name__icontains=term))
        if term.isascii() and term.isdigit() and len(term) <= 19 and int(term) < 2**63:
            match |= Q(document_id=int(term))
        rows = rows.filter(match)
    if data["flow"] == "transfer":
        rows = rows.filter(incoming & outgoing)
    elif data["flow"] == "in":
        rows = rows.filter(incoming & ~outgoing)
    elif data["flow"] == "out":
        rows = rows.filter(outgoing & ~incoming)
    rows = rows.select_related("document__memo", "document__contact", "document__wallet_entry", "credit", "debit").order_by(
        "-document__date", "-document_id", "-pk")
    result["page"] = Paginator(rows, 25).get_page(query.get("page"))
    for row in result["page"]:
        row.flow = ("transfer" if row.credit.name in LIQUID else "in") if row.debit.name in LIQUID else "out"
    return result


LABELS = {
    "date": ("Transaction date", "লেনদেনের তারিখ"),
    "reason": ("What was this for?", "কী জন্য এই লেনদেন?"),
    "wallet_reference": ("Wallet transaction ID (withdrawals only)", "ওয়ালেট থেকে তুললে ট্রানজ্যাকশন আইডি"),
    "amount": ("Amount (BDT)", "টাকার অঙ্ক"),
    "start": ("Statement start", "স্টেটমেন্টের শুরুর তারিখ"),
    "end": ("Statement end", "স্টেটমেন্টের শেষ তারিখ"),
    "opening": ("Opening bank balance (BDT)", "শুরুর ব্যাংক ব্যালেন্স"),
    "closing": ("Closing bank balance (BDT)", "শেষের ব্যাংক ব্যালেন্স"),
    "lines": ("Matched entries", "মিলে যাওয়া লেনদেন"),
}
SIDES = {
    "expense": (("Expense category", "খরচের খাত"), ("Paid from", "কোথা থেকে দিলেন")),
    "income": (("Received in", "কোথায় পেলেন"), ("Income category", "আয়ের খাত")),
    "transfer": (("To", "যেখানে জমা হলো"), ("From", "যেখান থেকে গেল")),
}


def guide(ctx, op, form):
    if op not in SIDES and op != "reconcile":
        return {}
    bn = get_language() == "bn"
    labels = LABELS.copy()
    result = {"money_op": op}
    if op == "reconcile":
        previous = Statement.objects.filter(business=ctx.business, branch=ctx.branch).order_by("-end").first()
        if previous:
            form.initial.update(opening=previous.closing, start=previous.end + timedelta(days=1))
        else:
            form.initial["opening"] = 0
        form.fields["lines"].help_text = (
            "প্রতি লাইনে লিখুন: জোড়া নম্বর | তারিখ (YYYY-MM-DD) | জমা বা উত্তোলনের অঙ্ক | ব্যাংকের রেফারেন্স"
            if bn else "One per line: pair ID | statement date (YYYY-MM-DD) | signed amount | bank reference."
        )
        form.fields["lines"].widget.attrs.update(rows=5, placeholder="42 | 2026-01-05 | -500.00 | REF-123")
    else:
        labels["debit"], labels["credit"] = SIDES[op]
        form.fields["reason"].widget.attrs["placeholder"] = {
            "expense": ("Shop rent", "দোকান ভাড়া"), "income": ("Service fee", "সেবা ফি"),
            "transfer": ("Cash deposit", "ব্যাংকে নগদ জমা"),
        }[op][bn]
        form.fields["amount"].widget.attrs.update(inputmode="decimal", placeholder="500.00")
        if op == "transfer":
            form.order_fields(["key", "date", "credit", "debit", "amount", "wallet_reference", "reason"])
            form.initial.update(credit="Cash", debit="Bank")
        else:
            result["needs_category"] = not form.fields["debit" if op == "expense" else "credit"].choices
    for name, field in form.fields.items():
        if name in labels:
            field.label = labels[name][bn]
    return result
