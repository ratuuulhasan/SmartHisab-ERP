from datetime import timedelta
from uuid import uuid4

import pytest
from django.core.management import call_command
from django.utils import timezone

from apps.accounting.models import ExpenseDraft, ExpenseSchedule
from apps.accounting.templatetags.shop_nav import shop_menu
from apps.engagement import notifications
from apps.integrations import services
from apps.integrations.models import Job, Mapping
from apps.pos.services import post
from apps.subscriptions.models import Account, PlatformSettings
from apps.subscriptions.policy import MaintenancePaused
from apps.trading.models import Document, JournalTransfer, Movement
from tests.test_accounting import book
from tests.test_engagement import enroll, execute
from tests.test_integrations import setup, webhook, work
from tests.test_pos import context, counter, sale
from tests.test_recurring import make
from tests.test_reporting import login
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def pause(value=True):
    assert PlatformSettings.objects.filter(pk=1).update(maintenance=value) == 1


def test_workspace_pause_and_resume(shop, counter, client):
    shift, item, _ = counter
    book(shop, "account", name="Rent", code="5400", kind="expense", flow="operating")
    order = command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk, lines=[line(item, 2, 7)])
    reports = login(client, shop)
    checkout = f"/api/v1/pos/{shop[1].pk}/{shop[2].pk}/checkout/"
    payload = sale(shift, item)
    headers = {"HTTP_IDEMPOTENCY_KEY": payload.pop("key"), "content_type": "application/json"}

    def counts():
        return tuple(model.objects.count() for model in (Document, JournalTransfer, Movement))

    before = counts()
    pause()
    today = timezone.localdate()
    assert client.get("/api/v1" + reports + "overview/", {"start": today, "end": today}).status_code == 200
    home = client.get("/app/")
    menu = shop_menu(home.context)
    assert not {"pos", "receive", "expense", "create"}.intersection(menu)
    assert not menu["money_write"]
    assert any(link["url"].endswith("?sales=1") for link in menu["links"])
    assert client.post(checkout, payload, **headers).status_code == 403
    with pytest.raises(MaintenancePaused):
        command(shop, "receive", source=order.pk, lines=[line(item, 2)])
    with pytest.raises(MaintenancePaused):
        book(shop, "expense", debit="Rent", credit="Cash", amount=2)
    assert counts() == before
    pause(False)
    assert shop_menu(client.get("/app/").context)["pos"]
    first = client.post(checkout, payload, **headers)
    assert first.status_code in (200, 201)
    after = counts()
    assert after[0] == before[0] + 1
    assert client.post(checkout, payload, **headers).json() == first.json()
    assert counts() == after


def test_paused_drafts(shop):
    today = timezone.localdate()
    schedule = make(shop, first_due=today + timedelta(days=1))
    ExpenseSchedule.objects.filter(pk=schedule.pk).update(first_due=today, next_due=today)
    pause()
    call_command("schedule_expenses")
    assert not ExpenseDraft.objects.exists()
    pause(False)
    call_command("schedule_expenses")
    call_command("schedule_expenses")
    assert ExpenseDraft.objects.count() == 1 and not Document.objects.exists()


def test_paused_queues_and_claim_race(shop, counter, monkeypatch):
    profile = enroll(shop, email="user@example.invalid", email_consent=True)
    template, _ = execute(shop, "template", name="Reminder", channel="email", body="Visit")
    message, _ = execute(shop, "schedule", profile=profile.pk, template=template.pk,
                         due=timezone.now() - timedelta(minutes=1), key=uuid4())
    ctx, conn = setup(shop, "woo")
    job = services.submit(ctx, "publish", counter[1].product_id, uuid4())
    ready = job.ready
    pause()
    call_command("run_engagement_jobs", retry_unconfigured=True)
    call_command("run_integration_jobs", refresh=True)
    for race in (False, True):
        with monkeypatch.context() as patch:
            if race:
                # A pause started after the initial check. The real service guard sees it.
                patch.setattr(services, "maintenance_active", lambda: False)
                patch.setattr(notifications, "maintenance_active", lambda: False)
            assert not services.run_one()
            assert notifications.run_one() is None
        message.refresh_from_db()
        job.refresh_from_db()
        assert job.ready == ready and job.lease is None and message.claimed is None
        assert message.state == job.state == "pending"
        assert job.attempts == message.attempts == 0
    pause(False)
    work(job)
    assert notifications.run_one() == "simulated"
    pause()
    services.queue_refresh()
    assert Job.objects.count() == 1
    pause(False)
    services.queue_refresh()
    assert Job.objects.count() == 2


def test_signed_receipt_queued_once_during_pause(shop, counter, client, monkeypatch):
    ctx, payment = setup(shop, "payment")
    _, woo = setup(shop, "woo")
    receipt = post(*context(shop), "sale", sale(counter[0], counter[1], cash="0", customer=shop[4].pk))
    work(services.submit(ctx, "payment", receipt.pk, uuid4()))
    ref = Mapping.objects.get(kind="payment").remote
    obj = {"object": "payment_intent", "id": ref, "currency": "bdt", "status": "succeeded", "amount_received": 1000}
    data = {"type": "payment_intent.succeeded", "id": "evt_pause", "livemode": False, "data": {"object": obj}}
    pause()
    assert webhook(client, monkeypatch, woo, {}).status_code == 503
    assert webhook(client, monkeypatch, payment, data, secret="invalid").status_code == 403
    for _ in range(2):
        assert webhook(client, monkeypatch, payment, data).status_code == 202
    job = Job.objects.get(operation="settlement")
    assert not services.run_one() and not Mapping.objects.filter(kind="settlement").exists()
    pause(False)
    work(job)
    assert Mapping.objects.filter(kind="settlement", remote=ref).count() == 1
    pause()
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert webhook(client, monkeypatch, payment, dict(data, id="evt_cancelled")).status_code == 403


def test_no_replay_after_dispatch_begins(shop, monkeypatch):
    profile = enroll(shop, email="user@example.invalid", email_consent=True)
    template, _ = execute(shop, "template", name="Check", channel="email", body="Visit")
    message, _ = execute(shop, "schedule", profile=profile.pk, template=template.pk,
                         due=timezone.now() - timedelta(minutes=1), key=uuid4())

    def ambiguous(job):
        raise MaintenancePaused

    monkeypatch.setattr(notifications, "dispatch", ambiguous)
    assert notifications.run_one() == "uncertain"
    assert notifications.run_one() is None
    message.refresh_from_db()
    assert message.state == "uncertain" and message.attempts == 1
