from collections.abc import Mapping
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import transaction
from django.http import Http404
from apps.subscriptions.policy import policy, require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from apps.trading.services import KeyConflict
from .benefits import post_wallet
from .forms import ACTIONS, form_for
from .models import (CommissionRule, ConsentEvent, CustomerGroup, Delivery, FollowUp, Lead, Listing,
                     MessageTemplate, Profile, Promotion, Publication, RewardRule)


def available(ctx, mode="read"):
    terms = policy(ctx.business)
    return {key:config[2] for key,config in ACTIONS.items() if ctx.allows(config[1]) and terms.permits(config[0],mode)}


def scope(user,session,business,branch,action=None,write=False):
    ctx = resolve(user,session,lock=write)
    if ctx.business.pk!=business or not ctx.branch or ctx.branch.pk!=branch:
        raise PermissionDenied
    if action:
        if action not in ACTIONS:
            raise Http404
        feature,grant,*_ = ACTIONS[action]
        require_access(ctx.business,feature,"write" if write else "read")
        if not ctx.allows(grant):
            raise PermissionDenied
    elif not available(ctx):
        raise PermissionDenied
    return ctx


def consent(profile,channel):
    return bool(profile.email and profile.email_consent) if channel=="email" else bool(profile.phone and profile.sms_consent)


def save_profile(ctx,actor,d):
    evidence = d.pop("evidence")
    revision = d.pop("revision")
    row,created = Profile.objects.get_or_create(business=ctx.business,branch=ctx.branch,contact=d.pop("contact"))
    if not created and revision!=row.revision:
        raise ValidationError("The profile or consent changed. Open the current profile before editing.")
    for key,value in d.items():
        setattr(row,key,value)
    if not created:
        row.revision += 1
    row.save()
    ConsentEvent.objects.create(business=ctx.business,branch=ctx.branch,profile=row,actor=actor,
        evidence=evidence,email_consent=row.email_consent,sms_consent=row.sms_consent,revision=row.revision)
    return row


@transaction.atomic
def command(user,session,business,branch,action,raw):
    ctx = scope(user,session,business,branch,action,write=True)
    if not isinstance(raw,Mapping):
        raise ValidationError("Supply an object of engagement fields.")
    form = form_for(ctx,action,raw)
    if set(raw)-set(form.fields)-{"csrfmiddlewaretoken"}:
        raise ValidationError("Unexpected engagement fields.")
    if not form.is_valid():
        raise ValidationError([f"{k}: {m}" for k,messages in form.errors.items() for m in messages])
    d = form.cleaned_data.copy()
    owner = dict(business=ctx.business,branch=ctx.branch)
    token = None
    if action in ("issue","claim","redeem"):
        result,token = post_wallet(ctx,user,action,d)
    elif action=="group":
        result,_ = CustomerGroup.objects.get_or_create(**owner,**d)
    elif action=="profile":
        result = save_profile(ctx,user,d)
    elif action=="lead":
        result = d.pop("existing") or Lead(**owner)
        for key,value in d.items():
            setattr(result,key,value)
        result.save()
    elif action=="follow":
        result = FollowUp.objects.create(**owner,actor=user,**d)
    elif action=="done":
        result = d["followup"]
        result.done = True
        result.save(update_fields=["done"])
    elif action=="reward":
        result,_ = RewardRule.objects.update_or_create(**owner,defaults=d)
    elif action=="promotion":
        result,_ = Promotion.objects.update_or_create(**owner,code=d.pop("code").upper(),defaults=d)
    elif action=="commission":
        result,_ = CommissionRule.objects.update_or_create(**owner,member=d.pop("member"),defaults=d)
    elif action=="template":
        rest = d["body"].replace("{customer}","").replace("{business}","")
        if "{" in rest or "}" in rest:
            raise ValidationError("Use the listed placeholders only.")
        result = MessageTemplate.objects.create(**owner,**d)
    elif action=="schedule":
        prior = Delivery.objects.filter(business=ctx.business,key=d["key"]).first()
        if prior:
            if (prior.branch_id,prior.actor_id,prior.profile_id,prior.template_id,prior.due)!=(
                    ctx.branch.pk,user.pk,d["profile"].pk,d["template"].pk,d["due"]):
                raise KeyConflict("Scheduling key already used.")
            return prior,None
        if not consent(d["profile"],d["template"].channel):
            raise ValidationError("Current channel consent is required.")
        result = Delivery.objects.create(**owner,actor=user,revision=d["profile"].revision,**d)
    elif action=="publish":
        result,_ = Publication.objects.update_or_create(**owner,defaults=d)
    else:
        result,_ = Listing.objects.update_or_create(**owner,variant=d.pop("variant"),defaults=d)
    if action not in ("claim","redeem","issue") or not AccessEvent.objects.filter(
            business=ctx.business,action="engagement."+action,target_id=result.pk).exists():
        AccessEvent.objects.create(business=ctx.business,actor=user,action="engagement."+action,target_id=result.pk)
    return result,token
