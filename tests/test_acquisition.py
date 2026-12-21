from datetime import timedelta
import re
from uuid import uuid4

import pytest
from tests.mfa_fixtures import verified_session
from django.core import mail
from django.core.management import call_command
from django.db import IntegrityError, transaction
from django.test import Client
from django.utils import timezone

from apps.authentication.models import User
from apps.signup.acquisition import metrics
from apps.signup.models import Application, DemoBusiness, DemoSale, Referral, SalesLead, SalesNote
from apps.subscriptions import billing
from apps.subscriptions.models import Account, Coverage, Payment, PlatformSettings
from apps.tenants.models import Business, Membership
from apps.trading.models import Document
from tests.test_signup import PASSWORD, listing, payload

pytestmark = pytest.mark.django_db
DEMO = "/demo/session/"
SALES = "/platform/sales/"


def start(client, sector="shoe-store"):
    assert client.post(DEMO, {"action": "start", "sector": sector}).status_code == 302
    return client.get("/demo/").context["store"]


def sell(store, **changes):
    return {**dict(action="sell", store=store.pk, version=store.version, item=0, quantity=2), **changes}


def inquiry(**changes):
    return {**dict(kind="quote", name="Owner", business_name="Private inquiry", email="new@example.invalid",
                   message="Please contact us", consent="on"), **changes}


def test_demo_session_isolation_and_reset(client, listing):
    other = Client()
    first = start(client)
    second = start(other, "electronics-store")
    assert not client.session.get("business") and not client.session.get("_auth_user_id")
    assert other.post(DEMO, sell(first)).status_code == 409
    assert client.post(DEMO, sell(first, quantity=11)).status_code == 400
    assert client.post(DEMO, sell(first, amount="0", business=777)).status_code == 302
    assert client.post(DEMO, sell(first)).status_code == 409
    assert DemoSale.objects.get().amount == 3600
    assert client.get("/demo/").context["products"][0]["left"] == 8
    assert other.get("/demo/").context["products"][0]["left"] == 10
    assert client.get("/app/").status_code == 302
    assert client.get("/platform/").status_code == 302
    assert client.post("/api/v1/subscriptions/renew/", {}).status_code in (401, 403)
    assert client.post(DEMO, sell(first, action="reset", version=1)).status_code == 302
    reset = client.get("/demo/").context["store"]
    assert reset.pk != first.pk and reset.expires == first.expires and not DemoSale.objects.exists()
    assert client.post(DEMO, sell(reset, action="end")).status_code == 302
    assert DemoBusiness.objects.get() == second
    for model in (Account, Business, Membership, Coverage, Payment, Document):
        assert not model.objects.exists()
    assert not mail.outbox


def test_expiry_cleanup_and_abuse(client):
    assert Client(enforce_csrf_checks=True).post(DEMO, {"action": "start"}).status_code == 403
    store = start(client)
    active = start(Client())
    DemoBusiness.objects.filter(pk=store.pk).update(expires=timezone.now() - timedelta(seconds=1))
    assert client.post(DEMO, sell(store)).status_code == 410
    assert b"Start demo" in client.get("/demo/").content
    call_command("expire_demos")
    assert DemoBusiness.objects.get() == active
    for _ in range(9):
        assert client.post(DEMO, {}).status_code == 410
    assert client.post(DEMO, {}).status_code == 429


def test_demo_denies_signed_in_and_maintenance(client):
    admin = User.objects.create_superuser("operator@example.invalid", PASSWORD)
    verified_session(client, admin)
    assert client.post(DEMO, {"action": "start", "sector": "wholesale"}).status_code == 403
    client.logout()
    PlatformSettings.objects.create(pk=1, maintenance=True)
    assert client.post(DEMO, {"action": "start", "sector": "wholesale"}).status_code == 403
    assert client.post("/contact/sales/", inquiry()).status_code == 503
    assert not DemoBusiness.objects.exists() and not SalesLead.objects.exists()


def test_inquiry_consent_status_and_operator_guard(client):
    url = "/contact/sales/"
    assert client.post(url, inquiry(consent="")).status_code == 200
    assert client.post(url, inquiry(message="<script>")).status_code == 200
    assert not SalesLead.objects.exists()
    assert client.post(url, inquiry(referral="none", campaign="spring")).status_code == 302
    confirmation = client.get(url)
    assert confirmation.context["sent"] and b'href="/signup/"' not in confirmation.content
    lead = SalesLead.objects.get()
    assert not lead.referral and not lead.campaign and "sales_inquiry" not in client.session
    detail = f"{SALES}leads/{lead.pk}/"
    assert b"Private inquiry" not in client.get(url).content
    verified_session(client, User.objects.create_user("staff@example.invalid", is_staff=True))
    for path in (SALES, detail):
        assert client.get(path).status_code == client.post(path, {}).status_code == 403
    verified_session(client, User.objects.create_superuser("admin@example.invalid", PASSWORD))
    data = {"status": "qualified", "note": "Follow up tomorrow", "version": "0"}
    assert client.post(detail, data).status_code == 302
    assert client.post(detail, data).status_code == 200
    assert SalesNote.objects.count() == 1 and SalesLead.objects.get().status == "qualified"
    assert b"Private inquiry" in client.get(SALES + "?status=qualified").content
    assert b"Private inquiry" not in client.get(SALES + "?status=new").content
    with pytest.raises(IntegrityError), transaction.atomic():
        SalesLead.objects.update(campaign="injected")


def test_verified_conversion_and_renewal_deduplication(client, listing):
    admin = User.objects.get(is_superuser=True)
    ops = Client()
    verified_session(ops, admin)
    assert ops.post(SALES, {"code": "partner", "label": "Channel"}).status_code == 302
    code = Referral.objects.get()
    assert code.code == "PARTNER"
    tracking = {"tracking_consent": "on", "campaign": "spring", "referral": "partner"}
    assert client.post("/demo/request/", inquiry(**tracking)).status_code == 302
    assert b'href="/signup/"' in client.get("/contact/sales/").content
    assert client.get("/signup/").context["form"]["referral"].value() == "PARTNER"
    assert client.post("/signup/", {**payload(listing), **tracking}).status_code == 302
    row = Application.objects.get()
    assert row.lead == SalesLead.objects.get() and row.referral == code
    assert metrics(admin)[0]["trials"] == 0
    verification = re.search(r"Email code: (\d{8})", mail.outbox[-1].body)[1]
    assert client.post("/signup/verify/", dict(email_code=verification, password=PASSWORD, confirm=PASSWORD)).status_code == 302
    row.refresh_from_db()
    shop = row.business
    assert metrics(admin)[0]["trials"] == 1
    for n in range(2):
        inv = billing.issue(shop.owner, shop.pk, listing.edition.price_set.first().pk, uuid4())
        proof = billing.submit(shop.owner, shop.pk, inv.pk, f"PAY-{n}", inv.total, inv.currency)
        assert metrics(admin)[0]["paid"] == n
        billing.review(admin, proof.pk, True, "Confirmed")
    totals, groups = metrics(admin)
    assert totals == {"paid": 1, "trials": 1, "rate": 100}
    assert list(groups) == [{"referral__code": "PARTNER", "campaign": "spring", "trials": 1, "paid": 1}]
    assert b"Converted to paid" in ops.get(f"{SALES}leads/{row.lead_id}/").content
    assert ops.post(f"{SALES}codes/{code.pk}/disable/").status_code == 302
    assert Client().post("/contact/sales/", inquiry(**tracking)).status_code == 200
    assert SalesLead.objects.count() == 1 and metrics(admin)[0]["paid"] == 1


def test_no_cross_session_lead_link(client, listing):
    assert client.post("/contact/sales/", inquiry(tracking_consent="on")).status_code == 302
    other = Client()
    assert other.post("/signup/", {**payload(listing), "tracking_consent": "on",
                                  "lead_session": str(SalesLead.objects.get().pk)}).status_code == 302
    assert not Application.objects.get().lead_id
    response = client.post("/signup/", {**payload(listing), "referral": "unknown", "campaign": "x"})
    assert response.status_code == 302 and Application.objects.count() == 2
    assert not Application.objects.filter(lead__isnull=False).exists()
    assert not Application.objects.filter(campaign="x").exists()


def test_shoe_demo_sell_out_and_end(client, listing):
    store = start(client)
    before = Business.objects.count(), Document.objects.count()
    client.post("/language/setlang/", {"language": "bn", "next": "/demo/"})
    html = client.get("/demo/").content.decode()
    assert 'aria-describedby="demo-item-0"' in html
    assert 'aria-label="ডেমো বিক্রি · স্নিকার · ৪০"' in html
    assert 'aria-label="ডেমো বিক্রি · স্যান্ডেল · ৩৯"' in html
    assert client.post(DEMO, sell(store, quantity=10)).status_code == 302
    response = client.get("/demo/")
    assert "স্টক শেষ" in response.content.decode()
    assert response.context["total"] == 18000
    assert [item["left"] for item in response.context["products"]] == [0, 10]
    store.refresh_from_db()
    assert client.post(DEMO, sell(store, quantity=1)).status_code == 400
    assert client.post(DEMO, {"action": "end", "store": store.pk, "version": store.version}).status_code == 302
    assert not DemoBusiness.objects.filter(pk=store.pk).exists()
    assert before == (Business.objects.count(), Document.objects.count())
