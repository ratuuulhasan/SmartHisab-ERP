from django.conf import settings
from django.db import models
from apps.catalogue.models import Variant
from apps.tenants.models import Branch, Business
from apps.trading.models import Document, Movement, link, quantity


class Settings(models.Model):
    business = models.OneToOneField(Business, on_delete=models.PROTECT)
    sector = models.CharField(max_length=20)
    modules = models.JSONField(default=list)


class Tracking(models.Model):
    variant = models.OneToOneField(Variant, on_delete=models.PROTECT)
    mode = models.CharField(max_length=8)
    warranty_days = models.PositiveIntegerField(default=0)


class Identity(models.Model):
    business = link(Business)
    variant = link(Variant)
    code = models.CharField(max_length=80)
    unique_unit = models.BooleanField()
    expiry = models.DateField(null=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["variant","code"], name="industry_variant_identity"),
                       models.UniqueConstraint(fields=["business","code"], condition=models.Q(unique_unit=True),
                                               name="industry_unique_unit")]


class Trace(models.Model):
    identity = link(Identity)
    document = link(Document)
    movement = link(Movement, null=True)
    delta = quantity()
    returned = quantity()
    warranty_until = models.DateField(null=True)


class ServiceCase(models.Model):
    branch = link(Branch)
    identity = link(Identity)
    sale = link(Document)
    kind = models.CharField(max_length=12)
    state = models.CharField(max_length=12, default="open")
    problem = models.CharField(max_length=300)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["identity"], condition=~models.Q(state="closed"),
                                               name="industry_one_active_case")]


class CaseEvent(models.Model):
    case = link(ServiceCase)
    actor = link(settings.AUTH_USER_MODEL)
    state = models.CharField(max_length=12)
    note = models.CharField(max_length=300)
    created = models.DateTimeField(auto_now_add=True)


class DiningTable(models.Model):
    branch = link(Branch)
    name = models.CharField(max_length=60)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch","name"], name="industry_table_name")]


class Ticket(models.Model):
    table = link(DiningTable)
    state = models.CharField(max_length=12, default="open")
    invoice = models.OneToOneField(Document, null=True, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["table"], condition=models.Q(state__in=["open","sent","served"]),
                                               name="industry_active_table")]


class TicketLine(models.Model):
    ticket = link(Ticket)
    variant = link(Variant)
    qty = models.PositiveIntegerField()
    modifier = models.CharField(max_length=160, blank=True)


class CommandLog(models.Model):
    branch = link(Branch)
    actor = link(settings.AUTH_USER_MODEL)
    key = models.UUIDField()
    digest = models.CharField(max_length=64)
    operation = models.CharField(max_length=16)
    target = models.PositiveBigIntegerField()
    created = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch","key"], name="industry_action_once")]
