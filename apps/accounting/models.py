import uuid

from django.db import models
from django.db.models.functions import Lower
from django.db.models import F, Q

from apps.tenants.models import Owned, Branch
from apps.trading.models import ControlAccount, Document, JournalTransfer, amount, link


class AccountDetail(Owned):
    account = models.OneToOneField(ControlAccount, on_delete=models.PROTECT)
    code = models.CharField(max_length=16)
    flow = models.CharField(max_length=12)
    active = models.BooleanField(default=True)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["business", "code"], name="book_account_code")]


class FiscalYear(Owned):
    start = models.DateField()
    end = models.DateField()
    closed = models.BooleanField(default=False)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.CheckConstraint(condition=Q(end__gte=F("start")), name="book_year_range")]


class Period(Owned):
    year = link(FiscalYear, related_name="periods")
    start = models.DateField()
    end = models.DateField()
    locked = models.BooleanField(default=False)


class Memo(Owned):
    document = models.OneToOneField(Document, on_delete=models.PROTECT)
    reason = models.CharField(max_length=200)


class Statement(Owned):
    branch = link(Branch)
    start = models.DateField()
    end = models.DateField()
    opening = amount()
    closing = amount()
    key = models.UUIDField()
    digest = models.CharField(max_length=64)
    actor = link("authentication.User")

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints, models.UniqueConstraint(fields=["business","key"], name="book_statement_key")]


class BankMatch(Owned):
    statement = link(Statement, related_name="matches")
    pair = models.OneToOneField(JournalTransfer, on_delete=models.PROTECT)
    reference = models.CharField(max_length=120)
    date = models.DateField()
    value = amount()


class ExpenseSchedule(Owned):
    branch = link(Branch)
    category = link(ControlAccount)
    label = models.CharField(max_length=120)
    estimate = amount()
    first_due = models.DateField()
    next_due = models.DateField()
    active = models.BooleanField(default=True)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
            models.UniqueConstraint(Lower("label"), "business", "branch", name="monthly_expense_label"),
            models.CheckConstraint(condition=Q(estimate__gt=0, next_due__gte=F("first_due")),
                                   name="monthly_expense_valid")]
        indexes = [models.Index(fields=["next_due", "id"], condition=Q(active=True), name="expense_due_index")]


class ExpenseDraft(Owned):
    schedule = link(ExpenseSchedule)
    due = models.DateField()
    key = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    document = models.OneToOneField(Document, null=True, on_delete=models.PROTECT)
    rejected = models.BooleanField(default=False)
    decided_at = models.DateTimeField(null=True)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
            models.UniqueConstraint(fields=["schedule", "due"], name="expense_due_once"),
            models.CheckConstraint(condition=(
                Q(rejected=False, document__isnull=True, decided_at__isnull=True) |
                Q(rejected=True, document__isnull=True, decided_at__isnull=False) |
                Q(rejected=False, document__isnull=False, decided_at__isnull=False)),
                name="expense_decision_valid")]


class WalletEntry(Owned):
    """Immutable shop-side payment evidence. Branch and date come from the document."""
    document = models.OneToOneField(Document, on_delete=models.PROTECT, related_name="wallet_entry")
    provider = models.CharField(max_length=8, choices=[("bkash", "bKash"), ("nagad", "Nagad")])
    reference = models.CharField(max_length=64)
    amount = amount()
    fee = models.DecimalField(max_digits=20, decimal_places=2, default=0)

    class Meta(Owned.Meta):
        constraints = [*Owned.Meta.constraints,
                       models.UniqueConstraint(fields=["business", "provider", "reference"], name="wallet_reference_once"),
                       models.CheckConstraint(condition=Q(amount__gt=0, fee__gte=0, fee__lt=F("amount"),
                                                          provider__in=["bkash", "nagad"],
                                                          reference__regex=r"^[A-Z0-9_-]{4,64}$"),
                                              name="wallet_valid_entry")]
