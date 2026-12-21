"""Branch-scoped staff, dual payroll review and material conversion."""
from decimal import Decimal, localcontext
import hashlib
import json
from uuid import uuid4

from django import forms
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.accounting.calendar import require_open
from apps.catalogue.models import Variant
from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.tenants.models import Membership, AccessEvent
from apps.trading.models import Balance, Document, Movement, PostingEvent
from apps.trading.services import MAX_AMOUNT, entry, money, move

from .models import Employee, Workday, Payroll, Recipe, ProductionRun, SalesTarget, CommandLog

ACTIONS = {
    "staff": ("workforce.manage", "Employee profiles"),
    "attendance": ("workforce.manage", "Attendance"),
    "target": ("workforce.manage", "Monthly sales targets"),
    "prepare": ("payroll.prepare", "Prepare payroll"),
    "review": ("payroll.approve", "Review payroll"),
    "recipe": ("manufacturing.post", "Bills of materials"),
    "produce": ("manufacturing.post", "Post production"),
    "segments": ("crm.manage", "Customer segments"),
}


def features(op):
    feature = ACTIONS[op][0].split(".")[0]
    return {feature, *{"payroll": ("accounting","workforce"), "manufacturing": ("purchasing","accounting"),
                      "crm": ("accounting",)}.get(feature, ())}


def available(ctx, terms, *, complete=None):
    if complete is None:
        complete = ctx.full_branch()
    return {op: title for op, (grant, title) in ACTIONS.items()
            if ctx.allows(grant) and (op != "segments" or ctx.allows("books.view"))
            and all(terms.permits(f) for f in features(op))
            and (op in ("recipe","produce") or complete)}


def scope(user, session, business, branch, op, write=False):
    if op not in ACTIONS:
        raise Http404
    ctx = resolve(user, session, lock=write)
    if (ctx.business.pk != business or not ctx.branch or ctx.branch.pk != branch
            or not ctx.allows(ACTIONS[op][0]) or (op == "segments" and not ctx.allows("books.view"))):
        raise PermissionDenied
    if op not in ("recipe","produce"):
        ctx.require_full_branch()
    for feature in sorted(features(op)):
        require_access(ctx.business, feature, "write" if write else "read")
    return ctx


def employees(ctx):
    return Employee.objects.filter(branch=ctx.branch, member__business=ctx.business).select_related("member__user")


def payments(ctx):
    return Payroll.objects.filter(employee__in=employees(ctx)).select_related("employee__member__user")


def parts(ctx):
    return Variant.objects.filter(business=ctx.business, product__active=True, product__kind__in=["simple","variable"],
                                  tracking__isnull=True).order_by("sku")


def amount(positive=False):
    return forms.DecimalField(max_digits=18, decimal_places=2, min_value=Decimal(".01") if positive else 0)


def form_for(ctx, op, raw=None):
    f = forms.Form(raw)
    fields = f.fields
    fields["key"] = forms.UUIDField(initial=uuid4, widget=forms.HiddenInput)
    if op == "staff":
        team = Membership.objects.filter(business=ctx.business, active=True, user__is_active=True).filter(
            Q(user_id=ctx.business.owner_id) | Q(branchaccess__branch=ctx.branch)).select_related("user").distinct()
        fields["member"] = forms.TypedChoiceField(coerce=int, choices=[(m.pk, str(m.user)) for m in team])
        fields["title"] = forms.CharField(max_length=100)
    if op in ("attendance","target","prepare"):
        fields["employee"] = forms.ModelChoiceField(employees(ctx))
    if op in ("target","prepare"):
        fields["month"] = forms.DateField(input_formats=["%Y-%m"], widget=forms.TextInput(attrs={"type":"month"}))
    if op == "attendance":
        fields["day"] = forms.DateField(initial=timezone.localdate, widget=forms.DateInput(attrs={"type":"date"}))
        fields["status"] = forms.ChoiceField(choices=Workday._meta.get_field("status").choices)
    if op == "target":
        fields["target"] = amount(True)
    if op == "prepare":
        fields.update(salary=amount(True), allowance=amount(), withheld=amount(),
                      tender=forms.ChoiceField(choices=Payroll._meta.get_field("tender").choices))
    if op == "review":
        fields["payroll"] = forms.IntegerField(min_value=1, max_value=2**63-1, label="Payroll ID")
        fields["decision"] = forms.ChoiceField(choices=[("approve","Approve"),("reject","Reject")])
    if op == "recipe":
        fields["name"] = forms.CharField(max_length=100, label="Recipe name and version")
        fields["output"] = forms.ModelChoiceField(parts(ctx))
        fields["materials"] = forms.CharField(widget=forms.Textarea, max_length=6000,
            help_text="One material per line. Enter SKU and quantity per finished unit separated by a tab or space.")
    if op == "produce":
        fields["warehouse"] = forms.ModelChoiceField(ctx.locations())
        fields["recipe"] = forms.ModelChoiceField(Recipe.objects.filter(branch=ctx.branch).select_related("output"))
        fields["units"] = forms.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"))
    if op in ("review","produce"):
        fields["confirm"] = forms.BooleanField(label="I checked the details and authorize this action.")
    return f


def recipe(ctx, data):
    materials = {}
    qty_field = forms.DecimalField(max_digits=18, decimal_places=6, min_value=Decimal(".000001"))
    for line in data["materials"].splitlines():
        values = line.strip().rsplit(None, 1)
        if len(values) != 2 or len(materials) >= 100:
            raise ValidationError("Enter 1 to 100 SKU and quantity pairs.")
        part = parts(ctx).filter(sku__iexact=values[0]).first()
        if not part or part == data["output"] or str(part.pk) in materials:
            raise ValidationError("Select distinct active materials other than the output.")
        materials[str(part.pk)] = str(qty_field.clean(values[1]))
    if not materials or Recipe.objects.filter(branch=ctx.branch, name=data["name"]).exists():
        raise ValidationError("Use a new recipe name and at least one material.")
    return Recipe.objects.create(branch=ctx.branch, name=data["name"], output=data["output"], materials=materials)


def manufacture(ctx, data, post):
    bill, warehouse, units = data["recipe"], data["warehouse"], data["units"]
    required = {int(k): Decimal(v)*units for k,v in bill.materials.items()}
    ids = set(required) | {bill.output_id}
    items = parts(ctx).in_bulk(ids)
    if not required or bill.output_id in required or set(items) != ids:
        raise ValidationError("Check the active untracked ingredients and finished item.")
    if Movement.objects.filter(warehouse=warehouse, variant_id__in=ids, document__date__gt=post["date"]).exists():
        raise ValidationError("Later stock history exists.")
    balances = {r.variant_id:r for r in Balance.objects.select_for_update().filter(
        business=ctx.business, warehouse=warehouse, variant_id__in=ids).order_by("variant_id")}
    lines = []
    total = Decimal(0)
    for pk, qty in sorted(required.items()):
        stock = balances.get(pk)
        if (not stock or qty <= 0 or qty > stock.qty or qty != qty.quantize(Decimal(".000001"))):
            raise ValidationError("Insufficient stock or invalid material precision.")
        cost = money(stock.value * qty / stock.qty)
        total += cost
        lines.append((items[pk], -qty, -cost, stock.value / stock.qty))
    if total > MAX_AMOUNT:
        raise ValidationError("Production total exceeds the supported range.")
    doc = Document.objects.create(**post, operation="manufacture", warehouse=warehouse, total=total)
    for variant, qty, cost, unit in lines + [(items[bill.output_id], units, total, total/units)]:
        move(doc, variant, qty, cost, unit, 0)
    entry(doc, "Production clearing", "Stock", total)
    entry(doc, "Stock", "Production clearing", total)
    PostingEvent.objects.create(business=ctx.business, document=doc)
    return ProductionRun.objects.create(recipe=bill, units=units, document=doc)


def review(ctx, data, post):
    user = post["actor"]
    pay = get_object_or_404(payments(ctx).select_for_update(of=("self",)), pk=data["payroll"])
    if pay.rejected_by_id or pay.payment_id:
        raise ValidationError("This payroll decision is final.")
    if user.pk in (pay.maker_id, pay.first_id, pay.employee.member.user_id):
        raise PermissionDenied
    if data["decision"] == "reject":
        pay.rejected_by = user
    elif not pay.first_id:
        pay.first = user
    else:
        # Revalidate the original reviewer before committing the payment.
        scope(pay.first, {"business":ctx.business.pk, "branch":ctx.branch.pk},
              ctx.business.pk, ctx.branch.pk, "review", write=True)
        require_open(ctx.business, post["date"])
        doc = Document.objects.create(**post, operation="payroll", total=pay.salary+pay.allowance)
        entry(doc, "Payroll expense", pay.tender, pay.net)
        entry(doc, "Payroll expense", "Payroll deductions payable", pay.withheld)
        PostingEvent.objects.create(business=ctx.business, document=doc)
        pay.second, pay.payment = user, doc
    pay.save(update_fields=["rejected_by","first","second","payment"])
    return pay


@transaction.atomic
def command(user, session, business, branch, op, raw):
    ctx = scope(user, session, business, branch, op, write=True)
    if op == "segments":
        raise PermissionDenied
    form = form_for(ctx, op, raw)
    if set(raw) - set(form.fields) - {"csrfmiddlewaretoken"} or not form.is_valid():
        raise ValidationError(form.errors.as_text() or "Unexpected fields.")
    data = form.cleaned_data
    key = data.pop("key")
    canonical = {k: getattr(v, "pk", v) for k,v in data.items()}
    digest = hashlib.sha256(json.dumps([op,canonical], default=str, sort_keys=True).encode()).hexdigest()
    prior = CommandLog.objects.filter(branch=ctx.branch, key=key).first()
    if prior:
        if prior.actor_id != user.pk or prior.digest != digest:
            raise ValidationError("This request key was used for another action.")
        return prior
    today = timezone.localdate()
    if Document.objects.filter(business=ctx.business, key=key).exists():
        raise ValidationError("Request key already posted.")
    post = dict(business=ctx.business, branch=ctx.branch, actor=user, date=today, key=key, digest=digest)
    if op == "staff":
        row, _ = Employee.objects.update_or_create(branch=ctx.branch, member_id=data["member"],
                                                    defaults={"title":data["title"]})
    elif op == "attendance":
        if data["day"] > today:
            raise ValidationError("Attendance cannot be recorded in the future.")
        row, _ = Workday.objects.update_or_create(employee=data["employee"], day=data["day"],
                                                  defaults={"status":data["status"]})
    elif op == "target":
        row, _ = SalesTarget.objects.update_or_create(employee=data["employee"], month=data["month"],
                                                      defaults={"target":data["target"]})
    elif op == "prepare":
        employee = data["employee"]
        if (data["month"] > today or data["salary"] + data["allowance"] <= data["withheld"]
                or employee.member.user_id == user.pk):
            raise ValidationError("Choose another employee, a current or earlier month and positive net pay.")
        if Payroll.objects.filter(employee__member=employee.member, month=data["month"], rejected_by=None).exists():
            raise ValidationError("An active payroll exists for this employee and month.")
        row = Payroll.objects.create(maker=user, **data)
    elif op == "review":
        row = review(ctx, data, post)
    elif op == "recipe":
        row = recipe(ctx, data)
    else:
        require_open(ctx.business, today)
        with localcontext() as precision:
            precision.prec = 64
            row = manufacture(ctx, data, post)
    AccessEvent.objects.create(business=ctx.business, actor=user, action="operations."+op, target_id=row.pk)
    return CommandLog.objects.create(branch=ctx.branch, actor=user, key=key, digest=digest,
                                     operation=op, target=row.pk)
