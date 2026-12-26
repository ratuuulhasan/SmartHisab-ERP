from django import forms
from django.utils import timezone
from uuid import uuid4
from decimal import Decimal

from apps.trading.models import Document
from django.conf import settings
from .chart import CODES as SYSTEM, KINDS, FLOWS, TENDER, LIQUID, chart
from .models import FiscalYear, Period


def date_field(label=None):
    return forms.DateField(label=label, widget=forms.DateInput(attrs={"type":"date"}))


def money_field(label=None, signed=False):
    return forms.DecimalField(label=label, max_digits=20, decimal_places=2, min_value=None if signed else Decimal(".01"))


class Account(forms.Form):
    code = forms.RegexField(r"^[A-Z0-9-]+$", max_length=16)
    name = forms.CharField(max_length=120)
    kind = forms.ChoiceField(choices=[(x,x.title()) for x in KINDS])
    flow = forms.ChoiceField(choices=[(x,x.title()) for x in FLOWS])


class Archive(forms.Form):
    account = forms.ChoiceField()


class Year(forms.Form):
    start = date_field("First day")
    end = date_field("Last day")


class Close(forms.Form):
    target = forms.TypedChoiceField(coerce=int)


class Post(forms.Form):
    key = forms.UUIDField(initial=uuid4, widget=forms.HiddenInput)
    date = date_field("Posting date")
    reason = forms.CharField(max_length=200)
    amount = money_field()
    debit = forms.ChoiceField()
    credit = forms.ChoiceField()


class Allocation(Post):
    source = forms.TypedChoiceField(coerce=int)


class Reverse(forms.Form):
    key = forms.UUIDField(initial=uuid4, widget=forms.HiddenInput)
    date = date_field("Reversal date")
    reason = forms.CharField(max_length=200)
    source = forms.TypedChoiceField(coerce=int)


class Reconcile(forms.Form):
    key = forms.UUIDField(initial=uuid4, widget=forms.HiddenInput)
    start = date_field("Statement start")
    end = date_field("Statement end")
    opening = money_field("Opening bank statement balance", signed=True)
    closing = money_field("Closing bank statement balance", signed=True)
    lines = forms.CharField(required=False, widget=forms.Textarea, label="Matched bank statement lines",
        help_text="One per line: ledger pair ID | statement date (YYYY-MM-DD) | signed amount | bank reference.")


POSTS = ("expense","income","transfer","journal","book_collect","book_pay")
FORMS = {"account":Account,"archive":Archive,"year":Year,"lock":Close,"close":Close,"reconcile":Reconcile,
         "reverse":Reverse, **{key:Allocation if key.startswith("book_") else Post for key in POSTS}}
LABELS = {"account":"Create chart account","archive":"Archive custom account","year":"Create fiscal year",
          "lock":"Lock accounting period","close":"Close fiscal year","reconcile":"Reconcile bank statement",
          "reverse":"Reverse accounting journal","expense":"Record expense","income":"Record other income",
          "transfer":"Transfer between cash and bank","journal":"Post journal","book_collect":"Allocate customer payment",
          "book_pay":"Allocate supplier payment"}


def form_for(ctx, op, data=None):
    form = FORMS[op](data)
    fields = form.fields
    rows = chart(ctx.business)
    active = [name for name,row in rows.items() if row["active"] or (data is not None and op in POSTS)]
    custom = [name for name in active if name not in SYSTEM]
    choices = lambda names: [(name, f'{rows[name]["code"]} · {name}') for name in names]
    if op=="archive":
        fields["account"].choices = choices(custom)
    if "date" in fields:
        fields["date"].initial = timezone.localdate
    if op in POSTS:
        if op == "transfer" and settings.SHOP_WALLETS_ENABLED:
            fields["wallet_reference"] = forms.RegexField(r"^[A-Za-z0-9_-]{4,64}$", required=False)
        sides = {"expense":([n for n in custom if rows[n]["kind"]=="expense"], TENDER),
                 "income":(TENDER,[n for n in custom if rows[n]["kind"]=="income"]),
                 "transfer":(TENDER,LIQUID if settings.SHOP_WALLETS_ENABLED else TENDER),"journal":([*custom,*TENDER,"Opening equity"],)*2,
                 "book_pay":(["Payables"],TENDER),"book_collect":(TENDER,["Receivables"])}
        fields["debit"].choices,fields["credit"].choices = map(choices,sides[op])
    if "source" in fields:
        ops = {"book_collect":["sale","opening_ar"],"book_pay":["receive","opening_ap"],"reverse":POSTS}
        docs = Document.objects.filter(business=ctx.business,branch=ctx.branch,operation__in=ops[op],postingevent__isnull=False)
        # Include reversed documents for idempotent replays. Posting checks their eligibility under lock.
        fields["source"].choices = [(d.pk,str(d)) for d in docs.order_by("-pk")]
    if op in ("lock","close"):
        model = Period if op=="lock" else FiscalYear
        fields["target"].choices = [(r.pk, f"{r.start} — {r.end}") for r in model.objects.filter(business=ctx.business).order_by("start")]
    return form
