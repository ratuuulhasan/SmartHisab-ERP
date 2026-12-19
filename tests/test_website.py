from datetime import timedelta

import pytest
import pyotp
from django.urls import reverse
from django.utils.html import escape
from django.utils import timezone

from apps.authentication.models import User
from apps.subscriptions.models import Coverage, Edition, Package, PlatformSettings
from apps.subscriptions.policy import policy
from apps.tenants.services import open_business
from apps.website.content import FEATURES, PAGES, RELATED, SOLUTIONS

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("language", ["en", "bn"])
def test_public_pages(client, language):
    client.cookies["django_language"] = language
    urls = [reverse("public:" + name) for name in ("home", *PAGES)]
    urls.extend(reverse("public:industry", args=[row[0]]) for row in SOLUTIONS)
    urls.extend(reverse("public:feature", args=[row[0]]) for row in FEATURES)
    for url in urls:
        response = client.get(url)
        assert response.status_code == 200
        assert f'lang="{language}"' in response.content.decode()
        assert b"/platform/" not in response.content
        assert b"no-store" in response["Cache-Control"].encode()
    assert client.get("/solutions/unknown/").status_code == 404
    assert client.get("/features/unknown/").status_code == 404
    assert client.post("/").status_code == 405


def test_public_trial_and_escaped_brand(client):
    assert b"Start free trial" not in client.get("/").content
    plan = Edition.objects.create(package=Package.objects.create(name="Internal"),
                                  revision=1, trial_days=11)
    settings = PlatformSettings.objects.create(pk=1, name="<script>alert(1)</script>",
                                              color="red;x:y", trial=plan)
    html = client.get("/").content
    assert b"Start free trial" in html and b"11 days on trial" in client.get("/trial/").content
    assert b"<script>alert" not in html and b"red;x:y" not in html
    assert b"Internal" not in html
    settings.maintenance = True
    settings.save()
    assert b"Start free trial" not in client.get("/").content


def test_entry_points(client):
    assert client.get("/app/").url == "/accounts/login/?next=/app/"
    assert client.get("/platform/").status_code == 302
    user = User.objects.create_user("buyer@example.invalid", "Sample-only-446")
    response = client.post("/accounts/login/", {"username": user.email, "password": "Sample-only-446"})
    assert response.url == reverse("workspace:home") == "/app/"
    assert b"Choose a business" in client.get("/app/").content
    assert b"Choose a business" not in client.get("/").content
    assert client.get(reverse("platform:dashboard")).status_code == 403
    user.is_staff = user.is_superuser = True
    user.save()
    assert client.get("/platform/").url == "/accounts/login/"
    response = client.post("/accounts/login/", {"username": user.email, "password": "Sample-only-446"})
    assert response.url == "/accounts/mfa/verify/"
    setup = client.get(response.url)
    assert client.post(response.url, {"code": pyotp.TOTP(setup.context["secret"]).now()}).context["codes"]
    assert b'aria-label="Platform"' in client.get("/platform/").content


@pytest.mark.parametrize("language", ["en", "bn"])
def test_guide_navigation(client, language):
    client.cookies["django_language"] = language
    listing = client.get("/features/").content.decode()
    for slug, english, bangla, *_ in FEATURES:
        url = reverse("public:feature", args=[slug])
        assert url in listing
        detail = client.get(url).content.decode()
        assert f'<h1>{escape(bangla if language == "bn" else english)}</h1>' in detail
        assert detail.count("<li>") == 3
    for slug, *_ in SOLUTIONS:
        url = reverse("public:industry", args=[slug])
        for headers in ({}, {"HX-Request": "true"}):
            page = client.get(url, headers=headers).content.decode()
            for feature in RELATED[slug]:
                assert reverse("public:feature", args=[feature]) in page


@pytest.mark.parametrize("state", ["withdrawn", "future", "eligible"])
def test_trial_policy_matches_public_offer(client, state):
    owner = User.objects.create_user("shop@example.invalid")
    edition = Edition.objects.create(
        package=Package.objects.create(name="Private edition"), revision=1, trial_days=10,
        sellable=state != "withdrawn", features=["catalogue"],
        published=timezone.now() + timedelta(days=1 if state == "future" else -1),
    )
    PlatformSettings.objects.create(pk=1, trial=edition)
    eligible = state == "eligible"
    assert (b"Start free trial" in client.get("/").content) == eligible
    shop = open_business(owner, "Confidential retailer")
    assert Coverage.objects.filter(business=shop).exists() == eligible
    assert policy(shop).permits("catalogue") == eligible
    client.force_login(owner)
    client.post("/switch/business/", {"id": shop.pk})
    if state == "eligible":
        edition.sellable = False
        edition.save()
        assert policy(shop).permits("catalogue")
    other = open_business(User.objects.create_user("other@example.invalid"), "Hidden merchant")
    for route in ("/", "/features/point-of-sale/", "/solutions/wholesale/"):
        html = client.get(route, {"business": other.pk}).content
        assert all(token not in html for token in (
            b"Hidden merchant", b"Confidential retailer", b"Private edition", b"shop@example.invalid"
        ))
    assert client.session["business"] == shop.pk
    assert client.get(f"/catalogue/{other.pk}/").status_code in (403, 404)
    assert not policy(shop).permits("pos")
