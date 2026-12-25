"""Report posted tax without repricing merchandise or offsetting control accounts."""
from collections import defaultdict
from decimal import Decimal

from apps.corrections.models import ReturnLine
from apps.pos.models import Receipt
from apps.trading.models import Movement

ZERO = Decimal("0.00")


def vat_tables(business, docs, current, balances, table):
    # docs already enforces posting status, tenant, branch, contact and period.
    amounts = defaultdict(lambda: [ZERO] * 4)

    def record(rate, column, tax):
        if rate is not None and tax is not None:
            amounts[Decimal(str(rate))][column] += Decimal(str(tax))

    sales = Receipt.objects.filter(business=business, document__in=docs.filter(operation="sale"))
    for lines in sales.values_list("snapshot__lines", flat=True).iterator(chunk_size=128):
        for line in lines or ():
            record(line.get("rate"), 0, line.get("tax"))

    returns = ReturnLine.objects.filter(
        business=business, document__in=docs.filter(operation__in=["sale_return", "purchase_return"]))
    for op, detail, tax in returns.values_list("document__operation", "snapshot", "tax").iterator():
        if op == "sale_return":
            record(detail.get("rate"), 1, tax)
        else:
            record(detail.get("vat_rate"), 3, tax)

    movements = Movement.objects.filter(business=business, document__operation="receive",
                                        purchase_terms__isnull=False)
    # A reversal can fall in a later period. Read the original rate, not today's settings.
    reversed_ids = docs.filter(operation="reverse", source__business=business,
                               source__operation="receive").values("source_id")
    for ids, column in ((docs.filter(operation="receive"), 2), (reversed_ids, 3)):
        for terms in movements.filter(document__in=ids).values_list("purchase_terms", flat=True).iterator():
            record(terms.get("vat_rate"), column, terms.get("input_vat"))

    refunds, sales_tax = current["Output tax"]
    purchases, credits = current["Input VAT"]
    difference = [value - sum((row[i] for row in amounts.values()), ZERO)
                  for i, value in enumerate((sales_tax, refunds, purchases, credits))]
    rows = [(f"{rate.normalize():f}%", *amounts[rate]) for rate in sorted(amounts)]
    if any(difference):
        rows.append(("Unallocated", *difference))

    def position(title, output, acquired):
        return table(title, ["Net sales tax", "Net input VAT", "Estimated payable", "Excess input VAT"],
                     [(output, acquired, max(output - acquired, ZERO), max(acquired - output, ZERO))])

    return [
        position("Selected period", sales_tax - refunds, purchases - credits),
        position("Including opening balances", -balances.get("Output tax", ZERO), balances.get("Input VAT", ZERO)),
        table("VAT by recorded rate", ["Rate", "Sales tax", "Sales returns", "Purchase VAT",
                                      "Purchase returns and reversals"], rows),
    ]
