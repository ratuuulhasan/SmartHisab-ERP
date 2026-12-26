from datetime import timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.pos.services import post
from apps.subscriptions.models import Account
from apps.tenants.models import Branch
from apps.tenants.services import open_business
from apps.trading.models import Contact, Document, JournalTransfer
from tests.test_accounting import book
from tests.test_corrections import approved, manager, step
from tests.test_engagement import enroll, execute
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import line, shop
from tests.test_warehouse_access import save, staff

pytestmark = pytest.mark.django_db


def url(shop, contact=None, branch=None, route="crm-history"):
    return reverse(route, args=[shop[1].pk, (branch or shop[2]).pk, (contact or shop[4]).pk])


def rows(response):
    assert response.status_code == 200
    return list(response.context["page"])


def test_posted_activity(client, shop, counter):
    login(client, shop)
    shift, variant, _ = counter
    invoice = post(*context(shop), "sale", sale(shift, variant, customer=shop[4].pk, cash="4"))
    post(*context(shop), "collection", dict(key=str(uuid4()), shift=shift.pk, invoice=invoice.document_id, cash="2"))
    payment = book(shop, "book_collect", source=invoice.document_id, debit="Bank", credit="Receivables", amount=3)
    book(shop, "reverse", source=payment.pk)
    before = Document.objects.count(), JournalTransfer.objects.count()
    response = client.get(url(shop))
    assert [(r["event_kind"], r["event_amount"]) for r in rows(response)] == [
        ("reverse", 3), ("book_collect", 3), ("collection", 2), ("sale", 10)]
    assert "no-store" in response["Cache-Control"]
    assert url(shop) in client.get(url(shop, route="trade-ledger")).content.decode()
    assert client.post(url(shop)).status_code == 405
    assert before == (Document.objects.count(), JournalTransfer.objects.count())


def test_return_only_after_posting(client, shop, counter, manager):
    login(client, shop)
    shift, variant, _ = counter
    invoice = post(*context(shop), "sale", sale(
        shift, variant, lines=[line(variant, 2)], cash="5", customer=shop[4].pk, expected="20"))
    request = approved(shop, manager, "sale_return", [line(variant, 1)],
                       source=invoice.document_id, payout="credit")
    assert [r["event_kind"] for r in rows(client.get(url(shop)))] == ["sale"]
    step(shop, "post", request)
    assert [(r["event_kind"], r["event_amount"]) for r in rows(client.get(url(shop), {"kind": "ledger"}))] == [
        ("sale_return", 10), ("sale", 20)]


def test_private_messages(client, shop, staff):
    member, _, _ = staff
    profile = enroll(shop, email="secret@example.invalid", email_consent=True)
    template, _ = execute(shop, "template", name="Visit", channel="email", body="Private invitation")
    execute(shop, "schedule", profile=profile.pk, template=template.pk, due=timezone.now())
    login(client, shop, member.user)
    response = client.get(url(shop))
    assert {r["category"] for r in rows(response)} == {"consent", "messages"}
    for secret in (profile.email, "Private invitation", "Opt-in at checkout"):
        assert secret not in response.content.decode()
    member.role.grants = ["crm.manage"]
    member.role.save()
    assert [r["category"] for r in rows(client.get(url(shop)))] == ["consent"]
    for kind in ("ledger", "messages", "unknown"):
        assert client.get(url(shop), {"kind": kind}).status_code == 404
    login(client, shop)
    for allowed in (False, True):
        profile, _ = execute(shop, "profile", contact=shop[4].pk, revision=profile.revision,
                             email=profile.email, email_consent=allowed, evidence="Change preference")
        assert all(r["category"] == "consent" for r in rows(client.get(url(shop))))


def test_follow_paging(client, shop):
    login(client, shop)
    lead, _ = execute(shop, "lead", name="Private lead", stage="won", contact=shop[4].pk)
    today = timezone.localdate()
    for i in range(26):
        task, _ = execute(shop, "follow", lead=lead.pk, due=today + timedelta(days=i % 2), note="Private note")
    execute(shop, "done", followup=task.pk)
    response = client.get(url(shop), {"kind": "follow"}, HTTP_ACCEPT_LANGUAGE="bn")
    first = rows(response)
    assert len(first) == 25 and first[0]["completed"]
    assert "ক্রেতার ইতিহাস" in response.content.decode() and b"Private" not in response.content
    last = rows(client.get(url(shop), {"kind": "follow", "page": 2}))
    keys = [(r["event_day"], r["event_id"]) for r in first + last]
    assert len(set(keys)) == 26 and keys == sorted(keys, reverse=True)


def test_boundaries(client, shop, counter, staff):
    member, restricted, _ = staff
    shift, variant, _ = counter
    post(*context(shop), "sale", sale(shift, variant, customer=shop[4].pk))
    enroll(shop)
    login(client, shop, member.user)
    assert len(rows(client.get(url(shop)))) == 2
    save(shop, member.user, member.role, [restricted])
    assert [r["category"] for r in rows(client.get(url(shop)))] == ["consent"]
    other = Branch.objects.create(business=shop[1], name="Elsewhere")
    assert client.get(url(shop, branch=other)).status_code == 403
    member.role.grants = ["trade.view"]
    member.role.save()
    assert client.get(url(shop)).status_code == 403
    assert url(shop) not in client.get(url(shop, route="trade-ledger")).content.decode()
    login(client, shop)
    alternate = (shop[0], shop[1], other, *shop[3:])
    login(client, alternate)
    assert not rows(client.get(url(alternate)))
    login(client, shop)
    for business, customer in ((shop[1], False), (open_business(shop[0], "Other"), True)):
        contact = Contact.objects.create(business=business, name="Other", customer=customer, supplier=True)
        assert client.get(url(shop, contact)).status_code == 404
    local = Contact.objects.create(business=shop[1], name="Local", customer=True)
    assert not rows(client.get(url(shop, local)))
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(url(shop)).status_code == 403
