import uuid

from django.db import models
from django.db.models import Q

from apps.subscriptions.models import Edition
from apps.tenants.models import Business
from apps.website.models import Revision


class Offer(models.Model):
    """Public visibility is separate from internal renewal availability."""
    edition = models.OneToOneField(Edition, on_delete=models.PROTECT)
    visible = models.BooleanField(default=False)
    branch = models.CharField(max_length=120, default="Main outlet")
    warehouse = models.CharField(max_length=120, default="Main warehouse")
    prefix = models.SlugField(max_length=16, default="INV")


class DemoBusiness(models.Model):
    """Synthetic store only. Never allocate a tenant identity or real business grants."""
    token_hash = models.CharField(max_length=64, unique=True)
    sector = models.SlugField()
    expires = models.DateTimeField(db_index=True)
    version = models.PositiveIntegerField(default=0)


class DemoSale(models.Model):
    store = models.ForeignKey(DemoBusiness, on_delete=models.CASCADE)
    item = models.PositiveSmallIntegerField()
    quantity = models.PositiveSmallIntegerField()
    amount = models.DecimalField(max_digits=12, decimal_places=2)


class Referral(models.Model):
    code = models.SlugField(max_length=32, unique=True)
    label = models.CharField(max_length=100)
    active = models.BooleanField(default=True)


class Attribution(models.Model):
    referral = models.ForeignKey(Referral, null=True, on_delete=models.PROTECT)
    campaign = models.SlugField(max_length=50, blank=True)
    tracking_consent = models.BooleanField(default=False)

    class Meta:
        abstract = True
        constraints = [models.CheckConstraint(
            condition=Q(tracking_consent=True) | Q(referral__isnull=True, campaign=""),
            name="%(class)s_consent_required")]


class SalesLead(Attribution):
    TYPES = [("contact", "Contact sales"), ("demo", "Request a demo"), ("quote", "Enterprise quote")]
    STATES = [("new", "New"), ("contacted", "Contacted"), ("qualified", "Qualified"), ("closed", "Closed")]
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    name = models.CharField(max_length=100)
    email = models.EmailField()
    business_name = models.CharField(max_length=120)
    message = models.CharField(max_length=1000)
    kind = models.CharField(max_length=10, choices=TYPES)
    source = models.CharField(max_length=16)
    consent_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=12, choices=STATES, default="new", db_index=True)
    version = models.PositiveIntegerField(default=0)


class SalesNote(models.Model):
    lead = models.ForeignKey(SalesLead, on_delete=models.PROTECT)
    author = models.ForeignKey("authentication.User", on_delete=models.PROTECT)
    note = models.CharField(max_length=1000)
    created = models.DateTimeField(auto_now_add=True)


class Application(Attribution):
    lead = models.ForeignKey(SalesLead, null=True, on_delete=models.PROTECT)
    id = models.UUIDField(primary_key=True, default=uuid.uuid4, editable=False)
    offer = models.ForeignKey(Offer, on_delete=models.PROTECT)
    terms = models.ForeignKey(Revision, on_delete=models.PROTECT)
    accepted = models.DateTimeField(auto_now_add=True)
    owner = models.CharField(max_length=150)
    shop = models.CharField(max_length=120)
    sector = models.CharField(max_length=20)
    email = models.EmailField()
    phone = models.CharField(max_length=16)
    email_digest = models.CharField(max_length=64)
    phone_digest = models.CharField(max_length=64, blank=True)
    expires = models.DateTimeField(db_index=True)
    attempts = models.PositiveSmallIntegerField(default=0)
    verified = models.DateTimeField(null=True)
    phone_verified = models.BooleanField(default=False)
    business = models.OneToOneField(Business, on_delete=models.PROTECT, null=True)

    class Meta(Attribution.Meta):
        constraints = [
            *Attribution.Meta.constraints,
            models.CheckConstraint(condition=Q(lead__isnull=True) | Q(tracking_consent=True),
                                   name="signup_lead_requires_consent"),
            models.UniqueConstraint(fields=["email"], condition=Q(verified__isnull=False),
                                    name="one_signup_per_verified_email"),
            models.UniqueConstraint(fields=["phone"], condition=Q(phone_verified=True),
                                    name="one_signup_per_verified_phone"),
            models.CheckConstraint(condition=(Q(verified__isnull=True, business__isnull=True)
                                              | Q(verified__isnull=False, business__isnull=False)),
                                   name="verified_signup_has_business"),
        ]
