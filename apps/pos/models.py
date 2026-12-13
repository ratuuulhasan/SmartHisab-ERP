from django.conf import settings
from django.db import models
from django.db.models import Q

from apps.catalogue.models import Product
from apps.tenants.models import Branch, Owned, Warehouse
from apps.trading.models import Document, amount, link


class Register(Owned):
    warehouse = link(Warehouse)
    name = models.CharField(max_length=80)
    prefix = models.SlugField(max_length=16, default="INV")

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["warehouse","name"], name="register_at_location")]

    def __str__(self):
        return self.name


class Shift(Owned):
    register = link(Register)
    cashier = link(settings.AUTH_USER_MODEL)
    opened = models.DateTimeField(auto_now_add=True)
    closed = models.DateTimeField(null=True)
    opening = amount()
    counted = models.DecimalField(max_digits=20, decimal_places=2, null=True)
    expected = models.DecimalField(max_digits=20, decimal_places=2, null=True)

    @property
    def variance(self):
        if self.closed is not None:
            return self.counted - self.expected
        return None

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["register"], condition=Q(closed=None), name="open_register_once"),
                       models.UniqueConstraint(fields=["business","cashier"], condition=Q(closed=None), name="one_cashier_shift")]


class VarianceApproval(Owned):
    shift = models.OneToOneField(Shift, on_delete=models.PROTECT, related_name="approval")
    reviewer = link(settings.AUTH_USER_MODEL)
    reason = models.CharField(max_length=500)
    reviewed = models.DateTimeField(auto_now_add=True)


class ProductTax(Owned):
    product = models.OneToOneField(Product, on_delete=models.PROTECT)
    rate = models.DecimalField(max_digits=6, decimal_places=3)
    inclusive = models.BooleanField(default=False)


class SavedCart(Owned):
    branch = link(Branch)
    cashier = link(settings.AUTH_USER_MODEL)
    kind = models.CharField(max_length=8)
    label = models.CharField(max_length=100)
    payload = models.JSONField()
    revision = models.PositiveIntegerField(default=1)
    invoice = models.OneToOneField(Document, null=True, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)


class Receipt(Owned):
    document = models.OneToOneField(Document, on_delete=models.PROTECT)
    shift = link(Shift)
    number = models.CharField(max_length=48)
    snapshot = models.JSONField()
    cash = amount()
    bank = amount()
    credit = amount()
    due = amount()
    change = amount()

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["business","number"], name="pos_invoice_number")]
