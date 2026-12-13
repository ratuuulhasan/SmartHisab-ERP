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


class Application(models.Model):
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

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["email"], condition=Q(verified__isnull=False),
                                    name="one_signup_per_verified_email"),
            models.UniqueConstraint(fields=["phone"], condition=Q(phone_verified=True),
                                    name="one_signup_per_verified_phone"),
            models.CheckConstraint(condition=(Q(verified__isnull=True, business__isnull=True)
                                              | Q(verified__isnull=False, business__isnull=False)),
                                   name="verified_signup_has_business"),
        ]
