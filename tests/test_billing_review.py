"""F02 manual-only release checks. No real settlements or customer data."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal as D
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.core.management import call_command
from django.db import connection, connections
from django.utils import timezone

from apps.subscriptions import analytics, billing
from apps.subscriptions.models import Account, Coverage, Event, Invoice, Payment
from apps.subscriptions.policy import policy
from apps.tenants.services import open_business
from apps.trading.models import JournalTransfer
from tests.mfa_fixtures import verified_session
from tests.test_manual_checkout import checkout
from tests.test_subscriptions import select

pytestmark = pytest.mark.django_db


@pytest.fixture(autouse=True)
def manual_only(settings):
    settings.ENABLE_PROVIDER_SIMULATIONS = False
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")


def test_manual_statement_to_expiry(client, monkeypatch):
    admin, owner, shop, first = checkout()
    trial = Coverage.objects.get(business=shop)
    assert first.setup_fee == 15 and first.total == D("104.95")
    root = f"/billing/{shop.pk}/"
    receipt = root + f"documents/{first.pk}/receipt/"

    def statement():
        return dict(analytics.report(admin)["totals"])["BDT"]

    def review(payment, decision, reason):
        verified_session(client, admin)
        for _ in range(2):
            response = client.post(f"/platform/verify/{payment.pk}/", {"decision": decision, "reason": reason})
            assert response.status_code == 302
        select(client, owner, shop)

    def advance(instant, state):
        monkeypatch.setattr(timezone, "now", lambda: instant)
        assert policy(shop).state == state
        for _ in range(2):
            call_command("schedule_subscription_expiry", verbosity=0)
        assert Account.objects.get(business=shop).state == state

    select(client, owner, shop)
    url = root + f"receipt/{first.pk}/"
    data = dict(method="bank", reference="UNMATCHED", amount="104.95", currency="BDT")
    for changed in ({"amount": "104.94"}, {"amount": "104.96"}, {"currency": "USD"}):
        assert client.post(url, {**data, **changed}).status_code == 200
        assert not Payment.objects.exists()
    assert client.post(url, data).status_code == 302
    rejected = Payment.objects.get()
    review(rejected, "reject", "No statement match")
    assert client.get(receipt).status_code == 404
    assert statement()["outstanding"] == D("104.95") and statement()["gross"] == 0
    assert not Coverage.objects.filter(kind="paid").exists()
    assert Event.objects.filter(action="payment.rejected").count() == 1

    for ref in (" mobile-1 ", "MOBILE-1"):
        assert client.post(url, {**data, "method": "mobile", "reference": ref}).status_code == 302
    paid = Payment.objects.get(status="pending")
    assert client.get(receipt).status_code == 404
    review(paid, "approve", "Internal match A")
    first.refresh_from_db()
    assert first.status == "paid" and first.coverage.starts == trial.ends
    assert policy(shop).state == "trial" and statement()["mrr"] == 0
    assert statement()["gross"] == D("104.95")
    response = client.get(receipt)
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert b"MOBILE-1" in response.content and b"Internal match A" not in response.content

    advance(trial.ends, "paid")
    assert statement()["mrr"] == D("89.95") and statement()["arr"] == D("1079.40")
    renewal = billing.issue(owner, shop.pk, first.price_id, uuid4())
    assert renewal.setup_fee == 0 and renewal.total == D("99.95")
    assert statement()["outstanding"] == D("99.95")
    bank = billing.submit(owner, shop.pk, renewal.pk, "bank-2", D("99.95"), "BDT", method="bank")
    review(bank, "approve", "Internal match B")
    renewal.refresh_from_db()
    assert renewal.coverage.starts == first.coverage.ends
    assert policy(shop).term.pk == first.coverage_id
    assert statement()["mrr"] == D("89.95")
    assert b"BANK-2" in client.get(root + f"documents/{renewal.pk}/receipt/").content
    for _ in range(2):
        analytics.record_refund(admin, paid.pk, "refund-1", D("5.00"), True)
    report = analytics.report(admin)
    assert (report["active"], report["new"], report["renewals"], report["failed"]) == (1, 1, 1, 1)
    totals = dict(report["totals"])["BDT"]
    assert (totals["gross"], totals["refunds"], totals["net"], totals["outstanding"]) == (
        D("204.90"), D("5.00"), D("199.90"), 0)
    assert dict(report["segments"])["Plan", "Merchants", "BDT"]["net"] == D("199.90")
    assert not JournalTransfer.objects.exists()

    advance(first.coverage.ends, "paid")
    assert statement()["mrr"] == D("99.95") and statement()["arr"] == D("1199.40")
    advance(renewal.coverage.ends, "grace")
    assert policy(shop).permits("pos", "write")
    advance(renewal.coverage.ends + timedelta(days=2), "expired")
    assert policy(shop).permits(mode="read") and not policy(shop).permits(mode="export")
    assert not policy(shop).permits("pos", "write")
    assert Event.objects.filter(action="subscription.transition", detail="grace -> expired").count() == 1
    assert Event.objects.filter(action="payment.verified").count() == 2
    assert Invoice.objects.filter(status="paid").count() == Coverage.objects.filter(kind="paid").count() == 2
    assert Payment.objects.count() == 3


@pytest.mark.django_db(transaction=True)
def test_competing_statement_reference_rolls_back_loser():
    admin, owner, shop, first = checkout()
    other = open_business(owner, "Other test shop")
    second = billing.issue(owner, other.pk, first.price_id, uuid4())
    payments = [billing.submit(owner, invoice.business_id, invoice.pk, ref, invoice.total, "BDT", method="bank")
                for invoice, ref in [(first, " same-bank-ref "), (second, "SAME-BANK-REF")]]
    gate = Barrier(2, timeout=15)

    def approve(payment):
        try:
            gate.wait()
            billing.review(admin, payment.pk, True, "Synthetic statement")
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(approve, payments))
    assert sum(results) == 1
    winner, loser = payments[results.index(True)], payments[results.index(False)]
    billing.review(admin, winner.pk, True, "Replay")
    assert Payment.objects.get(status="verified").pk == winner.pk
    assert Payment.objects.get(status="pending").pk == loser.pk
    assert Invoice.objects.get(status="open", coverage=None).pk == loser.invoice_id
    assert Coverage.objects.get(kind="paid").business_id == winner.invoice.business_id
    assert Event.objects.get(action="payment.verified").business_id == winner.invoice.business_id
    assert not JournalTransfer.objects.exists()


def test_manual_refund_reference_and_precision():
    admin, owner, shop, invoice = checkout()
    payment = billing.submit(owner, shop.pk, invoice.pk, "BANK-REF", invoice.total, "BDT", method="bank")
    billing.review(admin, payment.pk, True, "Matching deposit")
    refund = analytics.record_refund(admin, payment.pk, "refund-7", D("5.00"), True)
    assert analytics.record_refund(admin, payment.pk, " REFUND-7 ", D("5.00"), True) == refund
    for ref, amount in [("   ", "1.00"), ("unknown ref", "1.00"), ("REFUND-8", "1.005"),
                        ("REFUND-9", "NaN"), ("REFUND-7", "6.00")]:
        with pytest.raises(ValidationError):
            analytics.record_refund(admin, payment.pk, ref, D(amount), True)
    assert Event.objects.filter(action="subscription.refund_recorded").count() == 1
    assert dict(analytics.report(admin)["totals"])["BDT"]["net"] == D("99.95")
