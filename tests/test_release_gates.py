import base64
import hashlib
from io import StringIO

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.http import Http404

from apps.authentication.models import User
from apps.catalogue.models import ProductImage
from apps.integrations import services
from apps.integrations.models import Job
from apps.signup.models import Application
from apps.subscriptions.models import Account, Event
from apps.subscriptions.portability import FIELDS
from apps.tenants.models import Business
from apps.tenants.services import open_business
from apps.website.catalog import LEGAL
from apps.website.services import change
from tests.test_integrations import setup
from tests.test_pos import context
from tests.test_reporting import login
from tests.test_signup import begin, listing, payload
from tests.test_trading import shop, command, line

pytestmark = pytest.mark.django_db


def test_enrollment_review_pins_offers_and_localized_pages(client, listing, settings):
    settings.REQUIRE_ENROLLMENT_APPROVAL = True
    assert b"Retail edition" not in client.get("/pricing/").content
    client.post("/signup/", payload(listing))
    assert not Application.objects.exists()
    with pytest.raises(CommandError):
        call_command("enrollment_review")
    admin = User.objects.get(is_superuser=True)
    for lang in ("en", "bn"):
        for slug in sorted(LEGAL | {"contact"}):
            if lang == "en" and slug == "terms":
                continue
            change(admin, lang, "page", slug, "save", {"title": slug, "body": "Help help@example.invalid",
                                                        "version": "0"}, {})
            change(admin, lang, "page", slug, "publish", {"approved":"yes","version":"1"}, {})
    settings.ENROLLMENT_APPROVAL = call_command("enrollment_review", stdout=StringIO())
    assert b"Retail edition" in client.get("/pricing/").content
    confirmation = begin(client, listing)
    listing.prefix = "REVISED"
    listing.save()
    assert b"Retail edition" not in client.get("/pricing/").content
    client.post("/signup/verify/", confirmation)
    assert not Business.objects.exists()


def test_portable_data_is_scoped_and_media_matches(client, shop):
    _, business, _, warehouse, _, items = shop
    first = items[0]
    command(shop, "opening", warehouse=warehouse.pk, lines=[line(first, 3, 4)])
    media = b"synthetic private fixture"
    ProductImage.objects.create(business=business, product=first.product, jpeg=media, alt="main")
    other = User.objects.create_user("unrelated@example.invalid")
    foreign = open_business(other, "Hidden company")
    login(client, shop)
    url = f"/billing/{business.pk}/export/"
    response = client.get(url)
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert b"Hidden company" not in response.content and b"unrelated@" not in response.content
    data = response.json()["tables"]
    assert set(data) == set(FIELDS)
    assert len(data["tenants.Business"]) == 1
    assert data["trading.Movement"][0]["value"] == "12.00"
    assert data["trading.JournalTransfer"][0]["amount"] == "12.00"
    image = data["catalogue.ProductImage"][0]["jpeg"]
    assert base64.b64decode(image["base64"]) == media
    assert image["sha256"] == hashlib.sha256(media).hexdigest()
    assert "key" not in data["trading.Document"][0] and "authentication.User" not in data
    assert client.get(f"/billing/{foreign.pk}/export/").status_code == 403
    Account.objects.filter(business=business).update(cancelled=True)
    assert client.get(url).status_code == 403
    assert Event.objects.filter(business=business, action="workspace.export").count() == 1


def test_mock_integrations_disabled_for_production(shop, settings, client):
    _, connection = setup(shop, "woo")
    job = Job.objects.create(connection=connection, actor=shop[0], key="disabled", operation="order", payload={})
    settings.ENABLE_PROVIDER_SIMULATIONS = False
    login(client, shop)
    url = f"/integrations/{shop[1].pk}/{shop[2].pk}/"
    page = client.get(url)
    assert page.status_code == 200 and b"messaging" in page.content
    assert b"shipment" not in page.content and b"courier" not in page.content
    assert b"WooCommerce" not in page.content and b'value="woo"' not in page.content
    for provider in ("woo", "payment", "courier"):
        with pytest.raises(Http404):
            services.connect(services.scope(*context(shop)), provider)
    assert not services.run_one()
    job.refresh_from_db()
    assert job.state == "pending" and job.attempts == 0


def test_first_release_offers_hide_simulations(client, listing, settings):
    from apps.signup.offers import comparison
    from apps.subscriptions.models import Feature

    settings.ENABLE_PROVIDER_SIMULATIONS = False
    cards = comparison()
    assert cards and "integrations" in cards[0]["edition"].features
    assert dict(Feature.choices)["integrations"] not in cards[0]["features"]
    for language in ("bn", "en"):
        response = client.get("/pricing/", HTTP_ACCEPT_LANGUAGE=language)
        assert response.status_code == 200 and b"Retail edition" in response.content
        text = response.content.decode().casefold()
        for claim in ("woocommerce", "courier", "কুরিয়ার", "কুরিয়ার"):
            assert claim not in text
