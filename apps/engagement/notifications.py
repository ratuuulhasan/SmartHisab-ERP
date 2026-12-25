from datetime import timedelta
from urllib.parse import urlsplit

from django.conf import settings
from django.core import signing
from django.core.exceptions import PermissionDenied
from django.core.mail import EmailMessage, get_connection
from django.db import transaction
from django.db.models import Q
from django.http import Http404
from django.urls import reverse
from django.utils import timezone
from django.utils.crypto import salted_hmac
from django.utils.module_loading import import_string

from apps.subscriptions.policy import MaintenancePaused, maintenance_active
from config.trace import record
from apps.tenants.models import Business
from .models import ConsentEvent, Delivery, Profile
from .services import consent, scope

SALT = "engagement.optout"


class RetryLater(Exception):
    """A configured adapter certifies the message was not accepted."""


def destination(profile,channel):
    return profile.email if channel=="email" else profile.phone


def unsubscribe_token(profile,channel,delivery_key=None):
    address = destination(profile,channel)
    payload = [profile.business_id, profile.pk, channel, salted_hmac(SALT, address).hexdigest()]
    if delivery_key is None:
        return signing.dumps(payload, salt=SALT)
    # Retry the same signed opt-out link even when the provider retries minutes later.
    return "v2." + signing.Signer(salt=SALT + ".delivery").sign_object([*payload, str(delivery_key)])


@transaction.atomic
def unsubscribe(token):
    try:
        if token.startswith("v2."):
            business, pk, channel, digest, _ = signing.Signer(salt=SALT + ".delivery").unsign_object(token[3:])
        else:
            business,pk,channel,digest = signing.loads(token,salt=SALT)
    except (signing.BadSignature,ValueError,TypeError) as exc:
        raise Http404 from exc
    if channel not in ("sms","email"):
        raise Http404
    Business.objects.select_for_update().get(pk=business)
    profile = Profile.objects.filter(business_id=business,pk=pk).first()
    if not profile or salted_hmac(SALT,destination(profile,channel)).hexdigest()!=digest:
        raise Http404
    field = channel+"_consent"
    if getattr(profile,field):
        setattr(profile,field,False)
        profile.revision += 1
        profile.save(update_fields=[field,"revision"])
        ConsentEvent.objects.create(business_id=business,branch_id=profile.branch_id,profile=profile,
            evidence="Recipient unsubscribe link",email_consent=profile.email_consent,
            sms_consent=profile.sms_consent,revision=profile.revision)


def dispatch(job):
    profile, template = job.profile,job.template
    mode = getattr(settings,"ENGAGEMENT_"+template.channel.upper()+"_ADAPTER","mock")
    if mode=="mock":
        return "simulated"
    origin = getattr(settings,"ENGAGEMENT_PUBLIC_ORIGIN","").rstrip("/")
    parsed = urlsplit(origin)
    if parsed.scheme!="https" or not parsed.hostname or parsed.username or parsed.path or parsed.query or parsed.fragment:
        return "unconfigured"
    link = origin+reverse("crm-unsubscribe",args=[unsubscribe_token(profile,template.channel,job.key)])
    body = template.body.replace("{customer}",profile.contact.name).replace("{business}",job.business.name)
    body += "\nUnsubscribe: "+link
    address = destination(profile,template.channel)
    if template.channel=="email" and mode=="smtp":
        connection = get_connection("django.core.mail.backends.smtp.EmailBackend",timeout=15)
        sent = EmailMessage(template.name,body,to=[address],connection=connection).send()
        return "sent" if sent==1 else "uncertain"
    if template.channel=="sms" and "." in mode:
        # A deployment-supplied provider adapter must acknowledge acceptance explicitly.
        accepted = import_string(mode)(recipient=address,body=body,idempotency_key=f"{job.business_id}:{job.key}",business_id=job.business_id)
        return "sent" if accepted is True else "uncertain"
    return "unconfigured"


def run_one():
    if maintenance_active():
        return None
    now = timezone.now()
    with transaction.atomic():
        job = Delivery.objects.select_for_update(skip_locked=True).filter(
            Q(next_attempt__isnull=True)|Q(next_attempt__lte=now),state="pending",due__lte=now).order_by("due","pk").first()
        if not job:
            return None
        job.state,job.claimed = "sending",now
        job.attempts += 1
        job.save(update_fields=["state","claimed","attempts"])
    dispatch_started = False
    try:
        with transaction.atomic():
            scope(job.actor,{"business":job.business_id,"branch":job.branch_id},job.business_id,job.branch_id,"schedule",write=True)
            job = Delivery.objects.select_related("profile__contact","template","business").get(pk=job.pk)
            eligible = job.profile.revision==job.revision and consent(job.profile,job.template.channel)
        dispatch_started = eligible
        state = dispatch(job) if eligible else "suppressed"
    except MaintenancePaused:
        if not dispatch_started:
            if Delivery.objects.filter(pk=job.pk, state="sending", claimed=now).update(
                    state="pending", claimed=None, attempts=job.attempts - 1):
                record("messages", "pending", job.pk, actor=job.actor_id, business=job.business_id)
            return None
        # Never replay an ambiguous provider result.
        state = "uncertain"
    except (PermissionDenied,Http404):
        state = "suppressed"
    except RetryLater:
        state = "pending" if job.attempts<3 else "failed"
    except Exception:
        # Provider acceptance is ambiguous. Do not log addresses, content or exception text.
        state = "uncertain"
    update = {"state":state}
    if state=="pending":
        update["next_attempt"] = now+timedelta(minutes=2**job.attempts)
    if Delivery.objects.filter(pk=job.pk, state="sending", claimed=now).update(**update):
        record("messages", state, job.pk, actor=job.actor_id, business=job.business_id)
    return state
