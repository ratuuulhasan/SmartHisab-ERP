from concurrent.futures import ThreadPoolExecutor
from hashlib import md5
from threading import Barrier
from unittest.mock import Mock
from urllib.parse import urlencode
from uuid import uuid4
import hmac
import json
import time

import pytest
from tests.mfa_fixtures import verified_session
from django.core.management import call_command
from django.db import connections
from django.utils import timezone

from apps.subscriptions import billing, gateways, reconciliation
from apps.subscriptions.models import Coverage, Payment, PlatformSettings, SandboxAttempt, SandboxEvent
from apps.tenants.services import open_business
from tests.test_subscriptions import make_shop, select

pytestmark = pytest.mark.django_db
KEY = "test-only" * 5


@pytest.fixture
def sandbox(settings, client, monkeypatch):
    admin, user, shop, edition = make_shop()
    invoice = billing.issue(user, shop.pk, edition.price_set.get(months=1).pk, uuid4())
    select(client, user, shop)
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = str(shop.pk)
    settings.SUBSCRIPTION_SANDBOX_ORIGIN = "https://sandbox.example.invalid"
    settings.SUBSCRIPTION_SANDBOX_SECRETS = {name: ("store", "fixture", KEY) for name in ("sslcommerz", "aamarpay")}
    transport = Mock(return_value={"payment_url": "https://sandbox.aamarpay.com/paynow.php?track=test"})
    monkeypatch.setattr(gateways, "exchange", transport)
    return admin, user, shop, invoice, transport


def begin(client, sandbox, provider="aamarpay"):
    _, _, shop, invoice, _ = sandbox
    return client.post(f"/billing/{shop.pk}/sandbox/{invoice.pk}/{provider}/")


def relay(client, ref, *, event="notice", age=0, key=KEY):
    body = json.dumps(dict(reference=ref, event=event)).encode()
    stamp = str(int(time.time()) - age)
    signature = hmac.digest(key.encode(), stamp.encode() + b"." + body, "sha256").hex()
    return client.post("/api/v1/subscriptions/sandbox/aamarpay/", body, content_type="application/json",
                       HTTP_X_SMARTHISAB_TIME=stamp, HTTP_X_SMARTHISAB_SIGNATURE=signature).status_code


def result(ref, **changes):
    return {**dict(mer_txnid=ref, store_id="store", amount="99.95", currency="BDT",
                   pg_txnid="TX-1", pay_status="Successful", status_code="2"), **changes}


@pytest.mark.parametrize("paused", [False, True])
def test_signed_wakeup_and_no_activation(client, sandbox, paused):
    admin, user, shop, invoice, transport = sandbox
    assert b"Test aamarpay" in client.get(f"/billing/{shop.pk}/").content
    assert begin(client, sandbox).url.startswith("https://sandbox.aamarpay.com/")
    assert begin(client, sandbox).url == f"/billing/{shop.pk}/"
    assert transport.call_count == 1
    item = SandboxAttempt.objects.get()
    assert transport.call_args.args[2]["tran_id"] == item.reference
    assert PlatformSettings.objects.filter(pk=1).update(maintenance=paused) == 1
    assert relay(client, item.reference, key="invalid") == 403
    assert relay(client, item.reference, age=600) == 403
    assert relay(client, "f"*28) == 404
    assert not SandboxEvent.objects.exists()
    for _ in range(2):
        assert relay(client, item.reference) == 202
    assert SandboxEvent.objects.count() == 1
    assert client.post("/api/v1/subscriptions/sandbox/return/", {"status": "SUCCESS"}).status_code == 200
    assert client.get("/platform/sandbox/").status_code == 403
    transport.return_value = result(item.reference)
    call_command("reconcile_subscription_sandbox")
    assert not reconciliation.reconcile_one()
    item.refresh_from_db()
    assert item.state == "matched" and item.tries == 1
    assert relay(client, item.reference) == 202 and not reconciliation.reconcile_one()
    verified_session(client, admin)
    assert b"matched" in client.get("/platform/sandbox/").content
    invoice.refresh_from_db()
    assert invoice.status == "open" and not Payment.objects.exists() and not Coverage.objects.filter(kind="paid").exists()


@pytest.mark.parametrize("change", [dict(amount="100.00"), dict(currency="USD"), dict(mer_txnid="wrong"),
    dict(store_id="another"), dict(risk_level="1"), dict(amount="NaN"), dict(pg_txnid="")])
def test_mismatch(client, sandbox, change):
    begin(client, sandbox)
    item = SandboxAttempt.objects.get()
    assert relay(client, item.reference) == 202
    sandbox[-1].return_value = result(item.reference, **change)
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "review"


def test_ipn_checksum_risk_and_operator_retry(client, sandbox):
    admin, _, _, _, transport = sandbox
    transport.return_value = {"status": "SUCCESS", "GatewayPageURL": "https://sandbox.sslcommerz.com/gwprocess/v4/gw.php?Q=PAY"}
    assert begin(client, sandbox, "sslcommerz").url.startswith("https://sandbox.sslcommerz.com/")
    item = SandboxAttempt.objects.get()
    fields = dict(tran_id=item.reference, amount="99.95", currency="BDT", status="VALID",
                  store_id="store", bank_tran_id="BANK123")
    signed = dict(fields, store_passwd=md5(b"fixture", usedforsecurity=False).hexdigest())
    message = "&".join(f"{k}={v}" for k, v in sorted(signed.items()))
    payload = dict(fields, verify_key=",".join(fields), verify_sign=md5(message.encode(), usedforsecurity=False).hexdigest())
    url = "/api/v1/subscriptions/sandbox/sslcommerz/"
    assert client.post(url, payload).status_code == 400  # Multipart is not an IPN.
    def ipn(values):
        return client.post(url, urlencode(values), content_type="application/x-www-form-urlencoded")
    assert ipn(dict(payload, amount="20")).status_code == 403
    assert ipn(payload).status_code == 202
    transport.return_value = {"element": [dict(fields, risk_level="1")]}
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "review"
    retry = f"/platform/sandbox/retry/{item.pk}/"
    assert client.post(retry).status_code == 403
    verified_session(client, admin)
    assert client.post(retry).status_code == 302
    transport.return_value = {"element": [dict(fields, risk_level="0")]}
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "matched"


def test_timeout_duplicate_and_conflict(client, sandbox):
    _, user, shop, invoice, transport = sandbox
    transport.return_value = {"payment_url": "https://invalid.example.invalid/paynow.php?track=x"}
    assert begin(client, sandbox).url == f"/billing/{shop.pk}/"
    item = SandboxAttempt.objects.get()
    assert relay(client, item.reference) == 202
    transport.side_effect = gateways.Retry
    reconciliation.reconcile_one()
    item.refresh_from_db()
    assert item.state == "waiting" and item.due > timezone.now()
    transport.side_effect = None
    transport.return_value = result(item.reference)
    assert relay(client, item.reference, event="retry") == 202
    reconciliation.reconcile_one()
    billing.void_invoice(user, shop.pk, invoice.pk)
    second = billing.issue(user, shop.pk, invoice.price_id, uuid4())
    begin(client, (None, user, shop, second, transport))
    ref = SandboxAttempt.objects.get(invoice=second).reference
    assert relay(client, ref) == 409
    assert relay(client, ref, event="second") == 202
    transport.return_value = result(ref)
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get(invoice=second).reason == "duplicate transaction"


def test_scope_and_disabled(client, sandbox, settings):
    admin, user, shop, invoice, transport = sandbox
    other = open_business(user, "Other")
    select(client, user, other)
    assert begin(client, sandbox).status_code == 403
    assert client.post(f"/billing/{other.pk}/sandbox/{invoice.pk}/aamarpay/").status_code == 404
    select(client, user, shop)
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = ""
    assert begin(client, sandbox).status_code == 403
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = str(shop.pk)
    billing.business_status(admin, shop.pk, "suspend")
    assert begin(client, sandbox).status_code == 404
    assert not transport.called


@pytest.mark.parametrize("name,state", [("bkash","failed"), ("nagad","cancelled")])
def test_fixture_only(name, state, client, sandbox, settings):
    settings.SUBSCRIPTION_TEST_RESULTS = {}
    settings.DEBUG = False
    assert begin(client, sandbox, name).status_code == 403
    settings.DEBUG = True
    assert begin(client, sandbox, name).status_code == 302
    row = SandboxAttempt.objects.get()
    settings.SUBSCRIPTION_TEST_RESULTS[row.reference] = dict(provider=name, reference=row.reference, state=state)
    SandboxAttempt.objects.update(due=timezone.now())
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == state and not sandbox[-1].called


@pytest.mark.django_db(transaction=True)
def test_concurrent_initiation(sandbox):
    _, user, shop, invoice, transport = sandbox
    barrier = Barrier(2)
    def start(_):
        try:
            barrier.wait(timeout=10)
            return reconciliation.start(user, {"business": shop.pk}, shop.pk, invoice.pk, "aamarpay")
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(bool(url) for url in pool.map(start, range(2))) == 1
    assert transport.call_count == SandboxAttempt.objects.count() == 1


def test_retry_exhaustion_and_suspension(client, sandbox):
    admin, _, shop, _, transport = sandbox
    begin(client, sandbox)
    item = SandboxAttempt.objects.get()
    transport.side_effect = gateways.Retry
    for _ in range(5):
        SandboxAttempt.objects.update(due=timezone.now())
        assert reconciliation.reconcile_one()
    item.refresh_from_db()
    assert item.tries == 5 and item.state == "review" and item.due is None
    reconciliation.requeue(admin, item.pk)
    billing.business_status(admin, shop.pk, "suspend")
    transport.reset_mock()
    assert reconciliation.reconcile_one()
    assert not transport.called and SandboxAttempt.objects.get().state == "review"


def test_sandbox_http_boundary(monkeypatch):
    connection = Mock()
    monkeypatch.setattr(gateways, "HTTPSConnection", connection)
    response = connection.return_value.getresponse.return_value
    response.status = 200
    response.read.return_value = b'{"amount":99.95}'
    assert str(gateways.exchange("sandbox.aamarpay.com", "/test", {"id": "a+b"})["amount"]) == "99.95"
    connection.return_value.request.assert_called_once_with("GET", "/test?id=a%2Bb")
    response.status = 302
    with pytest.raises(gateways.Retry):
        gateways.exchange("sandbox.aamarpay.com", "/test", {}, encoding="application/json")
    response.status = 200
    response.read.return_value = b"x" * 65537
    with pytest.raises(gateways.Mismatch):
        gateways.exchange("sandbox.aamarpay.com", "/test", {})
    assert connection.return_value.close.call_count == 3


def test_manual_only_with_stale_sandbox_config(client, sandbox, settings):
    admin, _, shop, _, transport = sandbox
    assert begin(client, sandbox).status_code == 302
    attempt = SandboxAttempt.objects.get()
    transport.reset_mock()
    settings.ENABLE_PROVIDER_SIMULATIONS = False
    settings.DEBUG = False
    settings.BKASH_SANDBOX_SECRETS = ("test",) * 4
    assert gateways.available(shop.pk) == {}
    page = client.get(f"/billing/{shop.pk}/")
    assert page.status_code == 200 and b"bill-sandbox" not in page.content
    for provider in ("bkash", "nagad", "aamarpay", "sslcommerz"):
        assert begin(client, sandbox, provider).status_code == 403
    assert relay(client, attempt.reference) == 403
    assert client.get("/api/v1/subscriptions/sandbox/return/").status_code == 404
    assert client.get("/api/v1/subscriptions/sandbox/bkash/return/").status_code == 403
    verified_session(client, admin)
    page = client.get("/platform/")
    assert page.status_code == 200 and b"/platform/sandbox/" not in page.content
    assert client.get("/platform/sandbox/").status_code == 404
    assert client.post(f"/platform/sandbox/retry/{attempt.pk}/").status_code == 404
    SandboxAttempt.objects.filter(pk=attempt.pk).update(due=timezone.now())
    assert reconciliation.reconcile_one() is False
    attempt.refresh_from_db()
    assert attempt.tries == 0 and attempt.state == "waiting"
    assert not SandboxEvent.objects.exists() and not Payment.objects.exists()
    transport.assert_not_called()
