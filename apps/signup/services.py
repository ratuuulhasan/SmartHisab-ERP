import secrets
from datetime import timedelta

from django.conf import settings
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.core.mail import send_mail
from django.db import IntegrityError, transaction
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.utils.module_loading import import_string
from django.views.decorators.debug import sensitive_variables

from apps.authentication.models import User
from apps.industry.models import Settings
from apps.industry.templates import defaults, starter_units
from apps.pos.models import Register
from apps.subscriptions.models import Edition, PlatformSettings
from apps.subscriptions.policy import audit
from apps.tenants.models import Branch, Warehouse
from apps.tenants.services import open_business
from apps.trading.models import ControlAccount
from apps.trading.services import ACCOUNTS
from apps.website.models import Revision
from .models import Application, Offer
from .offers import can_start, terms


def digest(pk, channel, value):
    return salted_hmac(f"signup.{channel}.{pk}", value, algorithm="sha256").hexdigest()


def available():
    from .readiness import approved
    return approved() and not PlatformSettings.objects.filter(pk=1, maintenance=True).exists()


class DeliveryError(Exception):
    pass


@sensitive_variables()
def begin(data, language):
    from .acquisition import attribution
    offer = data["offer"]
    current = terms(language)
    if (not available() or not current or current.pk != data["terms_id"] or not data["accepted"]
            or not offer.visible or not can_start(offer.edition)):
        raise ValidationError("The offer or terms changed. Reload and review your selection.")
    pending = Application(
        **attribution(data, signup=True),
        offer=offer, terms=current, expires=timezone.now() + timedelta(minutes=15),
        **{key: data[key] for key in ("email", "phone", "owner", "shop", "sector")},
    )
    email_code = f"{secrets.randbelow(10**8):08d}"
    pending.email_digest = digest(pending.pk, "email", email_code)
    if settings.SIGNUP_VERIFY_PHONE:
        if not settings.SIGNUP_SMS_ADAPTER:
            raise DeliveryError
        phone_code = f"{secrets.randbelow(10**8):08d}"
        pending.phone_digest = digest(pending.pk, "phone", phone_code)
    pending.save()
    try:
        message = (f"ইমেইল কোড: {email_code}\n১৫ মিনিটের মধ্যে নিবন্ধনের ব্রাউজারে লিখুন। কোড কাউকে দেবেন না।"
                   if language == "bn" else f"Email code: {email_code}\nValid for 15 minutes. "
                   "Enter it only in the browser where you registered. Never share this code.")
        if send_mail("SmartHisab registration", message, None, [pending.email]) != 1:
            raise DeliveryError
        if pending.phone_digest:
            sender = import_string(settings.SIGNUP_SMS_ADAPTER)
            if sender(recipient=pending.phone, body=f"SmartHisab code: {phone_code}. Valid for 15 minutes.",
                      idempotency_key=f"signup:{pending.pk}", business_id=None) is not True:
                raise DeliveryError
    except Exception:
        # Provider responses may contain credentials or codes. Never propagate them to the browser.
        pending.delete()
        raise DeliveryError from None
    return pending.pk


def initialize(business, pending, offer):
    edition = offer.edition
    branch = Branch.objects.create(business=business, name=offer.branch)
    warehouse = Warehouse.objects.create(business=business, branch=branch, name=offer.warehouse)
    Settings.objects.create(business=business, **defaults(pending.sector, edition.features))
    if "catalogue" in edition.features:
        starter_units(business, pending.sector)
    if "pos" in edition.features:
        Register.objects.create(business=business, warehouse=warehouse, name="Main till", prefix=offer.prefix)
    ControlAccount.objects.bulk_create([
        ControlAccount(business=business, name=name, kind=kind) for name, kind in ACCOUNTS.items()
    ])


class Unavailable(Exception):
    pass


@transaction.atomic
@sensitive_variables()
def complete(pk, data):
    row = Application.objects.select_for_update().filter(pk=pk).first()
    if not row or row.attempts >= 5 or row.expires <= timezone.now():
        return False
    if row.business_id:
        # A retry can acknowledge success but cannot authenticate or return private identifiers.
        return True
    email_ok = constant_time_compare(row.email_digest, digest(row.pk, "email", data["email_code"]))
    phone_ok = not row.phone_digest or constant_time_compare(
        row.phone_digest, digest(row.pk, "phone", data.get("phone_code", "")))
    if not (email_ok and phone_ok):
        row.attempts += 1
        row.save(update_fields=["attempts"])
        return False
    if settings.SIGNUP_VERIFY_PHONE and not row.phone_digest:
        raise Unavailable
    if not Revision.objects.select_for_update().filter(pk=row.terms_id, state="published").exists():
        raise Unavailable
    edition = Edition.objects.select_for_update().get(pk=row.offer.edition_id)
    offer = Offer.objects.select_for_update().get(pk=row.offer_id)
    if (not available() or not offer.visible or offer.edition_id != edition.pk or not can_start(edition)
            or not edition.price_set.exists()):
        raise Unavailable
    offer.edition = edition
    if User.objects.filter(email__iexact=row.email).exists() or (
        row.phone_digest and Application.objects.filter(phone=row.phone, phone_verified=True).exists()
    ):
        raise Unavailable
    user = User(email=row.email, first_name=row.owner)
    validate_password(data["password"], user)
    user.set_password(data["password"])
    try:
        with transaction.atomic():
            user.save(force_insert=True)
    except IntegrityError:
        if User.objects.filter(email__iexact=row.email).exists():
            raise Unavailable from None
        raise
    business = open_business(user, row.shop, trial_edition=edition)
    initialize(business, row, offer)
    row.business = business
    row.verified = timezone.now()
    row.phone_verified = bool(row.phone_digest)
    row.email_digest = row.phone_digest = ""
    try:
        with transaction.atomic():
            row.save()
    except IntegrityError as exc:
        if getattr(getattr(exc.__cause__, "diag", None), "constraint_name", "") == "one_signup_per_verified_phone":
            raise Unavailable from None
        raise
    audit(user, business, "signup.verified", f"edition={edition.pk} terms={row.terms_id}")
    return True
