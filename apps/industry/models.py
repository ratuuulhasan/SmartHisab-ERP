from django.conf import settings
from django.db import models
from apps.catalogue.models import Variant
from apps.tenants.models import Branch, Business
from apps.trading.models import Document, Movement, amount, link, quantity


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


class Employee(models.Model):
    branch = link(Branch)
    member = link("tenants.Membership")
    title = models.CharField(max_length=100)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch", "member"], name="staff_in_branch")]

    def __str__(self):
        return f"{self.member.user} · {self.title}"


class Workday(models.Model):
    employee = link(Employee)
    day = models.DateField()
    status = models.CharField(max_length=12, choices=[(x,x.title()) for x in ("present","absent","leave")])

    class Meta:
        constraints = [models.UniqueConstraint(fields=["employee","day"], name="one_attendance_day")]


class SalesTarget(models.Model):
    employee = link(Employee)
    month = models.DateField()
    target = amount()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["employee","month"], name="one_monthly_target"),
                       models.CheckConstraint(condition=models.Q(target__gt=0), name="positive_sales_target")]


class Payroll(models.Model):
    employee = link(Employee)
    month = models.DateField()
    salary = amount()
    allowance = amount()
    withheld = amount()
    tender = models.CharField(max_length=4, choices=[("Bank","Bank"),("Cash","Cash")])
    maker = link(settings.AUTH_USER_MODEL, related_name="+")
    first = link(settings.AUTH_USER_MODEL, related_name="+", null=True)
    second = link(settings.AUTH_USER_MODEL, related_name="+", null=True)
    rejected_by = link(settings.AUTH_USER_MODEL, related_name="+", null=True)
    payment = models.OneToOneField(Document, null=True, on_delete=models.PROTECT)

    @property
    def net(self):
        return self.salary + self.allowance - self.withheld

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["employee", "month"], condition=models.Q(rejected_by=None),
                                    name="payroll_month_once"),
            models.CheckConstraint(condition=models.Q(salary__gt=0, allowance__gte=0, withheld__gte=0,
                                   withheld__lt=models.F("salary")+models.F("allowance")), name="positive_net_pay"),
            models.CheckConstraint(condition=~models.Q(first=models.F("maker")) &
                                   ~models.Q(second=models.F("maker")) & ~models.Q(second=models.F("first")) &
                                   (models.Q(payment=None, second=None) |
                                    models.Q(payment__isnull=False, first__isnull=False, second__isnull=False,
                                             rejected_by=None)), name="payroll_separation"),
        ]


class Recipe(models.Model):
    branch = link(Branch)
    output = link(Variant)
    name = models.CharField(max_length=100)
    materials = models.JSONField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch","name"], name="branch_recipe_version")]

    def __str__(self):
        return f"{self.name} · {self.output.sku}"


class ProductionRun(models.Model):
    recipe = link(Recipe)
    document = models.OneToOneField(Document, on_delete=models.PROTECT)
    units = quantity()
