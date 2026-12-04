import re

import pytest
from django.core import mail
from django.test import Client
from apps.authentication.models import User

pytestmark = pytest.mark.django_db


def test_registration_password_setup_login_logout(client, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    assert client.post("/accounts/register/", {"email": "Owner@example.com"}).status_code == 302
    link = re.search(r"https?://[^/]+(/\S+)", mail.outbox[0].body)[1]
    page = client.get(link)
    assert page.status_code == 302
    password = "This-is-a-unique-passphrase-456!"
    assert client.post(page.url, {"new_password1": password, "new_password2": password}).status_code == 302
    assert client.post("/accounts/login/", {"username": "OWNER@example.com", "password": password}).status_code == 302
    assert client.get("/api/v1/auth/me/").json()["email"] == "owner@example.com"
    assert client.post("/accounts/logout/").status_code == 302
    assert client.get("/api/v1/auth/me/").status_code == 403
    assert "expired" in client.get(link, follow=True).content.decode()


def test_unknown_reset_is_generic(client):
    assert client.post("/accounts/reset/", {"email": "unknown@example.com"}).url == "/accounts/reset/sent/"


def test_login_throttle(client):
    for _ in range(12):
        client.post("/accounts/login/", {"username": "x@example.com", "password": "bad"})
    assert client.post("/accounts/login/", {"username": "x@example.com", "password": "bad"}).status_code == 429


def test_api_login_and_switch_require_csrf():
    client = Client(enforce_csrf_checks=True)
    user = User.objects.create_user("api@example.com", "a-local-fixture-password")
    payload = {"email": user.email, "password": "a-local-fixture-password"}
    assert client.post("/api/v1/auth/login/", payload, content_type="application/json").status_code == 403
    client.get("/accounts/login/")
    assert client.post("/api/v1/auth/login/", payload, content_type="application/json",
                       HTTP_X_CSRFTOKEN=client.cookies["csrftoken"].value).status_code == 200
    assert client.post("/api/v1/businesses/switch/", {"business_id": 1}).status_code == 403
    assert client.get("/accounts/logout/").status_code == 405
