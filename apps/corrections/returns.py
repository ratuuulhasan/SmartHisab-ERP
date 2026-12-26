from collections import defaultdict
from decimal import Decimal
from uuid import uuid5

from django.core.exceptions import PermissionDenied, ValidationError
from django.db.models import Sum
from django.shortcuts import get_object_or_404
from apps.catalogue.models import Variant
from apps.pos import services as pos
from apps.trading.models import Document
from apps.trading.services import account_due, contact_debit_balance, entry, money
from .models import ReturnLine, Settlement
from .stock import MICRO, issue, movement


def store_balance(customer):
    return -contact_debit_balance(customer,"Store credit")


def portion(original,before,after,quantity):
    original = Decimal(original)
    return money(original*after/quantity) - money(original*before/quantity)


def allocate(req):
    purchase = req.kind=="purchase_return"
    source = req.source
    if source.followups.filter(operation="reverse").exists():
        raise ValidationError("The original document was reversed.")
    if purchase:
        original = {m.variant_id:{"qty":m.qty,"net":m.value,
                    "tax":(m.purchase_terms or {}).get("input_vat", 0),
                    "freight":m.freight,"unit_cost":m.unit_cost,
                    **({k:m.purchase_terms[k] for k in ("gross","discount","vat_rate")}
                       if m.purchase_terms else {})}
                    for m in source.movements.all()}
    else:
        original = {line["variant"]:line for line in source.receipt.snapshot["lines"]}
    result = []
    for line in req.payload["lines"]:
        pk = line["variant"]
        if pk not in original:
            raise ValidationError("Variant is absent from the original document.")
        row = original[pk]
        v = get_object_or_404(Variant,business=req.business,pk=pk)
        qty = Decimal(line["qty"])
        sold = Decimal(row["qty"])
        previous = source.return_allocations.filter(variant=v).aggregate(v=Sum("qty"))["v"] or 0
        end = previous + qty
        if end > sold:
            raise ValidationError(f"Return exceeds the eligible quantity of {v.sku}.")
        def share(value):
            return portion(value,previous,end,sold)
        detail = {k:share(row[k]) for k in ("gross","discount","invoice_discount","freight") if k in row}
        for k in ("price","rate","inclusive","unit_cost","vat_rate"):
            if k in row:
                detail[k] = row[k]
        parts = []
        for part in row.get("stock",[]):
            part_qty = Decimal(part["qty"])*qty/sold
            if part_qty != part_qty.quantize(MICRO):
                raise ValidationError("Return quantity cannot be represented in the component stock unit.")
            parts.append({"variant":part["variant"],"qty":part_qty,"cost":share(part["cost"])})
        detail["stock"] = parts
        detail["recoverable"] = Decimal(line.get("recoverable",0))
        if detail["recoverable"] > sum(p["cost"] for p in parts):
            raise ValidationError("Recoverable value exceeds original returned cost.")
        result.append({"variant":v,"qty":qty,"net":share(row["net"]),"tax":share(row["tax"]),
                       "disposition":line.get("disposition","resellable"),"snapshot":detail})
    return result


def sale_stock(doc,lines):
    restock = defaultdict(lambda:[Decimal(0),Decimal(0)])
    for line in lines:
        parts = line["snapshot"]["stock"]
        cost = sum(p["cost"] for p in parts)
        disposition = line["disposition"]
        if disposition=="resellable":
            for p in parts:
                bucket = restock[p["variant"]]
                bucket[0] += p["qty"]
                bucket[1] += p["cost"]
            entry(doc,"Stock","Cost of goods sold",cost)
        else:
            from apps.industry.tracking import allocate
            for part in parts:
                variant = get_object_or_404(Variant, business=doc.business, pk=part["variant"])
                allocate(doc, variant, part["qty"], discarded=True)
            recoverable = line["snapshot"]["recoverable"]
            entry(doc,"Quarantine","Cost of goods sold",recoverable)
            entry(doc,"Stock loss","Cost of goods sold",cost-recoverable)
    for pk,(qty,value) in sorted(restock.items()):
        movement(doc,get_object_or_404(Variant,business=doc.business,pk=pk),qty,value)


def settle(ctx,user,req,doc,lines,shift_id,reference=None):
    from apps.accounting import wallets
    settings = req.payload
    sale = req.kind != "purchase_return"
    due = pos.outstanding(req.source.receipt) if sale else account_due(req.source)
    applied = min(doc.total,due)
    remainder = doc.total - applied
    method = settings["payout"]
    exchange = Decimal(0)
    replacement = shift = None
    if sale:
        sale_stock(doc,lines)
        from apps.engagement.benefits import returned
        returned(req.source,doc,lines)
        entry(doc,"Sales","Return clearing",sum(row["net"] for row in lines))
        entry(doc,"Output tax","Return clearing",sum(row["tax"] for row in lines))
        entry(doc,"Return clearing","Receivables",applied)
        if req.kind=="exchange":
            from apps.subscriptions.policy import require_access
            require_access(ctx.business,"pos","write")
            if not ctx.allows("pos.sell"):
                raise PermissionDenied
            data = dict(settings["replacement"],customer=req.source.contact_id,shift=shift_id,
                        key=str(uuid5(doc.key,"replacement")))
            if Document.objects.filter(business=ctx.business,key=data["key"]).exists():
                raise ValidationError("Replacement key is already in use.")
            exchange = min(remainder,Decimal(data["expected"]))
            replacement = pos._post(ctx, user, "sale", data, exchange_credit=exchange,
                                    exchange_date=doc.date).document
            remainder -= exchange
        if method=="credit" and remainder and not doc.contact_id:
            raise ValidationError("Store credit requires a named customer.")
        if method=="cash" and remainder:
            shift = get_object_or_404(pos.own_shifts(ctx,user),pk=shift_id,closed=None)
            if remainder > pos.shift_cash(shift):
                raise ValidationError("Insufficient cash in the open drawer.")
        from apps.pos.cards import validate_refund
        reserved = validate_refund(ctx, req.source, method, remainder, exchange)
        wallets.refund(ctx, req.source, doc, method, reference, remainder, exchange, reserved)
        account = {"cash":"Cash","bank":"Bank","card":"Bank","credit":"Store credit", **wallets.WALLETS}[method]
        entry(doc,"Return clearing",account,remainder)
    else:
        for line in lines:
            value = issue(doc,line["variant"],line["qty"])
            line["snapshot"]["carrying_cost"] = value
            original = line["net"]
            entry(doc,"Return clearing","Input VAT",line["tax"])
            entry(doc,"Return clearing","Stock",value)
            if value > original:
                entry(doc,"Purchase variance","Return clearing",value-original)
            elif original > value:
                entry(doc,"Return clearing","Purchase variance",original-value)
        entry(doc,"Payables","Return clearing",applied)
        entry(doc,"Bank" if method=="bank" else "Supplier credit","Return clearing",remainder)
    Settlement.objects.create(business=ctx.business,document=doc,replacement=replacement,shift=shift,
                              applied_due=applied,exchanged=exchange,**({} if method in wallets.WALLETS else {method:remainder}))
    for row in lines:
        row["snapshot"] = pos.snapshot(row["snapshot"])
        ReturnLine.objects.create(business=ctx.business,source=req.source,document=doc,**row)
