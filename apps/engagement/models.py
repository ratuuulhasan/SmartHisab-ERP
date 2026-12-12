from uuid import uuid4
from django.conf import settings
from django.db import models
from apps.tenants.models import Owned, Branch, Membership
from apps.trading.models import Contact, Document, amount, link
from apps.catalogue.models import Variant


class BranchRecord(Owned):
    branch = link(Branch)

    class Meta(Owned.Meta):
        abstract = True


class CustomerGroup(BranchRecord):
    name = models.CharField(max_length=100)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints, models.UniqueConstraint(fields=["branch","name"],name="crm_group_name")]

    def __str__(self):
        return self.name


class Profile(BranchRecord):
    contact = link(Contact)
    group = link(CustomerGroup,null=True)
    enrolled = models.BooleanField(default=False)
    email = models.EmailField(blank=True)
    phone = models.CharField(max_length=18,blank=True)
    email_consent = models.BooleanField(default=False)
    sms_consent = models.BooleanField(default=False)
    revision = models.PositiveIntegerField(default=1)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints, models.UniqueConstraint(fields=["branch","contact"],name="crm_branch_contact")]

    def __str__(self):
        return str(self.contact)


class ConsentEvent(BranchRecord):
    profile = link(Profile)
    actor = link(settings.AUTH_USER_MODEL,null=True)
    evidence = models.CharField(max_length=200)
    email_consent = models.BooleanField()
    sms_consent = models.BooleanField()
    revision = models.PositiveIntegerField()
    created = models.DateTimeField(auto_now_add=True)


class Lead(BranchRecord):
    name = models.CharField(max_length=120)
    stage = models.CharField(max_length=12)
    contact = link(Contact,null=True)

    def __str__(self):
        return self.name


class FollowUp(BranchRecord):
    lead = link(Lead)
    due = models.DateField()
    note = models.CharField(max_length=500)
    actor = link(settings.AUTH_USER_MODEL)
    done = models.BooleanField(default=False)

    def __str__(self):
        return f"{self.lead} · {self.due}"


class Promotion(BranchRecord):
    code = models.CharField(max_length=40)
    group = link(CustomerGroup,null=True)
    starts = models.DateField()
    ends = models.DateField()
    percent = models.DecimalField(max_digits=5,decimal_places=2)
    active = models.BooleanField(default=True)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["branch","code"],name="crm_promo_code")]


class RewardRule(BranchRecord):
    points_per_hundred = models.DecimalField(max_digits=7,decimal_places=2)
    point_value = amount()

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["branch"],name="crm_branch_reward")]


class CommissionRule(BranchRecord):
    member = link(Membership)
    percent = models.DecimalField(max_digits=5,decimal_places=2)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["branch","member"],name="crm_branch_employee")]


class GiftCard(BranchRecord):
    digest = models.CharField(max_length=64,unique=True)


class Benefit(BranchRecord):
    document = link(Document,related_name="benefits")
    source = link("self",null=True,related_name="offsets")
    kind = models.CharField(max_length=16)
    profile = link(Profile,null=True)
    member = link(Membership,null=True)
    card = link(GiftCard,null=True)
    basis = amount()
    points = models.BigIntegerField(default=0)
    value = amount()

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["document","kind"],name="crm_document_benefit")]


class MessageTemplate(BranchRecord):
    name = models.CharField(max_length=100)
    channel = models.CharField(max_length=5)
    body = models.CharField(max_length=600)

    def __str__(self):
        return f"{self.name} ({self.channel})"


class Delivery(BranchRecord):
    key = models.UUIDField()
    actor = link(settings.AUTH_USER_MODEL)
    profile = link(Profile)
    template = link(MessageTemplate)
    revision = models.PositiveIntegerField()
    due = models.DateTimeField()
    next_attempt = models.DateTimeField(null=True)
    state = models.CharField(max_length=12,default="pending")
    claimed = models.DateTimeField(null=True)
    attempts = models.PositiveSmallIntegerField(default=0)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["business","key"],name="crm_delivery_once")]


class Publication(BranchRecord):
    token = models.UUIDField(default=uuid4,unique=True)
    title = models.CharField(max_length=120)
    active = models.BooleanField(default=False)
    prices = models.BooleanField(default=False)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["branch"],name="crm_one_catalogue")]


class Listing(BranchRecord):
    variant = link(Variant)
    title = models.CharField(max_length=120)
    category = models.CharField(max_length=80,blank=True)
    visible = models.BooleanField(default=False)

    class Meta(BranchRecord.Meta):
        constraints = [*BranchRecord.Meta.constraints,models.UniqueConstraint(fields=["branch","variant"],name="crm_public_variant")]
