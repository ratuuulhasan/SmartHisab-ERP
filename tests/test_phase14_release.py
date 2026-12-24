from xml.etree import ElementTree

import pytest
from tests.mfa_fixtures import verified_session
from django.test import Client

from apps.authentication.models import User
from apps.subscriptions.models import Coverage
from apps.subscriptions.policy import policy
from apps.tenants.services import open_business
from apps.website.services import change
from tests.test_subscriptions import make_shop, select

pytestmark = pytest.mark.django_db


def test_discovery_and_canonical_origin(client, settings):
    settings.PUBLIC_ORIGIN = "https://primary.example"
    robots = client.get("/robots.txt")
    assert robots["Content-Type"].startswith("text/plain")
    assert b"Sitemap: https://primary.example/sitemap.xml" in robots.content
    response = client.get("/sitemap.xml")
    urls = [node.text for node in ElementTree.fromstring(response.content).iterfind(".//{*}loc")]
    assert len(urls) == len(set(urls))
    assert "https://primary.example/features/inventory/?lang=bn" in urls
    assert "https://primary.example/" in urls
    for url in urls:
        path = url.removeprefix(settings.PUBLIC_ORIGIN)
        page = client.get(path)
        assert page.status_code == 200 and "X-Robots-Tag" not in page
        assert f'rel="canonical" href="{url}"'.encode() in page.content
        assert b'property="og:description"' in page.content
        assert page["Content-Language"] == ("bn" if "?lang=bn" in path else "en")
    html = client.get("/?ref=private-code").content
    assert b"schema.org/WebSite" in html and b"private-code" not in html


def test_public_language_return_drops_tracking_and_old_language(client, settings):
    settings.PUBLIC_ORIGIN = "https://primary.example"
    home = client.get("/?lang=bn&ref=private-code")
    assert b'name="next" value="/"' in home.content
    assert b"private-code" not in home.content
    switched = client.post("/language/setlang/", {"language": "en", "next": "/"}, follow=True)
    assert switched["Content-Language"] == "en"
    help_page = client.get("/help/?lang=en&q=receipts%20%26%20tax&ref=private-code")
    assert b'name="next" value="/help/?q=receipts%20%26%20tax"' in help_page.content
    assert b"private-code" not in help_page.content
    paged = client.get("/help/?q=stock&page=2&lang=bn&ref=private-code")
    assert b'name="next" value="/help/?q=stock&amp;page=2"' in paged.content
    assert b"private-code" not in paged.content


def test_published_only_sitemap(client):
    admin, _, _, _ = make_shop()
    def edit(kind, action, version, **data):
        change(admin, "bn", kind, "local", action, dict(version=str(version), **data), {})
    edit("category", "save", 0, title="Category", position=1)
    edit("category", "publish", 1)
    edit("post", "save", 0, title="Article", body="Body", category="local", position=1,
         description="A & B", seo_title="Public title")
    assert b"blog/local/" not in client.get("/sitemap.xml").content
    edit("post", "publish", 1)
    assert b"blog/local/?lang=bn" in client.get("/sitemap.xml").content
    html = client.get("/blog/local/?lang=bn").content
    assert b'content="A &amp; B"' in html and b'content="Public title"' in html
    edit("post", "withdraw", 2)
    assert b"blog/local/" not in client.get("/sitemap.xml").content
    assert client.get("/blog/local/?lang=bn").status_code == 404


def test_private_default_and_csrf(client):
    admin, user, shop, _ = make_shop()
    for path in ("/demo/", "/signup/", "/signup/verify/", "/accounts/login/", "/platform/",
                 "/help/?q=secret", "/terms/", "/nonexistent/", "/api/v1/auth/me/"):
        assert "noindex" in client.get(path)["X-Robots-Tag"]
    select(client, user, shop)
    for path in ("/app/", f"/billing/{shop.pk}/", "/platform/analytics/"):
        assert "noindex" in client.get(path)["X-Robots-Tag"]
    forbidden = client.get("/platform/analytics/")
    assert forbidden.status_code == 403
    for response in (forbidden, client.get("/app/"), client.get(f"/billing/{shop.pk}/"),
                     client.get("/api/v1/auth/me/"), Client().get("/accounts/login/")):
        assert {"private", "no-store"} <= set(response["Cache-Control"].split(", "))
    strict = Client(enforce_csrf_checks=True)
    verified_session(strict, admin)
    assert "noindex" in strict.get("/platform/")["X-Robots-Tag"]
    assert strict.post("/platform/analytics/refund/", {}).status_code == 403


def test_production_member_cannot_bypass_public_verification(client, settings):
    settings.REQUIRE_VERIFIED_TRIAL = True
    make_shop()
    member = User.objects.create_user("member@example.invalid")
    assert client.get("/accounts/register/").url == "/signup/"
    assert b"Start free trial" not in client.get("/").content
    assert b"Choose a package" not in client.get("/trial/").content
    business = open_business(member, "Unverified", self_service=True)
    assert not Coverage.objects.filter(business=business).exists()
    assert policy(business).state == "pending" and not policy(business).permits("pos", "write")
