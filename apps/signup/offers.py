from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.utils import timezone

from apps.authentication.models import User
from apps.subscriptions.billing import operator
from apps.subscriptions.models import Edition, Feature, RESOURCES
from apps.subscriptions.policy import audit
from apps.website.models import Revision
from .models import Offer


def terms(language):
    return Revision.objects.filter(entry__kind="page", entry__slug="terms",
                                   entry__language=language, state="published").first()


def public_offers():
    return Offer.objects.filter(
        visible=True, edition__sellable=True, edition__published__lte=timezone.now(),
        edition__price__isnull=False,
    ).select_related("edition__package").prefetch_related("edition__price_set").distinct().order_by(
        "edition__package__name", "pk")


def can_start(edition):
    return (edition.sellable and edition.published <= timezone.now() and edition.trial_days > 0
            and {"branch", "warehouse"}.issubset(edition.features)
            and all(edition.limits.get(key, 1) >= 1 for key in ("users", "branches", "warehouses")))


def comparison():
    cards = []
    for offer in public_offers():
        edition = offer.edition
        cards.append({
            "offer": offer, "edition": edition, "eligible": can_start(edition),
            "prices": sorted(edition.price_set.all(), key=lambda p: (p.currency, p.months)),
            "features": [label for key, label in Feature.choices if key in edition.features
                         and (key != "integrations" or settings.ENABLE_PROVIDER_SIMULATIONS)],
            "limits": [("POS sales per term" if key == "usage_units" else key.replace("_", " ").capitalize(), edition.limits.get(key)) for key in RESOURCES],
        })
    return cards


@transaction.atomic
def configure(actor, edition_id, values):
    operator(actor)
    operator(User.objects.select_for_update().get(pk=actor.pk))
    edition = Edition.objects.select_for_update().get(pk=edition_id)
    if values["visible"] and (not edition.sellable or not edition.price_set.exists()
                              or edition.published > timezone.now()):
        raise ValidationError("Only available, priced editions may be listed.")
    offer, _ = Offer.objects.update_or_create(edition=edition, defaults=values)
    audit(actor, None, "offer.show" if offer.visible else "offer.hide", edition.pk)
