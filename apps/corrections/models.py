from django.conf import settings
from django.db import models
from apps.catalogue.models import Variant
from apps.tenants.models import Owned, Warehouse
from apps.trading.models import Document, amount, link, quantity
from apps.pos.models import Shift


class Request(Owned):
    kind = models.CharField(max_length=20)
    state = models.CharField(max_length=12, default="draft")
    warehouse = link(Warehouse, related_name="+")
    destination = link(Warehouse, null=True, related_name="+")
    source = link(Document, null=True)
    creator = link(settings.AUTH_USER_MODEL)
    reason = models.CharField(max_length=300)
    payload = models.JSONField()
    created = models.DateTimeField(auto_now_add=True)


class Action(Owned):
    request = link(Request, related_name="actions")
    actor = link(settings.AUTH_USER_MODEL)
    name = models.CharField(max_length=16)
    key = models.UUIDField()
    digest = models.CharField(max_length=64)
    state = models.CharField(max_length=12)
    document = models.OneToOneField(Document, null=True, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["business","key"],name="correction_command_once")]


class ReturnLine(Owned):
    document = link(Document, related_name="returned_lines")
    source = link(Document, related_name="return_allocations")
    variant = link(Variant)
    qty = quantity()
    net = amount()
    tax = amount()
    disposition = models.CharField(max_length=12)
    snapshot = models.JSONField()

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["document","variant"], name="one_return_variant"),
                       models.CheckConstraint(condition=models.Q(qty__gt=0,net__gte=0,tax__gte=0), name="valid_return_line")]


class Settlement(Owned):
    document = models.OneToOneField(Document, on_delete=models.PROTECT)
    replacement = models.OneToOneField(Document, null=True, related_name="exchange_return",on_delete=models.PROTECT)
    shift = link(Shift,null=True)
    applied_due = amount()
    cash = amount()
    bank = amount()
    card = amount()
    credit = amount()
    exchanged = amount()
