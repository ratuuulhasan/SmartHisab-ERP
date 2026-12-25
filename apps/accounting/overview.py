"""Read-only active branch projections. Called inside report_snapshot."""
from collections import defaultdict
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP

from django import forms
from django.db import connection
from django.db.models import Case, F, Sum, When
from django.urls import reverse
from django.utils import timezone
from rest_framework.response import Response

from apps.catalogue.models import Kind
from apps.industry.policy import TRACE, enabled
from apps.industry.models import Trace
from apps.pos.models import Receipt
from apps.trading.models import Balance, Document, JournalTransfer, StockThreshold
from config.api_errors import error_response
from .chart import chart
from .dashboard import activity
from .reports import report


class Period(forms.Form):
    start = forms.DateField(input_formats=["%Y-%m-%d"])
    end = forms.DateField(input_formats=["%Y-%m-%d"])


def access(ctx):
    allowed = set()
    permits = ctx.subscription.permits
    if ctx.allows("pos.sell") and permits("pos"):
        allowed.add("invoices")
        if ctx.allows("pos.print"):
            allowed.add("print")
        if ctx.owner and permits("catalogue"):
            allowed.add("ranking")
    if ctx.allows("trade.view") and permits("purchasing"):
        allowed.add("contacts")
    if (ctx.allows("trade.view") and ctx.allows("warehouse.view") and ctx.allows("product.view")
            and all(permits(k) for k in ("warehouse", "catalogue", "purchasing"))):
        allowed.add("stock")
        if ctx.allows("industry.trace") and permits(TRACE) and TRACE in enabled(ctx.business):
            allowed.add("expiry")
    return allowed


def change(current, previous):
    # Negative or zero bases cannot give an unambiguous growth percentage.
    if previous <= 0:
        return None
    return str(((current - previous) * 100 / previous).quantize(Decimal(".1"), rounding=ROUND_HALF_UP))


def daily_profit(ctx, docs):
    kinds = chart(ctx.business)
    days = defaultdict(Decimal)
    pairs = JournalTransfer.objects.filter(business=ctx.business, document__in=docs)
    for day, debit, credit, amount in pairs.values_list(
            "document__date", "debit__name", "credit__name").annotate(total=Sum("amount")).order_by():
        for account, value in ((debit, -amount), (credit, amount)):
            if kinds[account]["kind"] in ("income", "expense"):
                days[day] += value
    return days


def best_sellers(ctx, start, end):
    # Count invoice products, including services and combos, never component movements.
    # Returns belong to their posting day, including the return leg of an exchange.
    with connection.cursor() as cursor:
        cursor.execute("""
            WITH posted AS (
                SELECT d.id, d.operation FROM trading_document d
                JOIN trading_postingevent e ON e.document_id=d.id AND e.business_id=d.business_id
                WHERE d.business_id=%s AND d.branch_id=%s AND d.date BETWEEN %s AND %s
                  AND d.operation IN ('sale','sale_return')
            ), sold AS (
                SELECT item.variant, item.qty
                FROM posted d JOIN pos_receipt r ON r.document_id=d.id
                CROSS JOIN LATERAL jsonb_to_recordset(r.snapshot->'lines') AS item(variant bigint, qty numeric)
                WHERE d.operation='sale' AND r.business_id=%s
                UNION ALL
                SELECT l.variant_id, -l.qty
                FROM posted d JOIN corrections_returnline l ON l.document_id=d.id
                WHERE d.operation='sale_return' AND l.business_id=%s
            )
            SELECT p.name, u.name, SUM(s.qty) AS units FROM sold s
            JOIN catalogue_variant v ON v.id=s.variant AND v.business_id=%s
            JOIN catalogue_product p ON p.id=v.product_id AND p.business_id=v.business_id
            JOIN catalogue_unit u ON u.id=p.unit_id AND u.business_id=p.business_id
            GROUP BY p.id, p.name, u.name HAVING SUM(s.qty)>0
            ORDER BY units DESC, p.id LIMIT 5
        """, [ctx.business.pk, ctx.branch.pk, start, end, ctx.business.pk, ctx.business.pk, ctx.business.pk])
        return [[name, unit, str(qty)] for name, unit, qty in cursor.fetchall()]


def stock(ctx):
    # Zero with no balance is meaningful only where the owner has configured a limit.
    # Never cross-join every product with every warehouse.
    with connection.cursor() as cursor:
        cursor.execute("""
            WITH quantities AS (
                SELECT b.warehouse_id, v.product_id, SUM(b.qty) AS qty
                FROM trading_balance b JOIN catalogue_variant v
                  ON v.id=b.variant_id AND v.business_id=b.business_id
                JOIN tenants_warehouse w ON w.id=b.warehouse_id AND w.business_id=b.business_id
                WHERE b.business_id=%s AND w.branch_id=%s GROUP BY b.warehouse_id, v.product_id
            ), limits AS (
                SELECT s.* FROM trading_stockthreshold s
                JOIN tenants_warehouse w ON w.id=s.warehouse_id AND w.business_id=s.business_id
                WHERE s.business_id=%s AND w.branch_id=%s
            )
            SELECT p.name, w.name, u.name, COALESCE(q.qty,0) AS qty, l.minimum, COUNT(*) OVER ()
            FROM quantities q FULL JOIN limits l USING (warehouse_id,product_id)
            JOIN catalogue_product p ON p.id=COALESCE(q.product_id,l.product_id)
            JOIN tenants_warehouse w ON w.id=COALESCE(q.warehouse_id,l.warehouse_id)
            JOIN catalogue_unit u ON u.id=p.unit_id AND u.business_id=p.business_id
            WHERE p.business_id=%s AND p.active AND p.kind IN (%s,%s)
              AND (COALESCE(q.qty,0)=0 OR q.qty<=l.minimum)
            ORDER BY COALESCE(q.qty,0), p.name, w.name, p.id LIMIT 10
        """, [ctx.business.pk, ctx.branch.pk, ctx.business.pk, ctx.branch.pk,
              ctx.business.pk, Kind.SIMPLE, Kind.VARIABLE])
        rows = cursor.fetchall()
    return {"count": rows[0][-1] if rows else 0, "rows": [
        [product, warehouse, unit, str(qty), str(limit) if limit is not None else None]
        for product, warehouse, unit, qty, limit, _ in rows]}


def expiring(ctx, today):
    rows = Trace.objects.filter(
        identity__business=ctx.business, identity__variant__business=ctx.business,
        document__business=ctx.business, document__branch=ctx.branch,
        document__warehouse__in=ctx.locations(), document__postingevent__isnull=False,
        identity__expiry__lte=today + timedelta(days=30)
    ).values_list("identity__variant__sku", "document__warehouse__name", "identity__code",
                  "identity__expiry").annotate(remaining=Sum("delta")).filter(
                      remaining__gt=0).order_by("identity__expiry", "identity__code", "identity_id")[:10]
    return [[sku, warehouse, code, day.isoformat(), str(qty)] for sku, warehouse, code, day, qty in rows]



def dues(ctx, posted, account):
    """Largest positive control balances through period end, independent of period start."""
    rows = JournalTransfer.objects.filter(
        business=ctx.business, document__in=posted, document__contact__business=ctx.business)
    amount = Case(When(debit__name=account, then=F("amount")),
                  When(credit__name=account, then=-F("amount")))
    if account == "Payables":
        amount = -amount
    totals = rows.values_list("document__contact_id", "document__contact__name").annotate(
        due=Sum(amount)).filter(due__gt=0).order_by("-due", "document__contact_id")[:5]
    return [[name, str(due), reverse("trade-ledger", args=[ctx.business.pk, ctx.branch.pk, pk])]
            for pk, name, due in totals]


def read(ctx, query):
    ctx.require_full_branch()
    today = timezone.localdate()
    form = Period(query)
    if (set(query) - {"start", "end", "format"} or not form.is_valid()
            or not form.cleaned_data["start"] <= form.cleaned_data["end"] <= today
            or (form.cleaned_data["end"] - form.cleaned_data["start"]).days > 365
            or form.cleaned_data["end"].toordinal() <= 30):
        return error_response("invalid_input", "Choose up to 366 days ending no later than today.", 400)
    start, end = form.cleaned_data["start"], form.cleaned_data["end"]
    grants = access(ctx)
    summary = dict(report(ctx, "dashboard", start, end)[0]["rows"])
    assets = dict(report(ctx, "balance", end, end)[0]["rows"])
    summary["Cash"] = assets.get("Cash", Decimal(0))
    payload = {"values": {k: str(v) for k, v in summary.items()}, "currency": "BDT", "today": today.isoformat()}
    if start == end == today:
        yesterday = today - timedelta(days=1)
        previous = dict(report(ctx, "dashboard", yesterday, yesterday)[0]["rows"])
        payload["comparison"] = {
            key: [str(previous[key]), change(summary[key], previous[key])]
            for key in ("Net sales", "Net purchases", "Net profit", "Expenses excluding cost of goods", "Gross margin")
        }

    posted = Document.objects.filter(business=ctx.business, branch=ctx.branch, postingevent__isnull=False,
                                     date__lte=end)
    period = posted.filter(date__gte=start)
    trend_start = end - timedelta(days=29)
    trend_docs = posted.filter(date__gte=trend_start)
    days = {day: (sales, purchases) for day, sales, purchases in activity(trend_docs, trend_start)}
    profit = daily_profit(ctx, trend_docs)
    payload["days"] = [[d.isoformat(), *map(str, days.get(d, (0, 0))), str(profit[d])]
                       for d in sorted(set(days) | set(profit))]
    recent = period.filter(journal__isnull=False).order_by("-date", "-pk").values_list(
        "pk", "date", "operation", "total").distinct()[:6]
    payload["recent"] = [[pk, day.isoformat(), op, str(total)] for pk, day, op, total in recent]
    if "invoices" in grants:
        rows = Receipt.objects.filter(business=ctx.business, document__in=period.filter(operation="sale"))
        if not ctx.owner:
            rows = rows.filter(document__actor=ctx.membership.user)
        payload["invoices"] = [
            [number, day.isoformat(), str(total), reverse("pos-receipt", args=[
                ctx.business.pk, ctx.branch.pk, pk, "80mm"]) if "print" in grants else None]
            for pk, number, day, total in rows.order_by("-document__date", "-document_id").values_list(
                "document_id", "number", "document__date", "document__total")[:5]]
    if "contacts" in grants:
        payload["customers"] = dues(ctx, posted, "Receivables")
        payload["suppliers"] = dues(ctx, posted, "Payables")
    if "ranking" in grants:
        payload["best"] = best_sellers(ctx, start, end)
    if "stock" in grants:
        payload["stock"] = stock(ctx)
    if "expiry" in grants:
        payload["expiry"] = expiring(ctx, today)
    response = Response(payload)
    response.dashboard_access = grants
    return response
