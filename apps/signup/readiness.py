"""Bind production registration to the precise reviewed public content and plans."""
import hashlib
import json
import re

from django.conf import settings
from django.core.serializers.json import DjangoJSONEncoder
from django.core.validators import validate_email
from django.core.exceptions import ValidationError

from apps.website.catalog import LEGAL
from apps.website.models import Revision
from .offers import public_offers, can_start


def fingerprint():
    pages = list(Revision.objects.filter(
        state="published", entry__kind="page", entry__slug__in=LEGAL | {"contact"}
    ).order_by("entry__language", "entry__slug").values("id", "entry__language", "entry__slug", "data"))
    indexed = {(p["entry__language"], p["entry__slug"]): p["data"] for p in pages}
    for language, _ in settings.LANGUAGES:
        for slug in LEGAL | {"contact"}:
            body = indexed.get((language, slug), {}).get("body", "").strip()
            if not body:
                raise ValidationError(f"Publish {language} {slug} with reviewed text.")
            if slug == "contact":
                candidates = re.findall(r"[\w.+-]+@[\w.-]+", body)
                for address in candidates:
                    try:
                        validate_email(address.rstrip("."))
                    except ValidationError:
                        continue
                    break
                else:
                    raise ValidationError(f"Publish a support email in {language} contact.")
    plans = []
    for offer in public_offers():
        edition = offer.edition
        prices = sorted((p.pk, p.currency, p.months, p.amount, p.setup_fee)
                        for p in edition.price_set.all())
        plans.append([offer.pk, offer.branch, offer.warehouse, offer.prefix, edition.pk,
                      edition.package.name, edition.revision, edition.features, edition.limits,
                      edition.grace_days, edition.trial_days, edition.expired_read,
                      edition.expired_export, prices, can_start(edition)])
    if not any(plan[-1] for plan in plans):
        raise ValidationError("Publish an eligible priced trial offer.")
    raw = json.dumps([pages, plans], cls=DjangoJSONEncoder, sort_keys=True)
    return hashlib.sha256(raw.encode()).hexdigest()


def approved():
    if not settings.REQUIRE_ENROLLMENT_APPROVAL:
        return True
    try:
        return bool(settings.ENROLLMENT_APPROVAL) and fingerprint() == settings.ENROLLMENT_APPROVAL
    except ValidationError:
        return False
