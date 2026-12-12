import pytest
from django.urls import reverse

from apps.authentication.models import User
from apps.subscriptions.models import Edition, Package, PlatformSettings
from apps.website.content import PAGES, SOLUTIONS

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("language", ["en", "bn"])
def test_public_pages(client, language):
    client.cookies["django_language"] = language
    urls = [reverse("public:" + name) for name in ("home", *PAGES)]
    urls.extend(reverse("public:industry", args=[row[0]]) for row in SOLUTIONS)
    for url in urls:
        response = client.get(url)
        assert response.status_code == 200
        assert f'lang="{language}"' in response.content.decode()
        assert b"/platform/" not in response.content
        assert b"no-store" in response["Cache-Control"].encode()
    assert client.get("/solutions/unknown/").status_code == 404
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
    assert b'aria-label="Platform"' in client.get("/platform/").content
