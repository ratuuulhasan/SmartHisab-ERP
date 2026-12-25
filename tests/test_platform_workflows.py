from datetime import timedelta
from decimal import Decimal
from uuid import uuid4

import pytest
from tests.mfa_fixtures import verified_session
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction
from django.urls import reverse
from django.utils import timezone

from apps.authentication.models import User
from apps.subscriptions import billing
from apps.subscriptions.models import (Account, Announcement, Edition, Event, Feature, Invoice,
    MeterEvent, Payment, PlatformSettings, SupportGrant, Ticket)
from apps.tenants.models import Business
from apps.tenants.services import open_business

pytestmark = pytest.mark.django_db


def test_operator_and_owner_portal_journey(client):
    operator = User.objects.create_superuser("ops@example.org", "test-fixture")
    owner = User.objects.create_user("owner@example.org")
    verified_session(client, operator)
    plan = {"name": "Retail", "features": Feature.values, "currency": "BDT", "trial_days": 3,
            "grace_days": 1, "price_1": "111.25", "branches": 1, "expired_read": "on"}
    assert client.post("/platform/configure/plan/", plan).status_code == 302
    edition = Edition.objects.get()
    assert client.post("/platform/configure/settings/", {"trial": edition.pk, "name": "Hisab",
        "color": "#a51030", "bank_instructions": "Test bank"}).status_code == 302
    assert client.post("/platform/configure/business/", {"owner_email": owner.email, "name": "Retailer"}).status_code == 302
    business = Business.objects.get()
    assert Account.objects.get().state == "trial"
    assert client.post("/platform/configure/announcement/", {"title": "December hours", "body": "Support is open."}).status_code == 302
    price = edition.price_set.get()
    assert client.post("/platform/configure/coupon/", {"code": "five", "percent": 5, "ends": "2100-01-01 12:00"}).status_code == 302
    assert client.post("/platform/configure/plan/", {**plan, "price_1": "200"}).status_code == 302
    price.refresh_from_db()
    assert price.amount == Decimal("111.25") and not price.edition.sellable
    new_price = Edition.objects.get(revision=2).price_set.get()
    client.force_login(owner)
    client.post("/switch/business/", {"id": business.pk})
    home = client.get("/app/")
    assert b"December hours" in home.content and b"Hisab" in home.content
    base = f"/billing/{business.pk}/"
    assert client.post(base+"renew/", {"key": uuid4(), "price": new_price.pk, "coupon": "FIVE"}).status_code == 302
    inv = Invoice.objects.get()
    assert inv.total == 190 and inv.discount == 10
    assert client.post(base+f"receipt/{inv.pk}/", {"method": "bank", "reference": "bank-123",
        "amount": "190", "currency": "BDT"}).status_code == 302
    proof = Payment.objects.get()
    assert proof.method == "bank"
    assert client.post(base+f"withdraw/{inv.pk}/", {"confirm": "on"}).status_code == 200
    verified_session(client, operator)
    assert client.post(f"/platform/verify/{proof.pk}/", {"decision": "approve", "reason": "Statement 123"}).status_code == 302
    assert b"190" in client.get("/platform/").content
    assert Invoice.objects.get().status == "paid"
    client.post("/platform/configure/settings/", {"name": "Hisab", "color": "#a51030", "maintenance": "on"})
    client.force_login(owner)
    client.post("/switch/business/", {"id": business.pk})
    assert client.post("/manage/branch/", {"name": "Paused", "business": business.pk, "branch": ""}).status_code == 403
    assert client.get(base).status_code == 200
    settings_url = "/platform/configure/settings/"
    values = {"name": "Hisab", "color": "#a51030"}
    assert client.post(settings_url, values).status_code == 403
    assert PlatformSettings.objects.get(pk=1).maintenance
    verified_session(client, operator)
    assert client.post(settings_url, values).status_code == 302
    assert not PlatformSettings.objects.get(pk=1).maintenance


@pytest.mark.parametrize("paused", [False, True])
def test_support_scope_grant_expiry_and_revocation(client, configured_trial, paused):
    owner = User.objects.create_user("owner@example.org")
    staff = User.objects.create_user("support@example.org", is_staff=True)
    outsider = User.objects.create_user("stranger@example.org")
    operator = User.objects.create_superuser("ops@example.org", "fixture-only")
    shop = open_business(owner, "Merchant")
    other = open_business(outsider, "Other")
    PlatformSettings.objects.update(maintenance=paused)
    base = f"/billing/{shop.pk}/"
    client.force_login(owner)
    client.post("/switch/business/", {"id": shop.pk})
    client.post(base+"ticket/", {"subject": "Help with renewal", "body": "Please review"})
    ticket = Ticket.objects.get()
    assert client.post(base+"grant/", {"staff_email": staff.email, "hours": 1, "purpose": "Review counts"}).status_code == 302
    grant = SupportGrant.objects.get()
    summary = reverse("support-summary", args=[grant.pk])
    client.force_login(outsider)
    client.post("/switch/business/", {"id": other.pk})
    assert client.get(summary).status_code == 404
    assert client.get(base).status_code == 403
    assert client.get(f"/billing/{other.pk}/tickets/{ticket.pk}/").status_code == 404
    verified_session(client, staff)
    assert client.get("/platform/").status_code == 403
    assert client.get(summary).status_code == 200
    assert Event.objects.filter(actor=staff, action="support.read_summary", business=shop).count() == 1
    verified_session(client, operator)
    assert client.post(f"/platform/ticket/{ticket.pk}/", {"body": "Verified the request"}).status_code == 302
    assert ticket.reply_set.count() == 2
    client.force_login(owner)
    client.post("/switch/business/", {"id": shop.pk})
    assert client.post(base+f"tickets/{ticket.pk}/", {"close": "1"}).status_code == 302
    assert client.post(base+f"revoke/{grant.pk}/").status_code == 302
    verified_session(client, staff)
    assert client.get(summary).status_code == 404
    SupportGrant.objects.filter(pk=grant.pk).update(revoked=False, ends=timezone.now()-timedelta(seconds=1))
    assert client.get(summary).status_code == 404


def test_withdraw_before_payment_allows_another_quote(client, configured_trial):
    user = User.objects.create_user("owner@example.org")
    shop = open_business(user, "Merchant")
    price = configured_trial.price_set.create(months=1, amount=Decimal("70"), currency="BDT")
    inv = billing.issue(user, shop.pk, price.pk, uuid4())
    billing.void_invoice(user, shop.pk, inv.pk)
    assert billing.issue(user, shop.pk, price.pk, uuid4()).pk != inv.pk
    with pytest.raises(ValidationError):
        billing.submit(user, shop.pk, inv.pk, "void", inv.total, inv.currency)


def test_legacy_conversion_starts_at_verification(configured_trial):
    user = User.objects.create_user("legacy@example.org")
    admin = User.objects.create_superuser("verify@example.org", "fixture-only")
    shop = open_business(user, "Prior workspace")
    legacy = shop.coverage_set.get()
    legacy.kind, legacy.ends = "legacy", None
    legacy.save(update_fields=["kind", "ends"])
    price = configured_trial.price_set.create(months=1, amount=Decimal("25"), currency="BDT")
    inv = billing.issue(user, shop.pk, price.pk, uuid4())
    proof = billing.submit(user, shop.pk, inv.pk, "first-payment", inv.total, inv.currency)
    billing.review(admin, proof.pk, True, "First paid term")
    inv.refresh_from_db()
    legacy.refresh_from_db()
    assert legacy.ends == inv.coverage.starts and legacy.ends < inv.coverage.ends


def test_contract_history_and_cross_business_coverage(configured_trial):
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL ownership and history constraints")
    user = User.objects.create_user("owner@example.org")
    shop, other = [open_business(user, name) for name in ("One", "Two")]
    price = configured_trial.price_set.create(months=1, amount=Decimal("50"), currency="BDT")
    inv = billing.issue(user, shop.pk, price.pk, uuid4())
    foreign = other.coverage_set.get()
    for action in [
        lambda: Invoice.objects.filter(pk=inv.pk).update(status="paid", coverage=foreign),
        lambda: configured_trial.price_set.update(amount=55),
        lambda: Edition.objects.filter(pk=configured_trial.pk).update(features=[]),
        lambda: MeterEvent.objects.create(business=shop, coverage=foreign, resource="usage_units", delta=1, key=uuid4()),
    ]:
        with pytest.raises(IntegrityError), transaction.atomic():
            action()
    proof = billing.submit(user, shop.pk, inv.pk, "paid", inv.total, inv.currency)
    admin = User.objects.create_superuser("reviewer@example.org", "fixture-only")
    billing.review(admin, proof.pk, True, "Statement checked")
    with pytest.raises(IntegrityError), transaction.atomic():
        Payment.objects.filter(pk=proof.pk).delete()
