"""Provider-shaped fixtures only. No payer, network or real coverage."""
from datetime import timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.subscriptions import billing, gateways, reconciliation
from apps.subscriptions.models import BkashCheckout, Coverage, Payment, SandboxAttempt
from tests.test_subscription_sandbox import sandbox, begin

pytestmark = pytest.mark.django_db
PAYMENT = "isolated-payment"
CALLBACK = dict(paymentID=PAYMENT, signature="isolated-signature", status="success")
LINK = "https://sandbox.payment.bkash.com/?paymentId=isolated-payment&hash=sample"


@pytest.fixture
def provider(settings, sandbox):
    settings.DEBUG = False
    settings.BKASH_SANDBOX_SECRETS = ("app-key", "secret", "username", "password")
    changes = {"create": {}, "query": {}, "execute": {}}
    calls = []

    def respond(host, path, values, *, encoding, headers):
        assert host == "tokenized.sandbox.bka.sh" and encoding == "application/json"
        assert path.startswith("/v2/tokenized-checkout/")
        calls.append(path.split("/")[-1])
        if path.endswith("/auth/grant-token"):
            assert values == dict(app_key="app-key", app_secret="secret")
            assert headers == dict(username="username", password="password")
            return dict(statusCode="0000", token_type="Bearer", id_token="test-token")
        assert headers == {"authorization": "test-token", "x-app-key": "app-key"}
        ref = SandboxAttempt.objects.latest("pk").reference
        common = dict(amount="99.95", currency="BDT", intent="sale", paymentId=PAYMENT)
        if path.endswith("/payment/create"):
            assert values == dict(amount="99.95", currency="BDT", intent="sale", payerReference=ref,
                merchantInvoiceNumber=ref, callbackURL="https://sandbox.example.invalid" + reverse("bkash-return"))
            return {**common, "signature": CALLBACK["signature"], "merchantInvoiceNumber": ref,
                    "transactionStatus": "Initiated", "bkashURL": LINK,
                    "callbackURL": values["callbackURL"], **changes["create"]}
        assert values == {"paymentId": PAYMENT}
        common.update(payerReference=ref, transactionStatus="Completed", trxId="txn-abc")
        if path.endswith("/payment/execute"):
            if changes["execute"] is None:
                raise gateways.Retry
            return {**common, "merchantInvoiceNumber": ref, **changes["execute"]}
        assert path.endswith("/query/payment")
        if changes["query"] is None:
            raise gateways.Retry
        return {**common, "merchantInvoice": ref, **changes["query"]}

    sandbox[-1].side_effect = respond
    return calls, changes


def test_native_checkout_replay_and_no_activation(client, sandbox, provider):
    calls, _ = provider
    assert begin(client, sandbox, "bkash").url == LINK
    begin(client, sandbox, "bkash")
    assert calls.count("create") == 1
    binding = BkashCheckout.objects.get()
    assert binding.signature_hash != CALLBACK["signature"]
    for _ in range(2):
        response = client.get(reverse("bkash-return"), CALLBACK)
        assert response.status_code == 302 and "no-store" in response["Cache-Control"]
        assert "signature" not in response.url
    assert not Payment.objects.exists()
    assert reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "matched"
    assert calls.count("execute") == calls.count("payment") == 1
    assert client.get(reverse("bkash-return"), CALLBACK).status_code == 302
    assert not reconciliation.reconcile_one()
    invoice = sandbox[3]
    invoice.refresh_from_db()
    assert invoice.status == "open" and not Payment.objects.exists()
    assert not Coverage.objects.filter(kind="paid").exists()


def test_timeout_query_only(client, sandbox, provider):
    calls, changes = provider
    changes.update(execute=None, query=None)
    begin(client, sandbox, "bkash")
    client.get(reverse("bkash-return"), CALLBACK)
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "waiting"
    assert BkashCheckout.objects.get().execute_claimed
    changes["query"] = {}
    SandboxAttempt.objects.update(due=timezone.now())
    reconciliation.reconcile_one()
    assert calls.count("execute") == 1 and calls.count("payment") == 2
    assert SandboxAttempt.objects.get().state == "matched"


@pytest.mark.parametrize("change", [dict(amount="99.94"), dict(currency="USD"), dict(paymentId="other"),
                                     dict(merchantInvoice="wrong"), dict(payerReference="wrong"),
                                     dict(trxId="different"), dict(intent="authorization"), dict(trxId="")])
def test_mismatched_query_requires_review(client, sandbox, provider, change):
    provider[1]["query"] = change
    begin(client, sandbox, "bkash")
    client.get(reverse("bkash-return"), CALLBACK)
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "review"
    assert not Payment.objects.exists()


def test_callback_guard(client, sandbox, provider):
    begin(client, sandbox, "bkash")
    url = reverse("bkash-return")
    for changes in [dict(signature="wrong"), dict(status="other"), dict(paymentID="other"), dict(extra="no")]:
        assert client.get(url, {**CALLBACK, **changes}).status_code == 403
    assert client.get(url, dict(CALLBACK, status=["failure", "success"])).status_code == 403
    assert BkashCheckout.objects.get().outcome == ""
    BkashCheckout.objects.update(created=timezone.now() - timedelta(days=2))
    assert client.get(url, CALLBACK).status_code == 403
    assert not reconciliation.reconcile_one()


@pytest.mark.parametrize("status,state", [("failure", "failed"), ("cancel", "cancelled")])
def test_cancel_not_executed(client, sandbox, provider, status, state):
    provider[1]["query"] = dict(transactionStatus="Initiated", trxId=None)
    begin(client, sandbox, "bkash")
    assert client.get(reverse("bkash-return"), dict(CALLBACK, status=status)).status_code == 302
    assert client.get(reverse("bkash-return"), CALLBACK).status_code == 403
    reconciliation.reconcile_one()
    assert "execute" not in provider[0] and SandboxAttempt.objects.get().state == state


def test_wrong_host_and_rotation(client, sandbox, provider, settings):
    provider[1]["create"] = dict(bkashURL=LINK.replace("bkash.com", "bkash.com.example.invalid"))
    assert begin(client, sandbox, "bkash").url == f"/billing/{sandbox[2].pk}/"
    assert not BkashCheckout.objects.exists()
    settings.BKASH_SANDBOX_SECRETS = ("other", "secret", "username", "password")
    SandboxAttempt.objects.update(due=timezone.now())
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "review"
    assert provider[0] == ["grant-token", "create"]


def test_nagad_normalized_fixture_only(client, sandbox, settings):
    _, user, shop, invoice, transport = sandbox
    settings.DEBUG = True
    settings.SUBSCRIPTION_TEST_RESULTS = {}
    for index, amount in enumerate(("99.95", "99.95", "100")):
        if index:
            billing.void_invoice(user, shop.pk, invoice.pk)
            invoice = billing.issue(user, shop.pk, invoice.price_id, uuid4())
        begin(client, (None, user, shop, invoice, transport), "nagad")
        item = SandboxAttempt.objects.get(invoice=invoice)
        settings.SUBSCRIPTION_TEST_RESULTS[item.reference] = dict(reference=item.reference, provider="nagad",
            transaction="same-ref", amount=amount, currency="BDT", state="matched")
        SandboxAttempt.objects.filter(pk=item.pk).update(due=timezone.now())
        reconciliation.reconcile_one()
        item.refresh_from_db()
        assert item.state == ("matched" if not index else "review")
        if index == 1:
            assert item.reason == "duplicate transaction"
    assert not transport.called and not Payment.objects.exists()


def test_expired_lease_cannot_execute(client, sandbox, provider):
    begin(client, sandbox, "bkash")
    client.get(reverse("bkash-return"), CALLBACK)
    attempt = reconciliation.claim()
    attempt.due = timezone.now() - timedelta(seconds=1)
    SandboxAttempt.objects.filter(pk=attempt.pk).update(due=attempt.due)
    adapter = gateways.available(sandbox[2].pk)["bkash"]
    with pytest.raises(gateways.Mismatch):
        adapter.verify(attempt)
    assert not BkashCheckout.objects.get().execute_claimed
    assert "execute" not in provider[0]
    assert reconciliation.reconcile_one()
    assert provider[0].count("execute") == 1


@pytest.mark.django_db(transaction=True)
def test_concurrent_reconciliation_executes_once(client, sandbox, provider):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections

    assert begin(client, sandbox, "bkash").url == LINK
    assert client.get(reverse("bkash-return"), CALLBACK).status_code == 302
    gate = Barrier(2)

    def process():
        try:
            gate.wait(timeout=15)
            return reconciliation.reconcile_one()
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        attempts = [pool.submit(process) for _ in range(2)]
        assert sorted(item.result(timeout=30) for item in attempts) == [False, True]
    assert provider[0].count("execute") == 1
    assert SandboxAttempt.objects.get().state == "matched"
    assert not Payment.objects.exists() and not Coverage.objects.filter(kind="paid").exists()


def test_native_disabled_outside_scope_and_after_rotation(client, sandbox, settings, provider):
    _, user, shop, _, _ = sandbox
    from apps.tenants.services import open_business
    other = open_business(user, "Other")
    assert not gateways.available(other.pk)
    assert "nagad" not in gateways.available(shop.pk)
    assert begin(client, sandbox, "bkash").url == LINK
    settings.BKASH_SANDBOX_SECRETS = ("second-app", "secret", "username", "password")
    assert client.get(reverse("bkash-return"), CALLBACK).status_code == 403
    SandboxAttempt.objects.update(due=timezone.now())
    reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().state == "review"
    settings.BKASH_SANDBOX_SECRETS = ("", "", "", "")
    assert "bkash" not in gateways.available(shop.pk)
    assert provider[0] == ["grant-token", "create"]


def test_pause_retains_verified_callback_without_execution(client, sandbox, provider):
    from apps.subscriptions.models import PlatformSettings

    calls, _ = provider
    assert begin(client, sandbox, "bkash").url == LINK
    PlatformSettings.objects.update(maintenance=True)
    for _ in range(2):
        assert client.get(reverse("bkash-return"), CALLBACK).status_code == 302
    assert BkashCheckout.objects.get().outcome == "success"
    assert not reconciliation.reconcile_one()
    assert SandboxAttempt.objects.get().tries == 0 and "execute" not in calls
    PlatformSettings.objects.update(maintenance=False)
    assert reconciliation.reconcile_one()
    assert calls.count("execute") == 1 and not Payment.objects.exists()
