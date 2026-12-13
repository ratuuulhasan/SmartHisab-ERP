from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404

from apps.accounting.chart import TENDER
from apps.catalogue.models import Variant
from apps.industry.models import Settings
from apps.industry.services import apply_template
from apps.pos.models import Register, Shift
from apps.pos.operations import operate
from apps.signup.models import Application
from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent, Membership
from apps.tenants.services import manage
from apps.trading.models import ControlAccount, Movement
from apps.trading.services import ACCOUNTS
from .forms import step_form, tr
from .models import Progress


OPTIONAL = {6: "pos", 7: "pos", 8: "accounting", 9: "catalogue", 10: "purchasing", 11: "team"}


def eligible(ctx, terms):
    return ctx.owner and all(terms.permits(k, "write") for k in ("business", "branch", "warehouse"))


def scope(user, session, business, lock=False):
    ctx = resolve(user, session, lock=lock)
    if ctx.business.pk != business:
        raise Http404
    terms = require_access(ctx.business, "business", "write")
    if not eligible(ctx, terms):
        raise PermissionDenied
    progress = Progress.objects.filter(business=ctx.business).first() or Progress(business=ctx.business)
    if progress.branch_id and not ctx.branches().filter(pk=progress.branch_id).exists():
        raise Http404
    if progress.warehouse_id and (progress.warehouse.business_id != business
                                  or progress.warehouse.branch_id != progress.branch_id):
        raise Http404
    return ctx, terms, progress


def needs_switch(ctx, progress):
    return bool(progress.branch_id and progress.branch_id != getattr(ctx.branch, "pk", None))


def evidence(ctx, progress):
    shop = ctx.business
    if progress.step == 9:
        return Variant.objects.filter(business=shop, product__business=shop, product__active=True).exists()
    if progress.step == 10:
        return Movement.objects.filter(business=shop, warehouse=progress.warehouse,
                                       document__branch=ctx.branch, qty__gt=0).exists()
    if progress.step == 11:
        return Membership.objects.filter(business=shop, active=True, user__is_active=True).exclude(
            user_id=shop.owner_id).exists()
    return True


def apply_step(user, session, ctx, progress, data):
    step = progress.step
    shop = ctx.business

    def save(kind):
        return manage(user, session, kind, data, expected_business=shop.pk,
                      expected_branch=session.get("branch"))

    if step == 1:
        save("business")
    elif step == 2:
        if data["industry"] == "keep":
            profile = Settings.objects.get(business=shop)
            progress.template = Application.objects.filter(business=shop).values_list(
                "sector", flat=True).first() or profile.sector
        else:
            apply_template(ctx, data["industry"])
            progress.template = data["industry"]
    elif step == 3:
        progress.branch = data.get("location") or save("branch")
    elif step == 4:
        progress.warehouse = data.get("location") or save("warehouse")
    elif step == 6:
        register = data.get("register")
        if not register:
            operate(user, session, shop.pk, ctx.branch.pk, "register",
                    dict(data, warehouse=progress.warehouse_id))
        elif data.get("prefix") and data["prefix"] != register.prefix:
            if Shift.objects.filter(register=register, closed=None).exists():
                raise ValidationError(tr("Close the active shift first.", "আগে চলমান শিফট বন্ধ করুন।"))
            register.prefix = data["prefix"]
            register.save(update_fields=["prefix"])
    elif step == 7:
        progress.rate, progress.inclusive = data["rate"], data["inclusive"]
    elif step == 8:
        for name in TENDER:
            ControlAccount.objects.get_or_create(business=shop, name=name, defaults={"kind": ACCOUNTS[name]})
    elif not evidence(ctx, progress):
        raise ValidationError(tr("Complete this task in the linked module or skip it.",
                                 "লিংক থেকে কাজটি সম্পন্ন করুন অথবা এড়িয়ে যান।"))


@transaction.atomic
def advance(user, session, business, post):
    ctx, terms, progress = scope(user, session, business, lock=True)
    step = progress.step
    if (post.get("version") != str(progress.version) or post.get("step") != str(step)
            or post.get("branch") != str(session.get("branch") or "")):
        raise ValidationError(tr("Setup changed. Reload to continue.", "সেটআপ বদলেছে। পেজ রিলোড করুন।"))
    action = post.get("action")
    if needs_switch(ctx, progress):
        if action != "resume":
            raise PermissionDenied
        return progress.branch_id
    if action == "revisit":
        target = next((n for n in progress.skipped if str(n) == post.get("target")), None)
        if step != 13 or not target or not terms.permits(OPTIONAL[target], "write"):
            raise PermissionDenied
        progress.skipped.remove(target)
        step = target
    elif action == "skip" and step in OPTIONAL:
        progress.skipped.append(step)
    elif action == "save" and step <= 12:
        if step in OPTIONAL:
            require_access(ctx.business, OPTIONAL[step], "write")
        form = step_form(ctx, progress, post)
        if not form.is_valid():
            raise ValidationError(form.errors.as_text())
        apply_step(user, session, ctx, progress, form.cleaned_data)
        progress.completed.append(step)
    else:
        raise PermissionDenied
    progress.version += 1
    progress.save()
    AccessEvent.objects.create(business=ctx.business, actor=user, action=f"setup.{action}.{step}",
                               target_id=ctx.business.pk)
    return progress.branch_id if step == 3 else None
