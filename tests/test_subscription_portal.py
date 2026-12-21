from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import connections
from django.utils import timezone

from apps.authentication.models import User
from apps.subscriptions import billing, reminders
from apps.subscriptions.models import Account, BillingProfile, ExpiryNotice, Invoice, PlatformSettings, Ticket
from apps.subscriptions.policy import policy, require_access
from apps.subscriptions.plans import compare
from apps.tenants.models import Branch, Membership
from apps.tenants.services import open_business
from tests.test_subscriptions import make_shop, select, set_end, terms, write

pytestmark = pytest.mark.django_db


def settle(admin, user, invoice):
    payment = billing.submit(user, invoice.business_id, invoice.pk, f"REF-{invoice.pk}",
                             invoice.total, invoice.currency)
    billing.review(admin, payment.pk, True, "Statement matched")
    invoice.refresh_from_db()
    return invoice.coverage


def test_scheduled_change_limits_and_upgrade(client, monkeypatch):
    admin, user, shop, full = make_shop()
    mixed = billing.publish(admin, terms(name="Mixed", features=["branch"], limits={"branches": 0}))
    assert compare(full, mixed)[0] == "Plan change"  # Other resources become unlimited.
    small = billing.publish(admin, terms(name="Small", features=["branch"], limits={**full.limits, "branches": 0}))
    branch = Branch.objects.create(business=shop, name="Retained")
    select(client, user, shop)
    url = f"/billing/{shop.pk}/"
    assert b"Downgrade" in client.get(url).content
    billing.recurring(user, shop.pk, full.price_set.get(months=1), 3)
    key = uuid4()
    for _ in range(2):
        assert client.post(url + "renew/", {"key": key, "price": small.price_set.get(months=3).pk}).status_code == 302
    invoice = Invoice.objects.get()
    assert invoice.change_kind == "Downgrade"
    assert policy(shop).permits("pos", "write")
    next_term = settle(admin, user, invoice)
    assert Account.objects.get(pk=shop.pk).renewal_price is None
    assert b"Confirmed next terms" in client.get(url).content and b"Upgrade" in client.get(url).content
    api = client.get("/api/v1/subscriptions/current/").json()
    assert "pos" in api["features"] and api["scheduled"][0]["edition_id"] == small.pk
    monkeypatch.setattr(timezone, "now", lambda: next_term.starts)
    with pytest.raises(PermissionDenied):
        require_access(shop, "pos", "write")
    with pytest.raises(ValidationError):
        write(user, shop, "branch", {"name": "Extra"})
    assert Branch.objects.get() == branch
    upgrade = billing.issue(user, shop.pk, full.price_set.get(months=12).pk, uuid4())
    assert upgrade.change_kind == "Upgrade"
    restored = settle(admin, user, upgrade)
    assert restored.starts == next_term.ends and policy(shop, restored.starts).permits("pos", "write")
    assert not policy(shop).permits("pos")


def test_profile_snapshot_history_and_tenant_scope(client):
    _, user, shop, edition = make_shop()
    select(client, user, shop)
    base = f"/billing/{shop.pk}/"
    preferences = {"name": "Billing label", "address": "Dhaka", "reminder_days": ["7", "1"]}
    assert client.post(base + "preferences/", preferences).status_code == 302
    assert BillingProfile.objects.get().reminder_days == [7, 1]
    price = edition.price_set.get(months=1)
    for _ in range(11):
        invoice = billing.issue(user, shop.pk, price.pk, uuid4())
        billing.void_invoice(user, shop.pk, invoice.pk)
    client.post(base + "preferences/", {"name": "New label"})
    assert b"Billing label" in client.get(base + f"documents/{invoice.pk}/invoice/").content
    assert len(client.get(base + "?status=void&page=2").context["invoices"]) == 1
    assert not client.get(base + "?status=paid").context["invoices"].object_list
    other = open_business(user, "Other")
    select(client, user, other)
    assert client.post(base + "preferences/", preferences).status_code == 403
    assert b"Billing label" not in client.get(f"/billing/{other.pk}/").content
    member = User.objects.create_user("member@example.invalid")
    Membership.objects.create(user=member, business=shop)
    select(client, member, shop)
    assert client.get(base).status_code == 404
    assert client.post(base + "cancellation/", {"confirm": "on", "reason": "stop"}).status_code == 404
    assert not Ticket.objects.exists()


def test_cancel_request_keeps_entitlements_and_records(client):
    _, user, shop, edition = make_shop()
    select(client, user, shop)
    price = edition.price_set.get(months=1)
    billing.recurring(user, shop.pk, price, 3)
    invoice = billing.issue(user, shop.pk, price.pk, uuid4())
    for _ in range(2):
        response = client.post(f"/billing/{shop.pk}/cancellation/", {"confirm": "on", "reason": "Closing"})
        assert response.status_code == 302
    assert Ticket.objects.get().business == shop
    assert Account.objects.get().invoice_due is None
    assert policy(shop).state == "trial" and Invoice.objects.get() == invoice


def test_maintenance_and_expired_read_policy(client):
    _, user, shop, _ = make_shop(expired_read=False, expired_export=True)
    select(client, user, shop)
    PlatformSettings.objects.update(maintenance=True)
    assert not client.get("/api/v1/subscriptions/current/").json()["write"]
    assert not client.get(f"/billing/{shop.pk}/").context["writable"]
    PlatformSettings.objects.update(maintenance=False)
    set_end(shop, timezone.now() - timedelta(days=4))
    summary = client.get("/api/v1/subscriptions/current/").json()
    assert summary["export"] and not summary["write"] and not summary["features"]
    assert not client.get(f"/billing/{shop.pk}/").context["usage"]


@pytest.mark.parametrize("days", [7, 3, 1, 0])
def test_default_notices_are_once_per_window(days, mailoutbox):
    _, _, shop, _ = make_shop()
    set_end(shop, timezone.now() + timedelta(days=days) - timedelta(seconds=1))
    for _ in range(2):
        call_command("send_subscription_reminders", limit=1)
    assert ExpiryNotice.objects.get().days == days
    assert not mailoutbox


def test_opt_in_and_prepaid_suppression(client, mailoutbox):
    admin, user, shop, edition = make_shop()
    select(client, user, shop)
    url = f"/billing/{shop.pk}/preferences/"
    client.post(url, {"reminder_days": ["3"], "email_reminders": "on"})
    assert reminders.schedule(1, timezone.now()) == 0
    set_end(shop, timezone.now() + timedelta(days=3))
    call_command("send_subscription_reminders")
    call_command("send_subscription_reminders")
    assert len(mailoutbox) == 1 and mailoutbox[0].to == [user.email]
    assert ExpiryNotice.objects.get().delivery == "sent"
    client.post(url, {"reminder_days": ["1", "0"], "email_reminders": "on"})
    term = set_end(shop, timezone.now() + timedelta(hours=20))
    assert reminders.schedule(1, timezone.now()) == 1
    settle(admin, user, billing.issue(user, shop.pk, edition.price_set.first().pk, uuid4()))
    assert reminders.deliver_one(timezone.now())
    assert ExpiryNotice.objects.get(days=1).delivery == "suppressed"
    assert reminders.schedule(2, term.ends) == 0 and len(mailoutbox) == 1


def test_failed_email_is_reviewable_and_suspension_blocks(monkeypatch):
    admin, _, shop, _ = make_shop()
    BillingProfile.objects.create(business=shop, email_reminders=True, reminder_days=[7, 3])
    def fail(*args):
        raise OSError("unavailable")
    monkeypatch.setattr(reminders, "send_mail", fail)
    call_command("send_subscription_reminders")
    assert ExpiryNotice.objects.get().delivery == "review"
    assert not reminders.deliver_one(timezone.now())
    billing.business_status(admin, shop.pk, "suspend")
    set_end(shop, timezone.now() + timedelta(days=3))
    assert reminders.schedule(2, timezone.now()) == 0


@pytest.mark.django_db(transaction=True)
def test_concurrent_notices():
    make_shop()
    gate = Barrier(2)
    def run(_):
        try:
            gate.wait(timeout=10)
            return reminders.schedule(5, timezone.now())
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(run, range(2))) == 1
    assert ExpiryNotice.objects.count() == 1


def test_owner_invoice_actions_across_filters_and_languages(client):
    admin, user, shop, edition = make_shop()
    select(client, user, shop)
    base = f"/billing/{shop.pk}/"
    assert b'id="id_price"' in client.get(base).content
    invoice = billing.issue(user, shop.pk, edition.price_set.get(months=1).pk, uuid4())
    page = client.get(base + "?status=paid&page=3")
    assert page.context["outstanding"] == invoice
    assert b'id="id_price"' not in page.content and b'id="open-invoice"' in page.content
    receipt = base + f"receipt/{invoice.pk}/"
    withdraw = base + f"withdraw/{invoice.pk}/"
    assert receipt.encode() in page.content
    assert withdraw.encode() in client.get(base).content
    payment = billing.submit(user, shop.pk, invoice.pk, "owner-21", invoice.total, invoice.currency)
    waiting = client.get(base)
    assert b"Do not pay again" in waiting.content
    assert receipt.encode() not in waiting.content and withdraw.encode() not in waiting.content
    assert b"Do not pay again" in client.get(receipt).content
    document = base + f"documents/{invoice.pk}/receipt/"
    assert client.get(document).status_code == 404
    billing.review(admin, payment.pk, True, "Matched independently")
    client.post("/language/setlang/", {"language": "bn", "next": base})
    paid = client.get(base)
    assert paid.context["outstanding"] is None and document.encode() in paid.content
    assert "পেমেন্টের রসিদ" in client.get(document).content.decode()
    assert "বিলের ঠিকানা" in client.get(base + "preferences/").content.decode()
    for action in ("grant", "schedule", "cancellation", "ticket", "renew"):
        assert client.get(base + action + "/").status_code == 200
