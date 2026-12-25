"""Presentation only. Never request additional documents or recompute posting totals."""
from datetime import timedelta
from decimal import Decimal
from urllib.parse import urlencode

from django import template
from django.utils import timezone
from django.utils.translation import get_language

register = template.Library()
EVERYDAY = ("dashboard", "profit", "inventory", "parties", "tax", "cash")


@register.simple_tag
def report_navigation(reports, filters):
    today = timezone.localdate()
    bn = get_language() == "bn"
    values = filters.cleaned_data
    scope = {k: values[k] for k in ("selected_branch", "all_branches") if values.get(k)}
    dates = {k: values[k] for k in ("start", "end") if values.get(k)}
    detail = {k: values[k] for k in ("account", "contact") if values.get(k)}
    ranges = []
    for label, start in (
        (("Today", "আজ"), today),
        (("7 days", "গত ৭ দিন"), today - timedelta(days=6)),
        (("This month", "এই মাস"), today.replace(day=1)),
    ):
        period = {"start": start, "end": today}
        ranges.append((label[bn], urlencode(scope | detail | period), dates == period))
    return {
        "daily": [(key, reports[key]) for key in EVERYDAY if key in reports],
        "advanced": [(k, v) for k, v in reports.items() if k not in EVERYDAY],
        "ranges": ranges,
        "query": urlencode(scope | dates),
        "export": urlencode(scope | dates | detail),
    }


@register.filter
def taka(value):
    # Indian digit grouping without converting a Decimal through binary floats.
    if not isinstance(value, (int, Decimal)):
        return value
    whole, fraction = format(abs(value), ".2f").split(".")
    groups = [whole[-3:]]
    for stop in range(len(whole) - 3, 0, -2):
        groups.append(whole[max(0, stop - 2):stop])
    amount = ("−" if value < 0 else "") + ",".join(reversed(groups)) + "." + fraction
    if get_language() == "bn":
        return amount.translate(str.maketrans("0123456789", "০১২৩৪৫৬৭৮৯"))
    return amount


@register.simple_tag
def highlights(kind, tables):
    if not tables:
        return []
    rows = tables[0]["rows"]
    if kind == "profit":
        return [(rows[-1][0], rows[-1][-1])]
    if kind == "balance":
        return [table["rows"][-1] for table in tables]
    if kind == "cash":
        return [rows[0], rows[-1]]
    if kind == "trial":
        return list(zip(tables[0]["headings"][-2:], rows[-1][-2:]))
    if kind == "tax":
        summary = tables[0]
        return list(zip(summary["headings"], summary["rows"][0]))
    if kind in ("bank", "stock"):
        table = tables[-1] if kind == "stock" else tables[0]
        return list(zip(table["headings"], table["rows"][0]))
    return []


HEADINGS = {
    "AR open": ("Customer bills due", "ক্রেতার বাকি বিল"),
    "AP open": ("Supplier bills due", "সরবরাহকারীর বাকি বিল"),
    "AR ledger": ("Customer dues in books", "খাতায় ক্রেতার বাকি"),
    "AP ledger": ("Supplier dues in books", "খাতায় সরবরাহকারীর পাওনা"),
    "AR difference": ("Customer difference", "ক্রেতার হিসাবে অমিল"),
    "AP difference": ("Supplier difference", "সরবরাহকারীর হিসাবে অমিল"),
    "Bank ledger": ("Bank balance in books", "খাতায় ব্যাংকের টাকা"),
    "Statement balance": ("Statement balance", "ব্যাংকের বিবরণীতে টাকা"),
    "Outstanding": ("Unmatched amount", "যে টাকা মেলেনি"),
}


@register.filter
def report_heading(value):
    from .books_ui import ui
    if value in HEADINGS:
        return HEADINGS[value][get_language() == "bn"]
    return ui(value)
