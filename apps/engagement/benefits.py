"""All callers hold the business posting lock inside an atomic transaction."""
import hashlib
import json
from decimal import Decimal
from django.conf import settings
from django.core.exceptions import ValidationError
from django.db.models import Sum
from django.utils import timezone
from django.utils.crypto import salted_hmac

from apps.accounting.calendar import require_open
from apps.subscriptions.policy import policy, require_access
from apps.trading.models import Document, PostingEvent
from apps.trading.services import KeyConflict, entry, money
from .models import Benefit, CommissionRule, GiftCard, Profile, Promotion, RewardRule


def discount(ctx, code, customer, subtotal):
    require_access(ctx.business,"rewards","write")
    today = timezone.localdate()
    promo = Promotion.objects.filter(business=ctx.business,branch=ctx.branch,code=code.upper(),active=True,
                                     starts__lte=today,ends__gte=today).first()
    if not promo or (promo.group_id and not Profile.objects.filter(business=ctx.business,branch=ctx.branch,
            contact=customer,group_id=promo.group_id).exists()):
        raise ValidationError("Promotion is unavailable for this sale.")
    return money(subtotal*promo.percent/100)


def record(doc, kind, **values):
    return Benefit.objects.create(business=doc.business,branch=doc.branch,document=doc,kind=kind,**values)


def earned(ctx,doc,rows):
    terms = policy(ctx.business)
    basis = sum(row["net"] for row in rows)
    if not basis:
        return
    if doc.contact_id and terms.permits("rewards","write"):
        profile = Profile.objects.filter(business=ctx.business,branch=ctx.branch,contact_id=doc.contact_id,enrolled=True).first()
        rule = RewardRule.objects.filter(business=ctx.business,branch=ctx.branch).first()
        if profile and rule:
            points = int(basis*rule.points_per_hundred/100)
            if points:
                record(doc,"earn",profile=profile,basis=basis,points=points)
    if terms.permits("commissions","write"):
        rule = CommissionRule.objects.filter(business=ctx.business,branch=ctx.branch,member=ctx.membership).first()
        value = money(basis*rule.percent/100) if rule else 0
        if value:
            record(doc,"commission",member=ctx.membership,basis=basis,value=value)
            entry(doc,"Commission expense","Commission payable",value)


def returned(original,doc,lines):
    net = sum(row["net"] for row in lines)
    if not net:
        return
    for award in original.benefits.filter(kind__in=("earn","commission")):
        offsets = award.offsets.aggregate(b=Sum("basis"),p=Sum("points"),v=Sum("value"))
        cumulative = net-(offsets["b"] or 0)
        if cumulative>award.basis:
            raise ValidationError("Return exceeds the original benefit basis.")
        points = -int(award.points*cumulative/award.basis)-(offsets["p"] or 0)
        value = -money(award.value*cumulative/award.basis)-(offsets["v"] or 0)
        record(doc,"points_return" if award.kind=="earn" else "comm_return",profile_id=award.profile_id,member_id=award.member_id,
               source=award,basis=-net,points=points,value=value)
        if value:
            entry(doc,"Commission payable","Commission expense",-value)


def point_balance(profile):
    return Benefit.objects.filter(profile=profile).aggregate(n=Sum("points"))["n"] or 0


def card_token(business,key,secret=None):
    return salted_hmac("engagement.gift.issue",f"{business.pk}/{key}",secret=secret,algorithm="sha256").hexdigest()[:32]


def fingerprint(code):
    return hashlib.sha256(code.upper().encode("ascii")).hexdigest()


def post_wallet(ctx,user,action,data):
    require_access(ctx.business,"corrections","write")
    raw = {k:getattr(v,"pk",v) for k,v in data.items()}
    digest = hashlib.sha256(json.dumps([ctx.branch.pk,user.pk,action,raw],sort_keys=True,default=str).encode()).hexdigest()
    token = card_token(ctx.business,data["key"]) if action=="issue" else None
    doc = Document.objects.filter(business=ctx.business,key=data["key"]).first()
    if doc:
        if doc.digest!=digest:
            raise KeyConflict("This key belongs to another posting.")
        if action=="issue":
            stored = doc.benefits.select_related("card").get(kind="issue").card.digest
            if fingerprint(token)!=stored:
                for secret in settings.SECRET_KEY_FALLBACKS:
                    token = card_token(ctx.business,data["key"],secret)
                    if fingerprint(token)==stored:
                        break
                else:
                    raise KeyConflict("Card already issued. Use the original code.")
        return doc,token
    today = timezone.localdate()
    require_open(ctx.business,today)
    amount = data.get("amount")
    profile = data.get("profile")
    card = None
    points = 0
    if action=="issue":
        card = GiftCard.objects.create(business=ctx.business,branch=ctx.branch,digest=fingerprint(token))
        debit,credit = data["tender"],"Gift card liability"
    elif action=="claim":
        card = GiftCard.objects.filter(business=ctx.business,branch=ctx.branch,digest=fingerprint(data["code"])).first()
        if not card or amount>(Benefit.objects.filter(card=card).aggregate(n=Sum("value"))["n"] or 0):
            raise ValidationError("Card or available amount is invalid.")
        debit,credit = "Gift card liability","Store credit"
    else:
        rule = RewardRule.objects.filter(business=ctx.business,branch=ctx.branch).first()
        if not profile.enrolled or not rule or data["points"]>point_balance(profile):
            raise ValidationError("Insufficient eligible points or inactive membership.")
        points = -data["points"]
        amount = money(-points*rule.point_value)
        debit,credit = "Loyalty rewards","Store credit"
    doc = Document.objects.create(business=ctx.business,branch=ctx.branch,actor=user,contact=profile.contact if profile else None,
        operation="reward_"+action,date=today,key=data["key"],digest=digest,total=amount)
    entry(doc,debit,credit,amount)
    record(doc,action,profile=profile,card=card,value=-amount if action=="claim" else amount,points=points)
    PostingEvent.objects.create(business=ctx.business,document=doc)
    return doc,token
