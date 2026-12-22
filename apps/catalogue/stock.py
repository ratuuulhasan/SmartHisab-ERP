"""Read-only variant and stock presentation for catalogue and checkout."""
from decimal import Decimal

from django.db.models import Sum
from django.http import Http404

from apps.trading.models import Balance

from .models import Kind


def can_read_stock(ctx, plan):
    return bool(ctx.branch and ctx.allows("trade.view") and plan.permits("purchasing", "read"))


def options(item):
    pairs = [(s.option.attribute.name, s.option.name) for s in item.attributes]
    return sorted(pairs, key=lambda pair: pair[0].casefold() not in ("size", "সাইজ", "মাপ"))


def on_hand(ctx, items, warehouse=None):
    ids = [item.pk for item in items if item.product.kind in (Kind.SIMPLE, Kind.VARIABLE)]
    if not ids:
        return {}
    locations = ctx.locations()
    if warehouse is not None:
        locations = locations.filter(pk=warehouse)
    amounts = Balance.objects.filter(
        business=ctx.business, warehouse__in=locations, variant_id__in=ids,
    ).values("variant_id").annotate(total=Sum("qty"))
    result = dict.fromkeys(ids, Decimal(0))
    result.update((row["variant_id"], row["total"]) for row in amounts)
    return result


def matrix(ctx, product, items, plan, selected):
    if not can_read_stock(ctx, plan) or product.kind not in (Kind.SIMPLE, Kind.VARIABLE):
        return None
    warehouses = list(ctx.locations().order_by("name", "pk").values("pk", "name"))
    if not warehouses:
        return None
    warehouse = None
    if selected:
        warehouse = next((row for row in warehouses if str(row["pk"]) == selected), None)
        if warehouse is None:
            raise Http404
    amounts = on_hand(ctx, items, warehouse["pk"] if warehouse else None)
    result = {"warehouses": warehouses, "warehouse": warehouse,
              "total": sum(amounts.values(), Decimal(0)), "rows": []}
    cells = {}
    axes = None
    for item in items:
        pairs = options(item)
        item.on_hand = amounts[item.pk]
        names = tuple(name for name, _ in pairs)
        values = tuple(value for _, value in pairs)
        if axes is None:
            axes = names
        cells[values] = item
        if axes != names:
            axes = ()
    # Never collapse a sparse or ambiguous multi-axis catalogue into incorrect totals.
    if axes and len(axes) == 2 and len(cells) == len(items):
        columns = sorted({col for _, col in cells})
        labels = {label for label, _ in cells}
        if len(columns) <= 24 and len(labels) * len(columns) <= 2000:
            result.update(axes=axes, columns=columns)
            for label in sorted(labels, key=lambda v: (len(v), v.casefold())):
                row = [cells.get((label, column)) for column in columns]
                result["rows"].append((label, row, sum(item.on_hand for item in row if item)))
            return result
    result["flat"] = items
    return result
