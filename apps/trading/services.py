"""Tenant purchase posting. All write entry points serialize on the verified business."""
import hashlib
import json
import time
from decimal import Decimal, ROUND_HALF_UP, localcontext

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import OperationalError, transaction
from django.db.models import Q, Sum
from django.shortcuts import get_object_or_404
from django.utils import timezone
from rest_framework import serializers

from apps.catalogue.models import Variant
from apps.accounting.calendar import require_open
from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from .purchase_terms import price_receipt
from .models import ControlAccount, Balance, Contact, Document, JournalTransfer, Movement, OrderLine, PostingEvent

GRANTS = {"order": "purchase.order", "receive": "purchase.receive", "payment": "purchase.pay",
          "opening": "stock.open", "opening_ap": "stock.open", "opening_ar": "stock.open",
          "reverse": "trade.reverse"}
LABELS = {"order": "Purchase order", "receive": "Receive goods", "payment": "Supplier payment",
          "opening": "Opening stock", "opening_ap": "Opening supplier due",
          "opening_ar": "Opening customer due", "reverse": "Reverse posting"}
ACCOUNTS = {"Payroll expense":"expense", "Payroll deductions payable":"liability",
            "Card clearing":"asset", "Card fees":"expense",
            "bKash wallet":"asset", "Nagad wallet":"asset", "Wallet fees":"expense",
            "Production clearing":"asset", "Stock": "asset", "Cash": "asset", "Bank": "asset", "Receivables": "asset",
            "Payables": "liability", "Opening equity": "equity", "Sales": "income",
            "Input VAT": "asset", "Output tax": "liability", "Cost of goods sold": "expense",
            "Return clearing": "asset", "Store credit": "liability", "Supplier credit": "asset",
            "Stock in transit": "asset", "Quarantine": "asset", "Stock loss": "expense",
            "Stock gain": "income", "Purchase variance": "expense",
            "Gift card liability":"liability","Loyalty rewards":"expense",
            "Commission expense":"expense","Commission payable":"liability"}
CENT = Decimal(".01")
MAX_AMOUNT = Decimal("999999999999999999.99")
MAX_QTY = Decimal("999999999999.999999")


class KeyConflict(ValidationError):
    pass


def money(value):
    result = value.quantize(CENT, rounding=ROUND_HALF_UP)
    if abs(result) > MAX_AMOUNT:
        raise ValidationError("Amount exceeds the supported range.")
    return result


def scope(user, session, business, branch, grant="trade.view", write=False):
    ctx = resolve(user, session, lock=write)
    if not ctx.branch or ctx.branch.pk != branch or ctx.business.pk != business:
        raise PermissionDenied("Select this business and branch again.")
    if not ctx.allows("trade.view") or not ctx.allows(grant):
        raise PermissionDenied
    require_access(ctx.business, "purchasing", "write" if write else "read")
    return ctx


def percentage():
    return serializers.DecimalField(max_digits=7, decimal_places=4, min_value=0, max_value=100, required=False)


class LineInput(serializers.Serializer):
    discount = serializers.DecimalField(max_digits=20, decimal_places=2, min_value=0, required=False)
    discount_percent = percentage()
    variant = serializers.IntegerField(min_value=1)
    qty = serializers.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"))
    unit_cost = serializers.DecimalField(max_digits=18, decimal_places=6, min_value=0, required=False)


class Command(serializers.Serializer):
    vat_rate = percentage()
    tracking = serializers.CharField(max_length=16000, required=False)
    key = serializers.UUIDField()
    date = serializers.DateField()
    warehouse = serializers.IntegerField(min_value=1, required=False)
    contact = serializers.IntegerField(min_value=1, required=False)
    source = serializers.IntegerField(min_value=1, required=False)
    amount = serializers.DecimalField(max_digits=20, decimal_places=2, min_value=CENT, required=False)
    landed = serializers.DecimalField(max_digits=20, decimal_places=2, min_value=0, required=False)
    account = serializers.ChoiceField(choices=["Cash","Bank","Supplier credit"], required=False)
    lines = LineInput(many=True, allow_empty=False, max_length=100, required=False)


FIELDS = {"order": {"warehouse","contact","lines"}, "opening": {"warehouse","lines"},
          "receive": {"source","lines"}, "payment": {"source","amount","account"},
          "opening_ar": {"contact","amount"}, "opening_ap": {"contact","amount"}, "reverse": {"source"}}


def validated(operation, raw):
    form = Command(data=raw)
    form.is_valid(raise_exception=True)
    data = form.validated_data
    required = FIELDS[operation] | {"date","key"}
    allowed = required | ({"landed", "vat_rate"} if operation == "receive" else set())
    if operation in ("opening", "receive"):
        allowed.add("tracking")
    if required - data.keys() or set(raw) - allowed:
        raise ValidationError("Missing or unexpected fields for this operation.")
    if data["date"] > timezone.localdate():
        raise ValidationError("Future posting dates are unavailable.")
    if "lines" in data:
        expected = {"variant","qty"} if operation == "receive" else {"variant","qty","unit_cost"}
        optional = {"discount", "discount_percent"} if operation == "receive" else set()
        if any(set(line) - optional != expected for line in raw["lines"]):
            raise ValidationError("Check each line's quantity and price fields.")
        # Explicit zero adjustments must replay the original legacy request.
        if operation == "receive":
            if not data.get("vat_rate"):
                data.pop("vat_rate", None)
            for line in data["lines"]:
                for field in optional:
                    if not line.get(field):
                        line.pop(field, None)
        data["lines"].sort(key=lambda line: line["variant"])
        if len({row["variant"] for row in data["lines"]}) != len(data["lines"]):
            raise ValidationError("Combine duplicate variants on one line.")
    return data


def check_allocation_date(source, day):
    # Current due includes reversals. A later reversal cannot finance an earlier payment.
    if source.followups.filter(followups__operation="reverse", followups__date__gt=day).exists():
        raise ValidationError("Payment date precedes an allocation reversal.")


def account_due(doc):
    """Receipt/opening payable less active payments applied to that exact document."""
    if doc.followups.filter(operation="reverse").exists():
        return Decimal(0)
    settled = doc.followups.filter(operation__in=["payment","book_pay","book_collect"]).exclude(followups__operation="reverse")
    returned = doc.followups.filter(operation="purchase_return").aggregate(v=Sum("settlement__applied_due"))["v"] or 0
    return doc.total - (settled.aggregate(value=Sum("total"))["value"] or 0) - returned


def contact_debit_balance(contact, account):
    entries = JournalTransfer.objects.filter(business=contact.business, document__contact=contact)
    totals = entries.aggregate(debits=Sum("amount",filter=Q(debit__name=account)),
                               credits=Sum("amount",filter=Q(credit__name=account)))
    return (totals["debits"] or Decimal(0)) - (totals["credits"] or Decimal(0))


def credit_available(contact):
    # The shared contact limit covers every branch. Caller must hold tenant lock before granting credit.
    return contact.credit_limit - contact_debit_balance(contact,"Receivables")


def check_credit(contact, value):
    if not contact.customer or value > credit_available(contact):
        raise ValidationError("Customer credit limit exceeded.")


def entry(doc, debit, credit, value):
    if value:
        def account(name):
            return ControlAccount.objects.get_or_create(business=doc.business, name=name, defaults={"kind": ACCOUNTS[name]})[0]
        JournalTransfer.objects.create(business=doc.business, document=doc, debit=account(debit),
                                       credit=account(credit), amount=value)


def move(doc, variant, qty, value, unit_cost, freight, terms=None):
    balances = Balance.objects.select_for_update()
    balance, _ = balances.get_or_create(business=doc.business, warehouse=doc.warehouse, variant=variant)
    balance.qty += qty
    balance.value = money(balance.value + value)
    if not 0 <= balance.qty <= MAX_QTY or balance.value < 0 or (not balance.qty and balance.value):
        raise ValidationError("Invalid resulting stock balance.")
    balance.save(update_fields=["qty","value"])
    movement = Movement.objects.create(business=doc.business, document=doc, warehouse=doc.warehouse, variant=variant,
                            qty=qty, value=value, unit_cost=unit_cost, freight=freight, purchase_terms=terms)
    from apps.industry.tracking import allocate
    allocate(doc, variant, qty, movement)


def purchase_lines(ctx, operation, data, source):
    result = []
    for line in data["lines"]:
        variant = get_object_or_404(Variant, pk=line["variant"], business=ctx.business, product__active=True,
                                    product__kind__in=["simple","variable"])
        qty = line["qty"]
        previous = 0
        if operation == "receive":
            ordered = get_object_or_404(OrderLine, document=source, variant=variant)
            receipts = Movement.objects.filter(document__source=source, variant=variant).exclude(document__followups__operation="reverse")
            previous = receipts.aggregate(v=Sum("qty"))["v"] or 0
            if qty + previous > ordered.qty:
                raise ValidationError("Quantity exceeds the remaining purchase order.")
            price = ordered.unit_cost
        else:
            price = line["unit_cost"]
        value = money((previous + qty) * price) - money(previous * price)
        result.append((variant, qty, price, value))
    return result


def post(user, session, business, branch, operation, raw):
    if operation not in GRANTS:
        raise ValidationError("Unknown operation.")
    for attempt in range(3):
        try:
            with transaction.atomic(), localcontext() as precision:
                precision.prec = 50
                return _post(user, session, business, branch, operation, raw)
        except OperationalError as exc:
            if getattr(exc.__cause__, "sqlstate", None) not in {"40001","40P01"} or attempt == 2:
                raise
            time.sleep(.03 * (attempt + 1))


def _post(user, session, business, branch, operation, raw):
    ctx = scope(user, session, business, branch, GRANTS[operation], write=True)
    data = validated(operation, raw)
    digest = hashlib.sha256(json.dumps([branch, operation, data], default=str, sort_keys=True).encode()).hexdigest()
    prior = Document.objects.filter(business=ctx.business, key=data["key"]).first()
    if prior:
        if prior.digest != digest:
            raise KeyConflict("Posting key already used for a different command.")
        return get_object_or_404(ctx.documents(Document.objects.all()), pk=prior.pk)
    source = warehouse = contact = None
    if "source" in data:
        source = get_object_or_404(ctx.documents(Document.objects.all()).select_for_update(of=('self',)), pk=data["source"])
        if source.date > data["date"] or source.followups.filter(operation="reverse").exists():
            raise ValidationError("Invalid source date or reversed document.")
        warehouse, contact = source.warehouse, source.contact
    if "warehouse" in data:
        warehouse = get_object_or_404(ctx.locations(), pk=data["warehouse"])
    if "contact" in data:
        contact = get_object_or_404(Contact, business=ctx.business, pk=data["contact"],
                                    **({"customer": True} if operation == "opening_ar" else {"supplier": True}))
    if operation == "receive" and source.operation != "order":
        raise ValidationError("Select a purchase order.")
    total = data.get("amount", 0)
    freight = data.get("landed", 0)
    lines, terms, vat = [], {}, Decimal(0)
    if "lines" in data:
        lines = purchase_lines(ctx, operation, data, source)
        if operation == "receive":
            lines, terms, subtotal, vat = price_receipt(data, lines, money)
        else:
            subtotal = money(sum(row[3] for row in lines))
        if freight and not subtotal:
            raise ValidationError("Freight requires a positive merchandise subtotal.")
        total = money(subtotal + freight + vat)
    if operation == "payment":
        check_allocation_date(source, data["date"])
    if operation == "payment" and (source.operation not in {"receive","opening_ap"} or total > account_due(source)):
        raise ValidationError("Payment exceeds the eligible supplier due.")
    if operation=="payment" and data["account"]=="Supplier credit":
        require_access(ctx.business,"corrections","write")
        if total > contact_debit_balance(contact,"Supplier credit"):
            raise ValidationError("Insufficient supplier credit.")
    if operation == "opening_ar":
        check_credit(contact, total)
    if operation == "reverse":
        if source.operation not in {"receive","payment","opening","opening_ar","opening_ap"} or source.followups.exclude(followups__operation="reverse").exists():
            raise ValidationError("Reverse dependent payments first or select a posted transaction.")
        if source.followups.filter(followups__date__gt=data["date"]).exists():
            raise ValidationError("Reversal date precedes a dependent payment reversal.")
        total = source.total
    require_open(ctx.business, data["date"])
    doc = Document.objects.create(business=ctx.business, branch=ctx.branch, actor=user, key=data["key"], digest=digest,
                                  operation=operation, source=source, warehouse=warehouse, contact=contact,
                                  date=data["date"], total=total, landed=freight)
    allocated = cumulative = 0
    from apps.industry.tracking import prepare, finish
    prepare(doc, data.get("tracking"))
    for variant, qty, cost, value in lines:
        if operation == "order":
            OrderLine.objects.create(business=ctx.business, document=doc, variant=variant, qty=qty, unit_cost=cost)
            continue
        history = Movement.objects.filter(business=ctx.business, warehouse=warehouse, variant=variant)
        effective = history.exclude(document__operation="reverse").exclude(document__followups__operation="reverse")
        if operation == "opening" and effective.exists():
            raise ValidationError("Opening stock must be the first movement.")
        if history.filter(document__date__gt=doc.date).exists():
            raise ValidationError("Stock posting precedes a later movement.")
        cumulative += value
        target = money(freight * cumulative / subtotal) if freight else 0
        share = target - allocated
        move(doc, variant, qty, value + share, cost, share, terms.get(variant.pk))
        allocated = target
    if operation == "opening":
        entry(doc, "Stock", "Opening equity", total)
    elif operation == "receive":
        entry(doc, "Stock", "Payables", total - vat)
        entry(doc, "Input VAT", "Payables", vat)
    elif operation == "payment":
        entry(doc, "Payables", data["account"], total)
    elif operation == "opening_ap":
        entry(doc, "Opening equity", "Payables", total)
    elif operation == "opening_ar":
        entry(doc, "Receivables", "Opening equity", total)
    elif operation == "reverse":
        for row in source.movements.order_by("variant_id"):
            if Movement.objects.filter(warehouse=warehouse, variant=row.variant, pk__gt=row.pk).exists():
                raise ValidationError("A later stock movement prevents this reversal.")
            move(doc, row.variant, -row.qty, -row.value, row.unit_cost, -row.freight)
        for pair in source.journal.all():
            entry(doc, pair.credit.name, pair.debit.name, pair.amount)
    AccessEvent.objects.create(business=ctx.business, actor=user, action="trading." + operation, target_id=doc.pk)
    PostingEvent.objects.create(business=ctx.business, document=doc)
    finish(doc)
    return doc
