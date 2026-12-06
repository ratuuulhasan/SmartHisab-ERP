from collections import defaultdict
from decimal import Decimal
from django.db.models import Q, Sum

from apps.trading.models import JournalTransfer, Movement

ZERO = Decimal("0.00")


def activity(docs, start):
    """Net recognized sales excluding VAT, and net received purchases including freight."""
    during = docs.filter(date__gte=start)
    points = defaultdict(lambda: [ZERO, ZERO])
    pairs = JournalTransfer.objects.filter(document__in=during).filter(Q(debit__name="Sales") | Q(credit__name="Sales"))
    for day, credit, value in pairs.values_list("document__date","credit__name").annotate(value=Sum("amount")).order_by():
        points[day][0] += value if credit=="Sales" else -value
    purchases = during.filter(Q(operation__in=["receive","purchase_return"]) | Q(operation="reverse",source__operation="receive"))
    for day, op, value in purchases.values_list("date","operation").annotate(value=Sum("total")).order_by():
        points[day][1] += value if op=="receive" else -value
    return [(day,*points[day]) for day in sorted(points)]


def stock_items(docs):
    return Movement.objects.filter(document__in=docs).values_list("warehouse__name","variant__sku","variant__product__name").annotate(
        quantity=Sum("qty"),value=Sum("value")).order_by("warehouse__name","variant__sku")
