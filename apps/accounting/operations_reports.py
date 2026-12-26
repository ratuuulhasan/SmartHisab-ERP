"""Reports over previously authorized, posted documents through the cutoff."""
from collections import defaultdict
from decimal import Decimal

from django.db.models import Case, F, Max, Q, Sum, Value, When
from apps.corrections.models import ReturnLine
from apps.engagement.models import Benefit
from apps.trading.models import Movement

TITLES = {"suppliers": "Supplier groups", "employees": "Employee sales",
          "aging": "Stock aging", "inactive": "Stock without sales",
          "losses": "Damage and expiry reasons"}
ZERO = Decimal("0.00")


def operational_tables(kind, docs, pairs, start, end, table, show_commissions):
    if kind == "suppliers":
        # Today's classification, with transaction amounts at the requested dates.
        grouped = defaultdict(lambda: [ZERO, ZERO, ZERO])
        entries = pairs.filter(Q(credit__name="Payables") | Q(debit__name="Payables"))
        for group, day, account, value in entries.values_list(
                "document__contact__supplier_group", "document__date", "credit__name").annotate(
                    amount_sum=Sum("amount")).order_by():
            totals = grouped[group or ""]
            if day < start:
                totals[0] += value if account == "Payables" else -value
            else:
                totals[1 if account == "Payables" else 2] += value
        return [table(TITLES[kind], ["Group","Opening","Credits","Debits","Closing"],
                      ((g, o, c, d, o+c-d) for g, (o,c,d) in sorted(grouped.items())))]
    selected = docs.filter(date__gte=start)
    if kind == "employees":
        sales = defaultdict(lambda: ZERO)
        rows = pairs.filter(document__date__gte=start, document__operation__in=["sale","sale_return"])
        rows = rows.filter(Q(credit__name="Sales") | Q(debit__name="Sales")).annotate(
            employee=Case(When(document__operation="sale_return", then=F("document__source__actor_id")),
                          default=F("document__actor_id")))
        for actor, account, value in rows.values_list("employee","credit__name").annotate(
                total=Sum("amount")).order_by():
            sales[actor] += value if account == "Sales" else -value
        if not show_commissions:
            return [table(TITLES[kind], ["User ID","Net sales"], sorted(sales.items()))]
        commissions = Benefit.objects.filter(document__in=selected, kind__in=["commission","comm_return"])
        return [table(TITLES[kind], ["User ID","Net sales"], sorted(sales.items())),
                table("Commission accrued", ["Member ID","Basis","BDT"],
                      commissions.values_list("member_id").annotate(
                          base_total=Sum("basis"), accrued=Sum("value")).order_by("member_id"))]
    if kind == "losses":
        decreases = Movement.objects.filter(document__in=selected, document__operation__in=["adjust","count"], qty__lt=0)
        returns = ReturnLine.objects.filter(document__in=selected, disposition__in=["damaged","scrap"])
        decreases = decreases.annotate(loss_type=Case(
            When(document__action__request__payload__loss_kind="damage", then=Value("Damaged stock")),
            When(document__action__request__payload__loss_kind="expiry", then=Value("Expired stock")),
            When(document__operation="count", then=Value("Count shortage")),
            default=Value("Other adjustment")))
        totals = decreases.values("loss_type").annotate(loss=Sum("value")).order_by("loss_type")
        return [table("Stock reductions", ["Date","Document","SKU","Loss type","Quantity","Stock value","Reason"],
                      decreases.order_by("document__date","pk").values_list(
                          "document__date","document_id","variant__sku","loss_type","qty","value","document__action__request__reason")),
                table("Damaged and scrap returns", ["Date","Document","SKU","Quantity","Disposition","Reason"],
                      returns.order_by("document__date","pk").values_list(
                          "document__date","document_id","variant__sku","qty","disposition","document__action__request__reason")),
                table("Stock reductions at cost", ["Loss type", "BDT"],
                      ((r["loss_type"], -r["loss"]) for r in totals))]
    grouped = Movement.objects.filter(document__in=docs).values(
        "warehouse_id","warehouse__name","variant__sku").annotate(
        units=Sum("qty"), cost=Sum("value"), inbound=Max("document__date", filter=Q(qty__gt=0)),
        last_sale=Max("document__date", filter=Q(document__operation="sale", qty__lt=0))
    ).filter(units__gt=0).order_by("warehouse__name","warehouse_id","variant__sku")
    if kind == "inactive":
        grouped = grouped.filter(Q(last_sale__lt=start) | Q(last_sale__isnull=True), inbound__lt=start)
    return [table(TITLES[kind], ["Warehouse","SKU","Quantity","Stock value","Last inbound","Days since inbound","Last sale"],
                  ((r["warehouse__name"],r["variant__sku"],r["units"],r["cost"],r["inbound"],
                    (end-r["inbound"]).days if r["inbound"] else "", r["last_sale"] or "")
                   for r in grouped.iterator()))]
