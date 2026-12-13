import calendar
from hashlib import sha256
from datetime import timedelta
from decimal import Decimal, ROUND_HALF_UP
from uuid import NAMESPACE_URL, uuid5

from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404
from django.utils import timezone

from apps.tenants.models import Business, Membership
from .models import Account, Coupon, Coverage, Edition, Feature, Invoice, Package, Payment, PlatformSettings, Price, RESOURCES
from .policy import audit, refresh
from .models import BillingProfile
from .plans import compare


def operator(user):
    if not (user.is_authenticated and user.is_active and user.is_superuser):
        raise PermissionDenied


def owner(user, business_id):
    return get_object_or_404(Membership.objects.select_related("business"), user=user, active=True, user__is_active=True,
                             business_id=business_id, business__owner=user, business__active=True).business


def lock_business(pk):
    return get_object_or_404(Business.objects.select_for_update(), pk=pk)


@transaction.atomic
def publish(actor, values):
    operator(actor)
    if (set(values["features"]) - set(Feature.values) or
            ("warehouse" in values["features"] and "branch" not in values["features"])):
        raise ValidationError("Invalid package features.")
    if (not values["prices"] or set(values["limits"]) - set(RESOURCES) or
            any(not isinstance(n, int) or n < 0 for n in values["limits"].values()) or
            values["limits"].get("users") == 0 or not 0 <= values["trial_days"] <= 365 or
            not 0 <= values["grace_days"] <= 365):
        raise ValidationError("Invalid package terms.")
    package, _ = Package.objects.get_or_create(name=values["name"])
    package = Package.objects.select_for_update().get(pk=package.pk)
    previous = package.edition_set.order_by("-revision").first()
    edition = Edition.objects.create(package=package, revision=previous.revision + 1 if previous else 1,
                                     features=values["features"], limits=values["limits"],
                                     trial_days=values["trial_days"], grace_days=values["grace_days"],
                                     expired_read=values["expired_read"], expired_export=values["expired_export"])
    for months, amount in values["prices"].items():
        price = Price(edition=edition, months=months, currency=values["currency"], amount=amount,
                      setup_fee=values.get("setup_fee") or Decimal("0.00"))
        price.full_clean()
        price.save()
    if previous:
        previous.sellable = False
        previous.save(update_fields=["sellable"])
        PlatformSettings.objects.filter(trial=previous).update(trial=edition if edition.trial_days else None)
    audit(actor, None, "package.publish", edition.pk)
    return edition


@transaction.atomic
def start_trial(actor, business_id, edition):
    operator(actor)
    business = lock_business(business_id)
    if (not business.active or Account.objects.get(business=business).cancelled or not edition.sellable
            or not edition.trial_days or Coverage.objects.filter(business=business).exists()):
        raise ValidationError("This business is ineligible for a trial.")
    now = timezone.now()
    Coverage.objects.create(business=business, edition=edition, kind="trial", starts=now,
                            ends=now + timedelta(days=edition.trial_days))
    audit(actor, business, "trial.start", edition.pk)
    refresh(business, now)


@transaction.atomic
def issue(user, business_id, price_id, key, coupon_code=""):
    # Resolve the caller before locking an operator-selected or client-supplied key.
    owner(user, business_id)
    business = lock_business(business_id)
    owner(user, business_id)
    if Account.objects.get(business=business).cancelled:
        raise PermissionDenied
    return _issue(user, business, price_id, key, coupon_code)


def _issue(user, business, price_id, key, coupon_code=""):
    existing = Invoice.objects.filter(business=business, key=key).first()
    code = coupon_code.strip().upper()
    if existing:
        if (existing.price_id, existing.coupon_code) != (price_id, code):
            raise ValidationError("Renewal key was already used with different terms.")
        return existing
    price = get_object_or_404(Price.objects.select_related("edition"), pk=price_id, edition__sellable=True,
                              edition__published__lte=timezone.now())
    if Invoice.objects.filter(business=business, status="open").exists():
        raise ValidationError("An unpaid invoice already exists.")
    discount = Decimal("0.00")
    if code:
        coupon = Coupon.objects.filter(code=code, ends__gt=timezone.now()).first()
        if not coupon:
            raise ValidationError("Coupon is invalid or expired.")
        discount = (price.amount * coupon.percent / 100).quantize(Decimal(".01"), rounding=ROUND_HALF_UP)
    first = not Coverage.objects.filter(business=business, kind="paid").exists()
    fee = price.setup_fee if first else Decimal("0.00")
    subtotal = price.amount + fee
    if subtotal >= Decimal("1e12"):
        raise ValidationError("Invoice exceeds the billing limit.")
    total = subtotal - discount
    if total <= 0:
        raise ValidationError("Discount leaves no payable amount.")
    last = Coverage.objects.filter(business=business).select_related("edition").order_by("-starts", "-pk").first()
    kind, _ = compare(last.edition if last else None, price.edition)
    profile = BillingProfile.objects.filter(business=business).first() or BillingProfile()
    invoice = Invoice.objects.create(business=business, key=key, price=price, currency=price.currency,
                                     change_kind=kind, billing_address=profile.address,
                                     billed_to=profile.name or business.name, plan_label=str(price.edition), setup_fee=fee,
                                     subtotal=subtotal, discount=discount, total=total, coupon_code=code)
    audit(user, business, "invoice.issue", invoice.pk)
    return invoice


def methods():
    settings = PlatformSettings.objects.filter(pk=1).first() or PlatformSettings()
    options = {"bank": ("Bank transfer", settings.bank_instructions.strip()),
               "mobile": ("Mobile banking", settings.mobile_instructions.strip())}
    return {key: value for key, value in options.items() if value[1]}


def submit(user, business_id, invoice_id, reference, amount, currency, *, method="manual", evidence=None):
    owner(user, business_id)
    image = None
    if evidence:
        from apps.website.forms import png
        image = png(evidence, "proof")
    return _submit(user, business_id, invoice_id, reference, amount, currency, method, image)


@transaction.atomic
def _submit(user, business_id, invoice_id, reference, amount, currency, method, image):
    business = lock_business(business_id)
    owner(user, business_id)
    if Account.objects.get(business=business).cancelled:
        raise PermissionDenied
    invoice = get_object_or_404(Invoice, business=business, pk=invoice_id)
    if amount != invoice.total or currency != invoice.currency:
        raise ValidationError("Submit the exact outstanding invoice amount and currency.")
    reference = reference.strip().upper()
    if not reference or len(reference) > 100:
        raise ValidationError("A bank or payment reference is required.")
    digest = sha256(image).hexdigest() if image else ""
    payment = Payment.objects.filter(invoice=invoice, reference=reference).first()
    if payment:
        if (payment.method, payment.evidence_hash) != (method, digest):
            raise ValidationError("Reference already submitted with different details.")
        return payment
    if method != "manual" and method not in methods():
        raise ValidationError("Select an enabled payment method.")
    if invoice.payment_set.filter(status="pending").exists():
        raise ValidationError("A payment is already awaiting review.")
    if method != "manual" and Payment.objects.filter(status="verified", reference=reference).exists():
        raise ValidationError("Unable to accept this payment. Contact support.")
    if invoice.status != "open":
        raise ValidationError("This invoice is no longer open.")
    payment = Payment.objects.create(invoice=invoice, reference=reference, amount=amount,
                                     method=method, evidence=image, evidence_hash=digest,
                                     currency=currency, submitted_by=user)
    audit(user, business, "payment.submit", payment.pk)
    return payment


def add_months(start, months):
    local = timezone.localtime(start)
    index = local.month - 1 + months
    year, month = local.year + index // 12, index % 12 + 1
    return local.replace(year=year, month=month, day=min(local.day, calendar.monthrange(year, month)[1]))


@transaction.atomic
def void_invoice(user, business_id, pk):
    business = lock_business(business_id)
    owner(user, business_id)
    invoice = get_object_or_404(Invoice, business=business, pk=pk)
    if invoice.status == "void":
        return invoice
    if invoice.status != "open" or invoice.payment_set.filter(status="pending").exists():
        raise ValidationError("Only unpaid invoices without a pending receipt can be withdrawn.")
    invoice.status = "void"
    invoice.save(update_fields=["status"])
    audit(user, business, "invoice.void", invoice.pk)
    return invoice


@transaction.atomic
def review(actor, payment_id, approve, reason):
    operator(actor)
    business_id = get_object_or_404(Payment.objects.select_related("invoice"), pk=payment_id).invoice.business_id
    business = lock_business(business_id)
    payment = Payment.objects.select_related("invoice__price").get(pk=payment_id)
    invoice = payment.invoice
    if actor.pk == payment.submitted_by_id:
        raise PermissionDenied("A different operator must review this payment.")
    if payment.status == ("verified" if approve else "rejected"):
        return payment
    if payment.status != "pending" or invoice.status != "open":
        raise ValidationError("This payment is no longer reviewable.")
    now = timezone.now()
    if not reason.strip():
        raise ValidationError("Record the verification evidence or rejection reason.")
    if approve:
        if (payment.amount, payment.currency) != (invoice.total, invoice.currency):
            raise ValidationError("Payment does not match this invoice.")
        if payment.evidence_hash and sha256(bytes(payment.evidence or b"")).hexdigest() != payment.evidence_hash:
            raise ValidationError("The uploaded evidence does not match its recorded digest.")
        if not business.active or Account.objects.get(business=business).cancelled:
            raise ValidationError("Restore the business before settlement.")
        last = Coverage.objects.filter(business=business).order_by("-starts", "-pk").first()
        if last and last.kind == "legacy" and last.ends is None:
            last.ends = now
            last.save(update_fields=["ends"])
        start = max(now, last.ends) if last and last.ends else now
        invoice.coverage = Coverage.objects.create(business=business, edition_id=invoice.price.edition_id,
            kind="paid", starts=start, ends=add_months(start, invoice.price.months))
        invoice.status = "paid"
        invoice.save(update_fields=["status", "coverage"])
        account = Account.objects.get(business=business)
        if account.renewal_price_id and account.renewal_price_id != invoice.price_id:
            account.renewal_price = None
            account.save(update_fields=["renewal_price"])
            audit(actor, business, "renewal.schedule_cleared", invoice.pk)
        schedule_next(account, invoice.coverage)
    payment.status = "verified" if approve else "rejected"
    payment.reason, payment.reviewed_by, payment.reviewed_at = reason, actor, now
    try:
        with transaction.atomic():
            payment.save(update_fields=["status", "reason", "reviewed_by", "reviewed_at"])
    except IntegrityError as exc:
        raise ValidationError("This payment reference or proof has already been verified.") from exc
    if approve:
        Payment.objects.filter(invoice=invoice, status="pending").update(status="rejected", reviewed_by=actor,
            reviewed_at=now, reason="Invoice settled by another receipt.")
    audit(actor, business, "payment." + payment.status, payment.pk)
    refresh(business, now)
    return payment


@transaction.atomic
def business_status(actor, pk, action):
    operator(actor)
    business = lock_business(pk)
    account = Account.objects.get(business=business)
    if action not in ("activate", "suspend", "cancel"):
        raise ValidationError("Unknown business action.")
    account.cancelled = action == "cancel"
    if action == "cancel":
        account.renewal_price = None
        account.invoice_due = None
    account.save(update_fields=["cancelled", "renewal_price", "invoice_due"])
    business.active = action == "activate"
    business.save(update_fields=["active"])
    if account.cancelled:
        Invoice.objects.filter(business=business, status="open").update(status="void")
        Payment.objects.filter(invoice__business=business, status="pending").update(status="rejected",
            reviewed_by=actor, reviewed_at=timezone.now(), reason="Business cancelled.")
    audit(actor, business, "business." + action, pk)
    refresh(business)


def schedule_next(account, last):
    account.invoice_due = (last.ends - timedelta(days=account.renewal_lead_days)
                           if last and last.ends and account.renewal_price_id else None)
    account.save(update_fields=["invoice_due"])


@transaction.atomic
def recurring(user, business_id, price, lead_days):
    business = lock_business(business_id)
    owner(user, business_id)
    if Account.objects.get(business=business).cancelled:
        raise PermissionDenied
    if not 0 <= lead_days <= 28 or (price and not Price.objects.filter(
            pk=price.pk, edition__sellable=True, edition__published__lte=timezone.now()).exists()):
        raise ValidationError("Invalid renewal instruction.")
    last = Coverage.objects.filter(business=business).order_by("-starts", "-pk").first()
    if price and (not last or not last.ends):
        raise ValidationError("A dated trial or paid term is required.")
    account = Account.objects.get(business=business)
    account.renewal_price, account.renewal_lead_days = price, lead_days
    account.save(update_fields=["renewal_price", "renewal_lead_days"])
    schedule_next(account, last)
    audit(user, business, "renewal.schedule", price.pk if price else "disabled")


@transaction.atomic
def scheduled_invoice(business_id, at):
    business = lock_business(business_id)
    account = Account.objects.select_related("renewal_price__edition").get(business=business)
    if account.cancelled or not business.active or not account.invoice_due or account.invoice_due > at:
        return False
    price = account.renewal_price
    if price and price.edition.sellable and Invoice.objects.filter(business=business, status="open").exists():
        account.invoice_due = at + timedelta(days=1)
        account.save(update_fields=["invoice_due"])
        return False
    if price and price.edition.sellable and price.edition.published <= at:
        last = Coverage.objects.filter(business=business).order_by("-starts", "-pk").first()
        key = uuid5(NAMESPACE_URL, f"smarthisab:renew/{business.pk}/{last.pk}/{price.pk}")
        invoice = _issue(None, business, price.pk, key)
        if invoice.status == "void":
            audit(None, business, "renewal.withdrawn", invoice.pk)
    elif price and not price.edition.sellable:
        audit(None, business, "renewal.price_retired", price.pk)
    account.invoice_due = None
    account.save(update_fields=["invoice_due"])
    return True
