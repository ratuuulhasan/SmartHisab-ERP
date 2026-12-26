from collections import defaultdict
from decimal import Decimal
from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import BooleanField, Case, F, Q, Sum, Value, When, Window
from django.db.models.functions import Coalesce

from apps.trading.models import Document, JournalTransfer, Movement
from .chart import LIQUID, chart
from .models import BankMatch, FiscalYear, Statement
from .dashboard import activity, stock_items
from .operations_reports import TITLES, operational_tables

ZERO = Decimal("0.00")
REPORTS = {**TITLES, "dashboard":"Business dashboard","inventory":"Stock by item","trial":"Trial balance","profit":"Profit and loss","balance":"Balance sheet","cash":"Cash flow",
           "ledger":"General ledger","parties":"Customer and supplier subledgers","tax":"Sales and purchase VAT",
           "bank":"Bank reconciliation","chart":"Chart of accounts","stock":"Inventory reconciliation"}


def table(title, headings, rows):
    return {"title":title,"headings":headings,"rows":list(rows)}


def open_items(docs):
    balances = defaultdict(lambda: [ZERO,ZERO])
    for d in docs.filter(contact__isnull=False).select_related("source__source","receipt","settlement").iterator():
        op,sign,original = d.operation,1,d
        if op=="reverse" and d.source_id:
            original,op,sign = d.source,d.source.operation,-1
        ar = ap = ZERO
        if op=="sale":
            ar = original.receipt.due
        elif op=="opening_ar":
            ar = original.total
        elif op in ("receive","opening_ap"):
            ap = original.total
        elif op in ("collection","book_collect"):
            ar = -original.total
        elif op in ("payment","book_pay"):
            ap = -original.total
        elif op=="sale_return":
            ar = -original.settlement.applied_due
        elif op=="purchase_return":
            ap = -original.settlement.applied_due
        balances[d.contact_id][0] += sign*ar
        balances[d.contact_id][1] += sign*ap
    return balances


def report(ctx,kind,start,end,*,all_branches=False,account="",contact=None,lazy_rows=False):
    if all_branches and not ctx.owner:
        raise PermissionDenied
    if kind not in REPORTS or start>end:
        raise ValidationError("Invalid report or date range.")
    chart_rows = chart(ctx.business) if account or kind not in (*TITLES,"inventory","ledger","parties") else {}
    if account and account not in chart_rows:
        raise ValidationError("Unknown chart account.")
    docs = Document.objects.filter(business=ctx.business,date__lte=end,postingevent__isnull=False)
    if not all_branches:
        if kind in ("inventory", "dashboard"):
            docs = ctx.documents(docs)
        else:
            ctx.require_full_branch()
            docs = docs.filter(branch=ctx.branch)
    if kind=="inventory":
        items = stock_items(docs)
        return [{"title":"Stock by item","headings":["Warehouse","SKU","Product","Quantity","Stock value"],
                 "rows":items if lazy_rows else list(items)}]
    pairs = JournalTransfer.objects.filter(business=ctx.business,document__in=docs)
    if contact:
        docs = docs.filter(contact_id=contact)
        pairs = pairs.filter(document__contact_id=contact)
    if kind in TITLES:
        from apps.subscriptions.policy import policy
        show_commissions = (kind == "employees" and ctx.allows("commissions.manage")
                            and policy(ctx.business).permits("commissions"))
        return operational_tables(kind, docs, pairs, start, end, table, show_commissions)
    def grouped(query):
        return query.values_list("debit__name","credit__name").annotate(value=Sum("amount")).order_by()
    def turnover(query):
        out = defaultdict(lambda:[ZERO,ZERO])
        for debit,credit,value in grouped(query):
            out[debit][0] += value
            out[credit][1] += value
        return out
    if kind=="chart":
        return [table("Chart",["Code","Account","Class","Cash flow","Active"],
                      ((r["code"],r["name"],r["kind"],r["flow"],r["active"]) for r in sorted(chart_rows.values(),key=lambda r:r["code"])))]
    before = pairs.filter(document__date__lt=start)
    during = pairs.filter(document__date__gte=start)
    opening = defaultdict(lambda:[ZERO,ZERO])
    current = defaultdict(lambda:[ZERO,ZERO])
    if kind == "ledger":
        # A running balance needs only the selected account's opening turnover.
        if account:
            opening.update(turnover(before.filter(Q(debit__name=account)|Q(credit__name=account))))
    elif kind != "parties":
        # Read historical and current totals in one grouped scan.
        period = Case(When(document__date__lt=start,then=Value(True)),
                      default=Value(False),output_field=BooleanField())
        grouped_periods = pairs.annotate(prior_period=period).values_list(
            "debit__name","credit__name","prior_period").annotate(value=Sum("amount")).order_by()
        for debit,credit,prior_period,value in grouped_periods:
            bucket = opening if prior_period else current
            bucket[debit][0] += value
            bucket[credit][1] += value
    def net(row):
        return row[0]-row[1]
    names = sorted(set(opening)|set(current),key=lambda n:chart_rows[n]["code"])
    balances = {n:net(opening[n])+net(current[n]) for n in names}
    if kind=="dashboard":
        days = activity(docs,start)
        profit = -sum((net(current[n]) for n in names if chart_rows[n]["kind"] in ("income","expense")),ZERO)
        return [table("Summary",["Metric","BDT"],[
            ("Net sales",sum((r[1] for r in days),ZERO)),("Net purchases",sum((r[2] for r in days),ZERO)),
            ("Net profit",profit),
            ("Gross margin", -net(current["Sales"]) - net(current["Cost of goods sold"])),
            ("Expenses excluding cost of goods", sum((net(current[n]) for n in names
                if chart_rows[n]["kind"] == "expense" and n != "Cost of goods sold"), ZERO)),
            ("Customer due", balances.get("Receivables", ZERO)),
            ("Supplier due", -balances.get("Payables", ZERO)),
            ("Closing stock value",balances.get("Stock",ZERO))]),
            table("Sales and purchases",["Date","Net sales","Net purchases"],days)]
    if kind=="trial":
        rows = [(n,net(opening[n]),*current[n],max(balances[n],ZERO),max(-balances[n],ZERO)) for n in names]
        totals = ["Total",*(sum(col,ZERO) for col in zip(*(r[1:] for r in rows)))] if rows else ["Total",*[ZERO]*5]
        return [table("Trial balance",["Account","Opening (Dr − Cr)","Debits","Credits","Closing Dr","Closing Cr"],[*rows,totals])]
    if kind=="profit":
        rows = [(n,chart_rows[n]["kind"],-net(current[n])) for n in names if chart_rows[n]["kind"] in ("income","expense")]
        return [table("Recognized results",["Account","Class","Income / (expense)"],[*rows,("Net profit","",sum((r[2] for r in rows),ZERO))])]
    if kind=="balance":
        year = FiscalYear.objects.filter(business=ctx.business,start__lte=end,end__gte=end).first()
        cutoff = year.start if year else end.replace(month=1,day=1)
        prior = turnover(pairs.filter(document__date__lt=cutoff))
        results = [n for n in names if chart_rows[n]["kind"] in ("income","expense")]
        retained = -sum((net(prior[n]) for n in results),ZERO)
        profit = -sum((balances[n] for n in results),ZERO)-retained
        assets = [(n,v) for n,v in balances.items() if chart_rows[n]["kind"]=="asset"]
        claims = [(n,-v) for n,v in balances.items() if chart_rows[n]["kind"] in ("liability","equity")]
        claims.extend([("Prior earnings",retained),("Fiscal year earnings",profit)])
        return [table("Assets",["Account","BDT"],[*assets,("Total assets",sum((r[1] for r in assets),ZERO))]),
                table("Liabilities and equity",["Account","BDT"],[*claims,("Total liabilities and equity",sum((r[1] for r in claims),ZERO))])]
    if kind=="cash":
        flows = defaultdict(lambda:ZERO)
        for debit,credit,value in grouped(during):
            if (debit in LIQUID)!=(credit in LIQUID):
                other = credit if debit in LIQUID else debit
                flows[chart_rows[other]["flow"]] += value if debit in LIQUID else -value
        return [table("Cash, bank and wallets",["Classification","BDT"],[
            ("Opening",sum((net(opening[n]) for n in LIQUID),ZERO)),
            *((name,flows[name]) for name in ("operating","investing","financing")),
            ("Closing",sum((balances.get(n,ZERO) for n in LIQUID),ZERO))])]
    if kind=="parties":
        items = open_items(docs)
        controls = defaultdict(lambda:[ZERO,ZERO])
        labels = dict(docs.exclude(contact=None).values_list("contact_id","contact__name"))
        for pk,debit,credit,value in pairs.values_list("document__contact_id","debit__name","credit__name").annotate(v=Sum("amount")).order_by():
            controls[pk][0] += value*((debit=="Receivables")-(credit=="Receivables"))
            controls[pk][1] += value*((credit=="Payables")-(debit=="Payables"))
        ids = set(items)|{pk for pk,v in controls.items() if any(v)}
        rows = [(labels.get(pk,"Unassigned"),*items[pk],*controls[pk],items[pk][0]-controls[pk][0],items[pk][1]-controls[pk][1]) for pk in sorted(ids,key=lambda x:x or 0)]
        return [table("Open items versus control accounts",["Contact","AR open","AP open","AR ledger","AP ledger","AR difference","AP difference"],rows)]
    if kind=="stock":
        values = Movement.objects.filter(business=ctx.business,document__in=docs).values_list(
            "warehouse__name").annotate(value=Sum("value")).order_by("warehouse__name")
        warehouses = list(values)
        stock = sum((v for _,v in warehouses),ZERO)
        book = balances.get("Stock",ZERO)
        return [table("Stock on hand",["Warehouse","Movement value"],warehouses),
                table("Inventory control",["Movement value","Stock ledger","Difference"],[(stock,book,stock-book)])]
    if kind=="bank":
        statements = Statement.objects.filter(business=ctx.business,end__lte=end)
        if not all_branches:
            statements = statements.filter(branch=ctx.branch)
        unsettled = pairs.filter(Q(debit__name="Bank")|Q(credit__name="Bank")).filter(Q(bankmatch__isnull=True)|Q(bankmatch__statement__end__gt=end))
        cleared = sum((s.closing for s in statements.order_by("branch_id","-end").distinct("branch_id")),ZERO)
        pending = [(p.pk,p.document.date,p.document_id,p.amount if p.debit.name=="Bank" else -p.amount)
                   for p in unsettled.select_related("debit","document").order_by("document__date","pk")]
        book = balances.get("Bank",ZERO)
        return [table("Reconciliation as of end date",["Bank ledger","Statement balance","Outstanding","Difference"],
                      [(book,cleared,sum((row[-1] for row in pending),ZERO),book-cleared-sum((row[-1] for row in pending),ZERO))]),
                table("Unmatched bank entries",["Pair ID","Date","Document","Signed BDT"],pending),
                table("Final statements",["Start","End","Opening","Closing"],statements.order_by("-end").values_list("start","end","opening","closing")),
                table("Cleared entries",["Statement","Date","Bank reference","Pair ID","BDT"],
                      BankMatch.objects.filter(statement__in=statements).order_by("date","pk").values_list("statement_id","date","reference","pair_id","value"))]
    if kind=="tax":
        account = "Output tax"
    order = ["document__date","document_id","pk"]
    logs = during
    if account:
        logs = logs.filter(Q(debit__name=account)|Q(credit__name=account))
        signed = Case(When(debit__name=account,then=F("amount")),default=-F("amount"))
        running = Window(Sum(signed),order_by=order) + Value(net(opening[account]))
    else:
        running = Value("")
    rows = logs.annotate(reason=Coalesce("document__memo__reason",Value("")),party=Coalesce("document__contact__name",Value("")),
                         running=running).order_by(*order).values_list("document__date","document_id","document__operation",
                         "reason","party","debit__name","credit__name","amount","running")
    ledger = {"title":account or "All postings","headings":["Date","Document","Operation","Reason","Contact","Debit","Credit","BDT","Balance (Dr − Cr)"],
              "rows":rows if lazy_rows else list(rows)}
    if kind=="tax":
        from .vat import vat_tables
        breakdown = vat_tables(ctx.business, docs.filter(date__gte=start), current, balances, table)
        return [table("Output tax payable",["Opening","Debits","Credits","Closing"],
                      [(-net(opening[account]),*current[account],-balances.get(account,ZERO))]),ledger, *breakdown,
                table("Recoverable input VAT",["Opening","Debits","Credits","Closing"],
                      [(net(opening["Input VAT"]),*current["Input VAT"],balances.get("Input VAT",ZERO))])]
    return [ledger]
