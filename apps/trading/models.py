from decimal import Decimal, ROUND_HALF_UP, localcontext

from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import models
from django.db.models import F, Q

from apps.catalogue.models import Variant
from apps.tenants.models import Branch, NamedRecord, Owned, Warehouse


def amount():
    return models.DecimalField(max_digits=20, decimal_places=2, default=0)


def quantity():
    return models.DecimalField(max_digits=18, decimal_places=6, default=0)


def link(model, **kwargs):
    return models.ForeignKey(model, on_delete=models.PROTECT, **kwargs)


class Contact(NamedRecord):
    customer = models.BooleanField(default=False)
    supplier = models.BooleanField(default=False)
    supplier_group = models.CharField(max_length=80, blank=True, default="", db_default="")
    credit_limit = amount()
    price_group = link("catalogue.PriceGroup", null=True, blank=True)

    class Meta(NamedRecord.Meta):
        constraints = [*NamedRecord.Meta.constraints,
                       models.CheckConstraint(condition=Q(supplier=True) | Q(supplier_group=""),
                                              name="supplier_group_requires_supplier"),
                       models.CheckConstraint(condition=Q(customer=True) | Q(price_group__isnull=True),
                                              name="customer_pricing_only"),
                       models.CheckConstraint(condition=Q(customer=True) | Q(supplier=True), name="contact_has_role"),
                       models.CheckConstraint(condition=Q(credit_limit__gte=0), name="credit_limit_positive")]


class ControlAccount(NamedRecord):
    """Tenant control accounts provisioned on first posting."""
    kind = models.CharField(max_length=12)


class Document(Owned):
    branch = link(Branch)
    warehouse = link(Warehouse, null=True)
    contact = link(Contact, null=True)
    source = link("self", null=True, related_name="followups")
    actor = link(settings.AUTH_USER_MODEL)
    operation = models.CharField(max_length=20)
    key = models.UUIDField()
    digest = models.CharField(max_length=64)
    date = models.DateField()
    created = models.DateTimeField(auto_now_add=True)
    currency = models.CharField(max_length=3, default="BDT")
    total = amount()
    landed = amount()

    class Meta(Owned.Meta):
        indexes = [models.Index(fields=["business","branch","date","id"], name="trade_branch_date_idx")]
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["business","key"], name="trading_key_once")]

    def __str__(self):
        return f"{self.operation} #{self.pk}"


class OrderLine(Owned):
    document = link(Document, related_name="order_lines")
    variant = link(Variant)
    qty = quantity()
    unit_cost = quantity()

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["document","variant"], name="po_variant_once"),
                       models.CheckConstraint(condition=Q(qty__gt=0, unit_cost__gte=0), name="valid_order_line")]


class Balance(Owned):
    warehouse = link(Warehouse)
    variant = link(Variant)
    qty = quantity()
    value = amount()

    @property
    def average(self):
        return self.value / self.qty if self.qty else Decimal(0)

    def issue_cost(self, qty):
        """Value released at the current average; caller holds the posting lock."""
        if not Decimal(0) < qty <= self.qty:
            raise ValidationError("Issue quantity exceeds available stock.")
        if qty == self.qty:
            return self.value
        with localcontext() as ctx:
            ctx.prec = 50
            return (self.value * qty / self.qty).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["warehouse","variant"], name="warehouse_variant_once"),
                       models.CheckConstraint(condition=Q(qty__gte=0, value__gte=0), name="nonnegative_stock")]


class Movement(Owned):
    document = link(Document, related_name="movements")
    warehouse = link(Warehouse)
    variant = link(Variant)
    qty = quantity()
    value = amount()
    # A capitalized receipt can carry up to 18 integer digits of value on one millionth of a unit.
    unit_cost = models.DecimalField(max_digits=31, decimal_places=6, default=0)
    freight = amount()
    purchase_terms = models.JSONField(null=True, editable=False)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["document","variant"], name="movement_variant_once")]


class JournalTransfer(Owned):
    """A balanced journal pair. Both accounts share the same positive amount."""
    document = link(Document, related_name="journal")
    debit = link(ControlAccount, related_name="debits")
    credit = link(ControlAccount, related_name="credits")
    amount = amount()

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.CheckConstraint(
            condition=Q(amount__gt=0) & ~Q(debit=F("credit")), name="balanced_distinct_accounts")]


class PostingEvent(Owned):
    document = models.OneToOneField(Document, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)



class StockThreshold(Owned):
    """An optional owner-set limit in the product's stock unit."""
    product = link("catalogue.Product")
    warehouse = link(Warehouse)
    minimum = quantity()

    class Meta(Owned.Meta):
        constraints = [
            *Owned.Meta.constraints,
            models.UniqueConstraint(fields=["warehouse", "product"], name="stock_threshold_once"),
            models.CheckConstraint(condition=Q(minimum__gte=0), name="stock_threshold_nonnegative"),
        ]
