from decimal import Decimal

from django.conf import settings
from django.core.validators import MinValueValidator, RegexValidator
from django.db import models
from django.utils import timezone

from apps.tenants.models import Business


class Feature(models.TextChoices):
    WORKFORCE = "workforce", "Staff, targets and attendance"
    PAYROLL = "payroll", "Monthly payroll"
    MANUFACTURING = "manufacturing", "Single warehouse production"
    TRACE = "trace_stock", "Batch and unit traceability"
    SERVICE = "service_desk", "Warranty and repair service"
    DINING = "restaurant", "Dining room and kitchen"
    INTEGRATIONS = "integrations", "External provider integrations"
    CRM = "crm", "Contacts and sales leads"
    REWARDS = "rewards", "Loyalty, promotions and gift cards"
    COMMISSIONS = "commissions", "Employee commissions"
    MESSAGING = "messaging", "Consented customer notifications"
    PUBLIC_CATALOGUE = "public_catalogue", "Public catalogue"
    CORRECTIONS = "corrections", "Returns and stock control"
    ACCOUNTING = "accounting", "Financial books and statements"
    POS = "pos", "Sales and point of sale"
    CATALOGUE = "catalogue", "Product catalogue"
    PURCHASING = "purchasing", "Stock and purchasing"
    BUSINESS = "business", "Business settings"
    BRANCH = "branch", "Branches"
    WAREHOUSE = "warehouse", "Warehouses"
    TEAM = "team", "Roles and members"


CYCLES = [(1, "Monthly"), (3, "Quarterly"), (12, "Yearly")]
RESOURCES = ("users", "branches", "warehouses", "storage_bytes", "usage_units")


class Package(models.Model):
    name = models.CharField(max_length=100, unique=True)

    def __str__(self):
        return self.name


class Edition(models.Model):
    package = models.ForeignKey(Package, on_delete=models.PROTECT)
    revision = models.PositiveIntegerField()
    published = models.DateTimeField(default=timezone.now)
    sellable = models.BooleanField(default=True)
    features = models.JSONField(default=list, blank=True)
    limits = models.JSONField(default=dict, blank=True)
    trial_days = models.PositiveSmallIntegerField(default=0)
    grace_days = models.PositiveSmallIntegerField(default=0)
    expired_read = models.BooleanField(default=True)
    expired_export = models.BooleanField(default=False)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["package", "revision"], name="unique_package_revision")]

    def __str__(self):
        return f"{self.package} · v{self.revision}"


class Price(models.Model):
    setup_fee = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"),
                                    validators=[MinValueValidator(0)])
    edition = models.ForeignKey(Edition, on_delete=models.PROTECT)
    months = models.PositiveSmallIntegerField(choices=CYCLES)
    currency = models.CharField(max_length=3, validators=[RegexValidator(r"^[A-Z]{3}$")])
    amount = models.DecimalField(max_digits=14, decimal_places=2, validators=[MinValueValidator(Decimal("0.01"))])

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["edition", "months", "currency"], name="edition_cycle_currency"),
            models.CheckConstraint(condition=models.Q(amount__gt=0, months__in=[1, 3, 12]), name="valid_cycle_price"),
        ]

    def __str__(self):
        fee = f" + first setup {self.setup_fee} {self.currency}" if self.setup_fee else ""
        return f"{self.edition} · {self.get_months_display()} · {self.amount} {self.currency}{fee}"


class PlatformSettings(models.Model):
    bank_instructions = models.TextField(blank=True, max_length=600)
    mobile_instructions = models.TextField(blank=True, max_length=600)
    name = models.CharField(max_length=100, default="SmartHisab ERP")
    color = models.CharField(max_length=7, default="#B51030", validators=[RegexValidator(r"^#[0-9a-fA-F]{6}$")])
    maintenance = models.BooleanField(default=False)
    trial = models.ForeignKey(Edition, null=True, blank=True, on_delete=models.PROTECT)


class Account(models.Model):
    business = models.OneToOneField(Business, primary_key=True, on_delete=models.PROTECT)
    cancelled = models.BooleanField(default=False)
    state = models.CharField(max_length=16, default="pending")
    next_check = models.DateTimeField(null=True, db_index=True)
    renewal_price = models.ForeignKey(Price, null=True, on_delete=models.PROTECT)
    renewal_lead_days = models.PositiveSmallIntegerField(default=0)
    invoice_due = models.DateTimeField(null=True, db_index=True)


class Coverage(models.Model):
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    edition = models.ForeignKey(Edition, on_delete=models.PROTECT)
    kind = models.CharField(max_length=8, choices=[("trial", "Trial"), ("paid", "Paid"), ("legacy", "Legacy")])
    starts = models.DateTimeField()
    ends = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=(models.Q(kind="legacy", ends__isnull=True) |
                models.Q(kind__in=["trial", "paid", "legacy"], ends__isnull=False, ends__gt=models.F("starts"))), name="valid_coverage_period"),
            models.UniqueConstraint(fields=["business"], condition=models.Q(kind="trial"), name="one_business_trial"),
            models.UniqueConstraint(fields=["business", "id"], name="coverage_business_id"),
        ]
        indexes = [models.Index(fields=["business", "starts"])]


class Coupon(models.Model):
    code = models.SlugField(unique=True)
    percent = models.PositiveSmallIntegerField(validators=[MinValueValidator(1)])
    ends = models.DateTimeField()

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(percent__gte=1, percent__lt=100), name="coupon_percent_range")]


class Invoice(models.Model):
    billing_address = models.CharField(max_length=300, blank=True)
    change_kind = models.CharField(max_length=24, blank=True)
    setup_fee = models.DecimalField(max_digits=14, decimal_places=2, default=Decimal("0.00"))
    billed_to = models.CharField(max_length=255, blank=True)
    plan_label = models.CharField(max_length=180, blank=True)
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    price = models.ForeignKey(Price, on_delete=models.PROTECT)
    key = models.UUIDField()
    coupon_code = models.CharField(max_length=50, blank=True)
    subtotal = models.DecimalField(max_digits=14, decimal_places=2)
    discount = models.DecimalField(max_digits=14, decimal_places=2)
    total = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3)
    status = models.CharField(max_length=10, default="open")
    created = models.DateTimeField(auto_now_add=True)
    coverage = models.OneToOneField(Coverage, null=True, on_delete=models.PROTECT)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["business", "key"], name="renewal_request_key"),
            models.UniqueConstraint(fields=["business"], condition=models.Q(status="open"), name="one_open_renewal"),
            models.CheckConstraint(condition=models.Q(total__gt=0, discount__gte=0, subtotal=models.F("discount")+models.F("total")), name="invoice_amounts"),
            models.CheckConstraint(condition=(models.Q(status="paid", coverage__isnull=False) |
                models.Q(status__in=["open", "void"], coverage__isnull=True)), name="invoice_settlement_state"),
        ]


class Payment(models.Model):
    method = models.CharField(max_length=12, default="manual", choices=[
        ("manual", "Manual"), ("bank", "Bank transfer"), ("mobile", "Mobile banking")])
    evidence = models.BinaryField(null=True)
    evidence_hash = models.CharField(max_length=64, blank=True)
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT)
    reference = models.CharField(max_length=100)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    currency = models.CharField(max_length=3)
    status = models.CharField(max_length=10, default="pending")
    submitted_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    reviewed_by = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT, related_name="+")
    reviewed_at = models.DateTimeField(null=True)
    reason = models.CharField(max_length=250, blank=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["reference"], condition=models.Q(status="verified"), name="verified_receipt_once"),
            models.UniqueConstraint(fields=["evidence_hash"], condition=~models.Q(evidence_hash="") &
                                    models.Q(status="verified"), name="verified_image_once"),
            models.UniqueConstraint(fields=["invoice"], condition=models.Q(status="verified"), name="verified_invoice_once"),
            models.UniqueConstraint(fields=["invoice","reference"], name="submitted_reference_once"),
            models.CheckConstraint(condition=models.Q(amount__gt=0), name="positive_proof_amount"),
            models.CheckConstraint(condition=(models.Q(status="pending", reviewed_at__isnull=True, reviewed_by__isnull=True) |
                models.Q(status__in=["verified", "rejected"], reviewed_at__isnull=False, reviewed_by__isnull=False)),
                name="payment_review_state"),
        ]


class MeterEvent(models.Model):
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    coverage = models.ForeignKey(Coverage, on_delete=models.PROTECT)
    resource = models.CharField(max_length=20)
    delta = models.BigIntegerField()
    key = models.UUIDField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["business", "key"], name="meter_event_once")]


class Event(models.Model):
    business = models.ForeignKey(Business, null=True, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, null=True, on_delete=models.PROTECT)
    action = models.CharField(max_length=60)
    detail = models.CharField(max_length=250)
    at = models.DateTimeField(default=timezone.now)


class BillingProfile(models.Model):
    business = models.OneToOneField(Business, primary_key=True, on_delete=models.PROTECT)
    name = models.CharField(max_length=120, blank=True)
    address = models.CharField(max_length=300, blank=True)
    email_reminders = models.BooleanField(default=False)
    reminder_days = models.JSONField(default=list)


class ExpiryNotice(models.Model):
    coverage = models.ForeignKey(Coverage, on_delete=models.PROTECT)
    days = models.PositiveSmallIntegerField()
    created = models.DateTimeField(default=timezone.now)
    delivery = models.CharField(max_length=12, default="portal", db_index=True)
    claimed = models.DateTimeField(null=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["coverage", "days"], name="subscription_notice_once"),
        ]


class SandboxAttempt(models.Model):
    invoice = models.ForeignKey(Invoice, on_delete=models.PROTECT, related_name="sandbox_attempts")
    provider = models.CharField(max_length=16)
    merchant = models.CharField(max_length=64)
    reference = models.CharField(max_length=30, unique=True)
    state = models.CharField(max_length=16, default="waiting")
    reason = models.CharField(max_length=60, blank=True)
    transaction_hash = models.CharField(max_length=64, blank=True)
    tries = models.PositiveSmallIntegerField(default=0)
    due = models.DateTimeField(null=True, db_index=True)
    updated = models.DateTimeField(auto_now=True)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["invoice", "provider"], name="sandbox_checkout_once"),
            models.UniqueConstraint(fields=["provider", "transaction_hash"],
                                    condition=~models.Q(transaction_hash=""), name="sandbox_transaction_once"),
        ]


class SandboxEvent(models.Model):
    attempt = models.ForeignKey(SandboxAttempt, on_delete=models.PROTECT)
    identity = models.CharField(max_length=64, unique=True)
    digest = models.CharField(max_length=64)
    received = models.DateTimeField(auto_now_add=True)


class Announcement(models.Model):
    title = models.CharField(max_length=120)
    body = models.TextField(max_length=4000)
    created = models.DateTimeField(auto_now_add=True)


class ConfirmedRefund(models.Model):
    payment = models.ForeignKey(Payment, on_delete=models.PROTECT)
    reference = models.SlugField(max_length=100, unique=True)
    amount = models.DecimalField(max_digits=14, decimal_places=2)
    recorded_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    recorded = models.DateTimeField(auto_now_add=True)

    class Meta:
        constraints = [models.CheckConstraint(condition=models.Q(amount__gt=0), name="subscription_refund_positive")]


class Ticket(models.Model):
    CATEGORIES = (("billing", "Billing"), ("technical", "Technical"), ("account", "Account"), ("general", "General"))
    PRIORITIES = (("normal", "Normal"), ("high", "High"), ("urgent", "Urgent"))
    category = models.CharField(max_length=12, choices=CATEGORIES, default="general")
    priority = models.CharField(max_length=8, choices=PRIORITIES, default="normal")
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    subject = models.CharField(max_length=120)
    closed = models.BooleanField(default=False)


class Reply(models.Model):
    attachment = models.BinaryField(null=True)
    from_platform = models.BooleanField(null=True)
    ticket = models.ForeignKey(Ticket, on_delete=models.PROTECT)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    body = models.TextField(max_length=4000)
    created = models.DateTimeField(auto_now_add=True)


class SupportGrant(models.Model):
    business = models.ForeignKey(Business, on_delete=models.PROTECT)
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    approved_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT, related_name="+")
    purpose = models.CharField(max_length=200)
    ends = models.DateTimeField()
    revoked = models.BooleanField(default=False)


class HealthSample(models.Model):
    """Platform telemetry only. No tenant, request or exception payloads."""
    kind = models.CharField(max_length=32)
    slot = models.PositiveSmallIntegerField()
    started = models.DateTimeField()
    seen = models.DateTimeField(db_index=True)
    count = models.PositiveBigIntegerField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["kind", "slot"], name="health_sample_slot")]


class BkashCheckout(models.Model):
    attempt = models.OneToOneField(SandboxAttempt, on_delete=models.PROTECT)
    payment_id = models.CharField(max_length=100, unique=True)
    signature_hash = models.CharField(max_length=64)
    outcome = models.CharField(max_length=8, blank=True)
    execute_claimed = models.BooleanField(default=False)
    execute_hash = models.CharField(max_length=64, blank=True)
    created = models.DateTimeField(auto_now_add=True)
