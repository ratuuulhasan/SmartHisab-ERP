import calendar
from dataclasses import dataclass
from functools import cached_property
from collections.abc import Mapping
import hashlib
import json
from datetime import date, timedelta
from decimal import Decimal, InvalidOperation

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.pos.services import outstanding
from apps.subscriptions.policy import Policy, require_access
from apps.tenants.context import TenantContext, resolve
from apps.tenants.models import AccessEvent
from apps.trading.models import ControlAccount, Document, JournalTransfer, PostingEvent
from apps.trading.services import ACCOUNTS, KeyConflict, account_due, check_allocation_date
from .calendar import require_open
from .chart import CODES, WALLETS
from .forms import FORMS, POSTS, form_for
from .models import AccountDetail, BankMatch, FiscalYear, Memo, Period, Statement

SETUP = {"year","lock","close","account","archive"}


@dataclass(frozen=True)
class ReportContext(TenantContext):
    """Cache only within a single report read. Revalidation gets a new context."""
    subscription: Policy

    @cached_property
    def visible_branches(self):
        return {b.pk: b for b in self.branches()}

    @cached_property
    def complete(self):
        return super().full_branch()

    def full_branch(self):
        return self.complete


def scope(user, session, business, branch, op=None, *, lock=False, export=False, snapshot=False):
    ctx = resolve(user, session, lock=lock)
    if ctx.business.pk!=business or not ctx.branch or ctx.branch.pk!=branch or not ctx.allows("books.view"):
        raise PermissionDenied
    if export and not ctx.allows("books.export"):
        raise PermissionDenied
    subscription = require_access(ctx.business,"accounting","export" if export else "write" if op else "read")
    if op:
        ctx.require_full_branch()
    if op in SETUP and not ctx.owner:
        raise PermissionDenied
    if op and op not in SETUP and not ctx.allows("books.bank" if op=="reconcile" else "books.post"):
        raise PermissionDenied
    if snapshot:
        return ReportContext(ctx.membership, ctx.branch, subscription)
    return ctx


def configure(ctx, op, data):
    business = ctx.business
    if op=="account":
        if data["code"] in CODES.values() or data["name"].casefold() in {name.casefold() for name in CODES}:
            raise ValidationError("Reserved system account code or name.")
        if (ControlAccount.objects.filter(business=business,name__iexact=data["name"]).exists() or
                AccountDetail.objects.filter(business=business,code=data["code"]).exists()):
            raise ValidationError("Account code or name already exists.")
        account = ControlAccount.objects.create(business=business,name=data["name"],kind=data["kind"])
        return AccountDetail.objects.create(business=business,account=account,code=data["code"],flow=data["flow"])
    if op=="archive":
        item = AccountDetail.objects.get(business=business,account__name=data["account"])
        item.active = False
        item.save(update_fields=["active"])
        return item
    if op=="year":
        start,end = data["start"],data["end"]
        if end<start or (end-start).days>365 or FiscalYear.objects.filter(business=business,start__lte=end,end__gte=start).exists():
            raise ValidationError("Choose a non-overlapping fiscal year of up to 366 days.")
        year = FiscalYear.objects.create(business=business,start=start,end=end)
        day = start
        while day<=end:
            last = min(end, day.replace(day=calendar.monthrange(day.year,day.month)[1]))
            Period.objects.create(business=business,year=year,start=day,end=last)
            if last==end:
                break
            day = last+timedelta(days=1)
        return year
    if op=="lock":
        period = Period.objects.get(business=business,pk=data["target"])
        if period.end>timezone.localdate():
            raise ValidationError("An unfinished period cannot be locked.")
        if period.locked:
            return period
        period.locked = True
        period.save(update_fields=["locked"])
        return period
    year = FiscalYear.objects.get(business=business,pk=data["target"])
    next_day = year.start.toordinal()
    for period in year.periods.order_by("start"):
        if not period.locked or period.start.toordinal() != next_day or period.end < period.start:
            raise ValidationError("Lock every period and check fiscal calendar coverage before closing.")
        next_day = period.end.toordinal() + 1
    if next_day != year.end.toordinal() + 1:
        raise ValidationError("Locked periods must cover the full fiscal year.")
    year.closed = True
    year.save(update_fields=["closed"])
    return year


def bank_pairs(ctx):
    return JournalTransfer.objects.filter(business=ctx.business,document__branch=ctx.branch,
        document__postingevent__isnull=False).filter(Q(debit__name="Bank")|Q(credit__name="Bank")).select_related("document","debit","credit")


def reconcile(ctx,user,data,digest):
    prior = Statement.objects.filter(business=ctx.business,key=data["key"]).first()
    if prior:
        if prior.digest!=digest:
            raise KeyConflict("Reconciliation key already used.")
        return prior
    start,end = data["start"],data["end"]
    previous = Statement.objects.filter(business=ctx.business,branch=ctx.branch).order_by("-end").first()
    if end<start or end>timezone.localdate():
        raise ValidationError("Invalid bank statement dates.")
    if previous and (start!=previous.end+timedelta(days=1) or data["opening"]!=previous.closing):
        raise ValidationError("Continue from the previous closing date and balance.")
    if not previous and data["opening"]!=0:
        raise ValidationError("Start with zero and include the opening bank deposit as a statement line.")
    statement = Statement.objects.create(business=ctx.business,branch=ctx.branch,actor=user,key=data["key"],digest=digest,
        start=start,end=end,opening=data["opening"],closing=data["closing"])
    balance = data["opening"]
    for line in data["lines"].splitlines():
        try:
            pair_id,day,raw,reference = [field.strip() for field in line.split("|",3)]
            pair_id,day,value = int(pair_id),date.fromisoformat(day),Decimal(raw)
        except (ValueError,InvalidOperation) as exc:
            raise ValidationError("Invalid bank statement line.") from exc
        if not 0 < pair_id < 2**63:
            raise ValidationError("Invalid bank journal reference.")
        pair = bank_pairs(ctx).filter(pk=pair_id,document__date__lte=end,bankmatch__isnull=True).first()
        if (not pair or not value.is_finite() or value!=(pair.amount if pair.debit.name=="Bank" else -pair.amount)
                or not start<=day<=end or not 1<=len(reference)<=120):
            raise ValidationError("Bank line does not match an available posting, date, amount or reference.")
        BankMatch.objects.create(business=ctx.business,statement=statement,pair=pair,reference=reference,date=day,value=value)
        balance += value
    if balance!=statement.closing:
        raise ValidationError("Matched lines do not reconcile the statement opening and closing balances.")
    return statement


def journal(ctx,user,op,d,digest):
    prior = Document.objects.filter(business=ctx.business,key=d["key"]).first()
    if prior:
        if prior.digest!=digest:
            raise KeyConflict("Posting key already used.")
        return prior
    if d["date"]>timezone.localdate():
        raise ValidationError("Choose a current or historical date.")
    require_open(ctx.business,d["date"])
    source = contact = None
    if "source" in d:
        source = get_object_or_404(Document,business=ctx.business,branch=ctx.branch,pk=d["source"])
        contact = source.contact
        if source.date>d["date"] or source.followups.filter(operation="reverse").exists():
            raise ValidationError("Source has been reversed or has a later posting date.")
    if op in ("book_pay","book_collect"):
        check_allocation_date(source, d["date"])
        due = outstanding(source.receipt) if source.operation=="sale" else account_due(source)
        if not contact or d["amount"]>due or source.followups.filter(date__gt=d["date"]).exists():
            raise ValidationError("Invalid payment date or amount for this open item.")
    if op=="reverse":
        total = source.total
        legs = [(pair.credit,pair.debit,pair.amount) for pair in source.journal.select_related("debit","credit")]
    else:
        if d["debit"]==d["credit"]:
            raise ValidationError("Debit and credit must be distinct.")
        def account(name):
            if name in CODES:
                return ControlAccount.objects.get_or_create(business=ctx.business,name=name,defaults={"kind":ACCOUNTS[name]})[0]
            custom = ControlAccount.objects.filter(business=ctx.business,name=name,accountdetail__active=True).first()
            if not custom:
                raise ValidationError("This account is archived.")
            return custom
        total = d["amount"]
        if d["credit"] in WALLETS.values():
            from .wallets import require_funds
            require_funds(ctx, d["credit"], total, d["date"])
        elif d.get("wallet_reference"):
            raise ValidationError("Wallet details require a wallet withdrawal.")
        legs = [(account(d["debit"]),account(d["credit"]),total)]
    doc = Document.objects.create(business=ctx.business,branch=ctx.branch,actor=user,key=d["key"],digest=digest,
        date=d["date"],operation=op,source=source,contact=contact,total=total)
    if op == "transfer" and d["credit"] in WALLETS.values():
        from .wallets import evidence
        provider = next(key for key, name in WALLETS.items() if name == d["credit"])
        evidence(doc, provider, d.get("wallet_reference"), total)
    Memo.objects.create(business=ctx.business,document=doc,reason=d["reason"])
    for debit,credit,amount in legs:
        JournalTransfer.objects.create(business=ctx.business,document=doc,debit=debit,credit=credit,amount=amount)
    PostingEvent.objects.create(business=ctx.business,document=doc)
    return doc


@transaction.atomic
def command(user,session,business,branch,op,raw):
    if op not in FORMS:
        raise ValidationError("Unknown accounting action.")
    ctx = scope(user,session,business,branch,op,lock=True)
    if not isinstance(raw,Mapping):
        raise ValidationError("Submit an object of accounting fields.")
    form = form_for(ctx,op,raw)
    if set(raw)-set(form.fields)-{"csrfmiddlewaretoken"}:
        raise ValidationError("Unexpected accounting fields.")
    if not form.is_valid():
        raise ValidationError([f"{field}: {message}" for field,errors in form.errors.items() for message in errors])
    d = form.cleaned_data
    if op == "transfer":
        if not d.get("wallet_reference"):
            d.pop("wallet_reference", None)
        if "wallet_reference" in d:
            d["wallet_reference"] = d["wallet_reference"].upper()
    digest = hashlib.sha256(json.dumps([branch,op,d],sort_keys=True,default=str).encode()).hexdigest()
    if op in SETUP:
        result = configure(ctx,op,d)
    elif op=="reconcile":
        result = reconcile(ctx,user,d,digest)
    else:
        result = journal(ctx,user,op,d,digest)
    if op in SETUP or not AccessEvent.objects.filter(business=ctx.business,action="books."+op,target_id=result.pk).exists():
        AccessEvent.objects.create(business=ctx.business,actor=user,action="books."+op,target_id=result.pk)
    return result
