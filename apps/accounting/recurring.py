"""Owner-managed monthly bills. Only explicit approval posts a paid expense."""
import calendar
from datetime import date

from django import forms
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import F
from django.shortcuts import get_object_or_404
from django.utils import timezone
from django.utils.translation import get_language

from apps.subscriptions.policy import require_access
from apps.tenants.models import AccessEvent, Business
from apps.tenants.context import memberships
from apps.trading.models import ControlAccount
from . import services
from .chart import TENDER
from .forms import money_field, date_field
from .models import ExpenseDraft, ExpenseSchedule


def label(en, bn):
    return bn if get_language() == "bn" else en


def owner(user, session, business, branch, *, write=False):
    ctx = services.scope(user, session, business, branch, "expense" if write else None, lock=write)
    if not ctx.owner:
        raise PermissionDenied
    return ctx


def categories(business):
    return ControlAccount.objects.filter(business=business, kind="expense",
        accountdetail__business=business, accountdetail__active=True).order_by("name")


class ScheduleForm(forms.Form):
    label = forms.CharField(max_length=120)
    category = forms.ModelChoiceField(queryset=ControlAccount.objects.none())
    estimate = money_field()
    first_due = date_field()

    def __init__(self, ctx, data=None):
        super().__init__(data)
        self.fields["category"].queryset = categories(ctx.business)
        self.fields["first_due"].initial = timezone.localdate
        self.fields["label"].widget.attrs["placeholder"] = label("Shop rent", "দোকান ভাড়া")
        self.fields["estimate"].widget.attrs["placeholder"] = "5000.00"

    def clean_first_due(self):
        day = self.cleaned_data["first_due"]
        if day < timezone.localdate() or day.year >= 9999:
            raise ValidationError(label("Choose today or a future date.", "আজ বা পরের কোনো তারিখ দিন।"))
        return day


class PaymentForm(forms.Form):
    amount = money_field()
    credit = forms.ChoiceField(choices=[(name, name) for name in TENDER])
    date = date_field()
    paid = forms.ChoiceField(choices=[("on", "Confirmed")])


def schedules(ctx):
    return ExpenseSchedule.objects.filter(business=ctx.business, branch=ctx.branch,
                                           category__business=ctx.business)


def drafts(ctx):
    return ExpenseDraft.objects.filter(business=ctx.business, schedule__in=schedules(ctx))


def following(day, anchor):
    year = day.year + (day.month == 12)
    month = day.month % 12 + 1
    return date(year, month, min(anchor, calendar.monthrange(year, month)[1]))


def _generate(schedule, today):
    # Always called under the business and schedule locks or for a new row.
    count = 0
    while schedule.active and schedule.next_due <= today and count < 12:
        ExpenseDraft.objects.create(business_id=schedule.business_id, schedule=schedule, due=schedule.next_due)
        schedule.next_due = following(schedule.next_due, schedule.first_due.day)
        count += 1
    if count:
        schedule.save(update_fields=["next_due"])
    return count


@transaction.atomic
def generate_due(business_id, schedule_id):
    business = Business.objects.select_for_update().get(pk=business_id)
    require_access(business, "accounting", "write")
    if not memberships(business.owner).filter(business=business).exists():
        raise PermissionDenied
    schedule = ExpenseSchedule.objects.select_for_update(of=("self",)).filter(
        pk=schedule_id, business=business, branch__business=business,
        category__business=business, active=True).first()
    return _generate(schedule, timezone.localdate()) if schedule else 0


def due_candidates():
    return ExpenseSchedule.objects.filter(active=True, business__active=True, next_due__lte=timezone.localdate(),
        business_id=F("branch__business_id")).order_by("business_id", "pk").values_list("business_id", "pk")


@transaction.atomic
def change(user, session, business, branch, action, data):
    ctx = owner(user, session, business, branch, write=True)
    if action == "create":
        form = ScheduleForm(ctx, data)
        if not form.is_valid():
            raise ValidationError(label("Check the bill details and first date.", "বিলের তথ্য ও শুরুর তারিখ দেখুন।"))
        fields = form.cleaned_data
        if schedules(ctx).filter(label__iexact=fields["label"]).exists():
            raise ValidationError(label("Use a different bill name.", "এই নামে বিল আছে। অন্য নাম দিন।"))
        result = ExpenseSchedule.objects.create(business=ctx.business, branch=ctx.branch,
                                                 next_due=fields["first_due"], **fields)
        _generate(result, timezone.localdate())
    elif action in {"stop", "approve", "reject"}:
        key = forms.IntegerField(min_value=1, max_value=2**63 - 1).clean(data.get("target"))
        if action == "stop":
            result = get_object_or_404(schedules(ctx).select_for_update(of=("self",)), pk=key)
            if not result.active:
                return result
            result.active = False
            result.save(update_fields=["active"])
        else:
            result = get_object_or_404(drafts(ctx).select_for_update(), pk=key)
            if result.decided_at:
                raise ValidationError(label("Already reviewed. Check the history.", "সিদ্ধান্ত নেওয়া হয়েছে। আগের বিল দেখুন।"))
            if action == "approve":
                form = PaymentForm(data)
                if not form.is_valid() or not result.due <= form.cleaned_data["date"] <= timezone.localdate():
                    raise ValidationError(label("Confirm payment, amount and date.", "টাকা দেওয়া হয়েছে কি না, অঙ্ক ও তারিখ দেখুন।"))
                schedule = result.schedule
                if not categories(ctx.business).filter(pk=schedule.category_id).exists():
                    raise ValidationError(label("Expense category is inactive.", "খরচের খাতটি এখন বন্ধ আছে।"))
                payment = form.cleaned_data
                result.document = services.command(user, session, business, branch, "expense", {
                    "key": result.key, "date": payment["date"], "credit": payment["credit"],
                    "debit": schedule.category.name, "amount": payment["amount"],
                    "reason": f"{schedule.label} · {result.due.isoformat()}",
                })
            else:
                result.rejected = True
            result.decided_at = timezone.now()
            result.save(update_fields=["document", "rejected", "decided_at"])
    else:
        raise ValidationError(label("Unknown bill action.", "বিলের কাজটি বেছে নিন।"))
    AccessEvent.objects.create(business=ctx.business, actor=user, action="monthly." + action, target_id=result.pk)
    return result
