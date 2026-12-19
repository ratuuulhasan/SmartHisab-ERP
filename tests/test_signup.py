from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import re
from threading import Barrier

import pytest
from tests.mfa_fixtures import verified_session
from django.core import mail
from django.core.management import call_command
from django.db import connections
from django.test import Client
from django.utils import timezone

from apps.authentication.models import User
from apps.catalogue.models import Unit
from apps.industry.models import Settings
from apps.pos.models import Register
from apps.signup import services
from apps.signup.models import Application, Offer
from apps.subscriptions.models import Account, Coverage, Edition, Feature, Package, PlatformSettings
from apps.subscriptions.policy import policy
from apps.tenants.models import Branch, Business, Membership, Warehouse
from apps.trading.models import ControlAccount, Document
from apps.website.services import change

pytestmark = pytest.mark.django_db
PASSWORD = "An-example-Strong-key-2945!"


@pytest.fixture
def listing(settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.SIGNUP_VERIFY_PHONE = False
    admin = User.objects.create_superuser("operator@example.invalid", PASSWORD)
    plan = Edition.objects.create(package=Package.objects.create(name="Retail edition"), revision=1,
                                  trial_days=9, grace_days=2, features=Feature.values, limits={"branches": 1})
    for cycle, amount in [(1, "155.25"), (3, "395.00"), (12, "1300.00")]:
        plan.price_set.create(months=cycle, currency="BDT", amount=amount)
    change(admin, "en", "page", "terms", "save", {"title": "Terms", "body": "Test", "version": "0"}, {})
    change(admin, "en", "page", "terms", "publish", {"approved": "yes", "version": "1"}, {})
    return Offer.objects.create(edition=plan, visible=True, prefix="STORE")


def payload(listing):
    return {"owner": "Shop Keeper", "shop": "New business", "sector": "grocery",
            "phone": "01712345678", "email": "NEW@example.invalid", "accepted": "on",
            "terms_id": services.terms("en").pk, "offer": listing.pk}


def begin(client, listing):
    assert client.post("/signup/", payload(listing)).url == "/signup/verify/"
    assert not User.objects.filter(email="new@example.invalid").exists()
    code = re.search(r"Email code: (\d{8})", mail.outbox[-1].body)[1]
    return {"email_code": code, "password": PASSWORD, "confirm": PASSWORD}


def test_visibility_and_operator_control(client, listing):
    url = f"/platform/offers/{listing.edition_id}/"
    page = client.get("/pricing/").content
    assert all(p in page for p in [b"Retail edition", b"155.25", b"395.00", b"1300.00"])
    verified_session(client, User.objects.create_user("staff@example.invalid", is_staff=True))
    assert client.post(url).status_code == 403
    verified_session(client, User.objects.get(is_superuser=True))
    assert client.get("/platform/offers/").status_code == 200
    assert client.get(url).status_code == 200
    assert client.post(url, {"prefix": "NEW", "branch": "Shop", "warehouse": "Store"}).status_code == 302
    assert b"Retail edition" not in Client().get("/pricing/").content
    assert not Application.objects.exists()


def test_confirm_and_tenant_scope(client, listing, settings):
    settings.REQUIRE_VERIFIED_TRIAL = True
    data = begin(client, listing)
    row = Application.objects.get()
    assert row.phone == "+8801712345678" and data["email_code"] != row.email_digest
    assert not Business.objects.exists()
    assert Client().post("/signup/verify/", data).url == "/signup/"
    assert client.post("/signup/verify/", {**data, "password": "12345678", "confirm": "12345678"}).status_code == 200
    assert not Business.objects.exists()
    assert client.post("/signup/verify/", data).url == "/signup/complete/"
    assert client.post("/signup/verify/", data).url == "/signup/"
    row.refresh_from_db()
    shop = row.business
    assert row.verified and not row.email_digest and not row.phone_verified
    assert shop.owner.check_password(PASSWORD) and Membership.objects.get().user == shop.owner
    assert Warehouse.objects.get().branch == Branch.objects.get()
    assert Settings.objects.get().sector == "grocery"
    assert Register.objects.get().prefix == "STORE" and Unit.objects.count() == 3
    assert ControlAccount.objects.filter(name="Cash").exists() and not Document.objects.exists()
    assert Account.objects.get().state == "trial"
    term = Coverage.objects.get()
    assert term.edition == listing.edition and term.ends - term.starts == timedelta(days=9)
    assert policy(shop).permits("pos")
    assert client.login(email=shop.owner.email, password=PASSWORD)
    client.post("/business/new/", {"name": "More"})
    assert Coverage.objects.count() == 1
    assert services.complete(row.pk, data)
    assert Application.objects.count() == 1
    another = Client()
    assert another.post("/signup/", payload(listing)).status_code == 302
    code = re.search(r"Email code: (\d{8})", mail.outbox[-1].body)[1]
    assert another.post("/signup/verify/", {**data, "email_code": code}).status_code == 200
    assert Coverage.objects.count() == 1


@pytest.mark.parametrize("reason", ["expired", "retired", "hidden", "maintenance", "terms", "lockout"])
def test_recheck(client, listing, reason):
    data = begin(client, listing)
    if reason == "expired":
        Application.objects.update(expires=timezone.now()-timedelta(seconds=1))
    elif reason == "retired":
        Edition.objects.update(sellable=False)
    elif reason == "hidden":
        Offer.objects.update(visible=False)
    elif reason == "maintenance":
        PlatformSettings.objects.create(pk=1, maintenance=True)
    elif reason == "terms":
        change(User.objects.get(is_superuser=True), "en", "page", "terms", "withdraw", {"version": "2"}, {})
    else:
        bad = f"{(int(data['email_code']) + 1) % 10**8:08d}"
        for _ in range(5):
            client.post("/signup/verify/", {**data, "email_code": bad})
        assert Application.objects.get().attempts == 5
    client.post("/signup/verify/", data)
    assert not Business.objects.exists() and not Coverage.objects.exists()
    if reason == "expired":
        call_command("expire_signups")
        assert not Application.objects.exists()


def test_phone_delivery_and_validation(client, listing, settings, monkeypatch):
    settings.SIGNUP_VERIFY_PHONE = True
    settings.SIGNUP_SMS_ADAPTER = ""
    assert client.post("/signup/", payload(listing)).status_code == 200
    assert not Application.objects.exists()
    sent = []

    def sms(**kwargs):
        sent.append(kwargs)
        return True

    monkeypatch.setattr(services, "import_string", lambda _: sms)
    settings.SIGNUP_SMS_ADAPTER = "test.sender"
    data = begin(client, listing)
    assert client.post("/signup/verify/", data).status_code == 200
    assert not Business.objects.exists()
    code = sent[0]["body"].split()[2].rstrip(".")
    assert client.post("/signup/verify/", {**data, "phone_code": code}).status_code == 302
    assert Application.objects.get().phone_verified


def test_malformed_and_throttled(client, listing):
    data = payload(listing)
    assert Client(enforce_csrf_checks=True).post("/signup/", data).status_code == 403
    for override in ({"accepted": ""}, {"phone": "123"}, {"offer": "987654"}, {"terms_id": 99999}):
        assert client.post("/signup/", {**data, **override}).status_code == 200
    assert not Application.objects.exists()
    for _ in range(9):
        result = client.post("/signup/", {**data, "accepted": ""})
    assert result.status_code == 429


def test_atomic_rollback(client, listing, monkeypatch):
    data = begin(client, listing)

    def fail(*args):
        raise RuntimeError("fixture failure")

    monkeypatch.setattr(services, "initialize", fail)
    with pytest.raises(RuntimeError):
        services.complete(Application.objects.get().pk, data)
    assert not Business.objects.exists() and not Coverage.objects.exists()
    assert not User.objects.filter(email="new@example.invalid").exists()
    assert Application.objects.get().verified is None


@pytest.mark.django_db(transaction=True)
def test_concurrent_activation(client, listing):
    data = begin(client, listing)
    pk = Application.objects.get().pk
    start = Barrier(2)

    def submit():
        try:
            start.wait(timeout=10)
            return services.complete(pk, data)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _: submit(), range(2)))
    assert results == [True, True]
    assert Business.objects.count() == Membership.objects.count() == Coverage.objects.count() == 1
