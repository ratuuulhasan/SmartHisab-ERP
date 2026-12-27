from decimal import Decimal
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse
from django.utils import timezone

from apps.pos import services as pos
from apps.pos.cards import settle
from apps.trading.models import Document
from tests.test_accounting import book, reports
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_shop_wallets import totals
from tests.test_trading import line, shop

pytestmark = pytest.mark.django_db


def confirmation(receipt, fee="0.50"):
    return dict(payment=receipt.pk, fee=fee, verified="on")


def test_collect_and_deposit(client, shop, counter):
    shift, v, _ = counter
    data = sale(shift, v, customer=shop[4].pk, cash=1, bank=2, card=4)
    invoice = pos.post(*context(shop), "sale", data)
    assert invoice == pos.post(*context(shop), "sale", data)
    assert invoice.card == 4 and invoice.bank == 2 and invoice.due == 3
    payment = pos.post(*context(shop), "collection", dict(
        key=uuid4(), shift=shift.pk, invoice=invoice.document_id, card=3))
    assert pos.outstanding(invoice) == 0
    assert totals(shop)["bank"] == 2 and pos.shift_cash(shift) == 26
    raw = confirmation(invoice)
    for changed in ({"fee": "4"}, {"fee": "-1"}, {"verified": ""}, {"fee": "0.009"}):
        with pytest.raises(ValidationError):
            settle(*context(shop), {**raw, **changed})
    doc = settle(*context(shop), raw)
    assert settle(*context(shop), raw) == doc
    assert doc.journal.get(debit__name="Card fees").amount == Decimal(".50")
    with pytest.raises(ValidationError):
        settle(*context(shop), confirmation(invoice, "1"))
    assert totals(shop)["bank"] == Decimal("5.50")
    login(client, shop)
    url = reverse("pos-cards", args=context(shop)[2:])
    assert client.get(url).context["pending"] == 3
    assert client.post(url, confirmation(payment, "0")).status_code == 302
    assert client.get(url).context["pending"] == 0
    assert len(client.get(url, {"history": "1"}).context["page"]) == 2
    assert totals(shop)["bank"] == Decimal("8.50")
    assert totals(shop)["card_pending"] == 0
    assert reports(shop, "profit")[0]["rows"][-1][-1] == Decimal("5.50")
    for paper in ("58mm", "80mm", "a4"):
        page = client.get(reverse("pos-receipt", args=[*context(shop)[2:], invoice.document_id, paper]))
        assert "Card 4.00" in page.content.decode()
    assert "কার্ডের টাকা" in client.get(url, HTTP_ACCEPT_LANGUAGE="bn").content.decode()
    reconcile(shop)


def test_refund_owner_and_caps(shop, counter, manager):
    shift, v, _ = counter
    receipt = pos.post(*context(shop), "sale", sale(shift, v, cash=2, card=8))
    def request(amount, method):
        return approved(shop, manager, "sale_return", [line(v, amount)], source=receipt.document_id, payout=method)
    with pytest.raises(ValidationError):
        step(shop, "post", request("1", "card"), card_verified=True)
    with pytest.raises(ValidationError):
        step(shop, "post", request(".8", "bank"))
    req = request(".8", "card")
    with pytest.raises(PermissionDenied):
        step(shop, "post", req)
    with pytest.raises(PermissionDenied):
        step(shop, "post", req, actor=manager, card_verified=True)
    returned = step(shop, "post", req, card_verified=True).document
    assert returned.settlement.card == 8 and totals(shop)["bank"] == -8
    with pytest.raises(ValidationError):
        step(shop, "post", request(".2", "card"), card_verified=True)
    settle(*context(shop), confirmation(receipt, "0"))
    assert totals(shop)["bank"] == 0
    reconcile(shop)


def test_card_guard(shop, counter, manager):
    shift, v, _ = counter
    with pytest.raises(ValidationError):
        pos.post(*context(shop), "sale", sale(shift, v, cash=0, card=11))
    receipt = pos.post(*context(shop), "sale", sale(shift, v, cash=0, card=10))
    with pytest.raises(PermissionDenied):
        settle(manager, *context(shop)[1:], confirmation(receipt))
    day = timezone.localdate()
    year = book(shop, "year", start=day, end=day)
    book(shop, "lock", target=year.periods.get().pk)
    with pytest.raises(ValidationError, match="locked"):
        settle(*context(shop), confirmation(receipt))
    assert not Document.objects.filter(operation="card_settle").exists()


@pytest.mark.django_db(transaction=True)
def test_concurrent_confirmation(shop, counter):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections

    shift, v, _ = counter
    receipt = pos.post(*context(shop), "sale", sale(shift, v, cash=0, card=10))
    ready = Barrier(2)

    def confirm(_):
        try:
            ready.wait(timeout=12)
            return settle(*context(shop), confirmation(receipt)).pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(confirm, range(2)))) == 1
    assert totals(shop)["bank"] == Decimal("9.50")


def test_card_isolation_and_mixed_wallet(client, shop, counter):
    from apps.tenants.models import Branch
    from apps.tenants.services import open_business
    from apps.subscriptions.models import Account

    shift, v, _ = counter
    with pytest.raises(ValidationError):
        pos.post(*context(shop), "sale", sale(shift, v, cash=0, card=5, wallet="bkash",
            wallet_amount=5, wallet_fee=0, wallet_reference="WALL001"))
    receipt = pos.post(*context(shop), "sale", sale(shift, v, cash=0, card=10))
    for business in (shop[1], open_business(shop[0], "Second")):
        branch = Branch.objects.create(business=business, name="Elsewhere")
        login(client, (shop[0], business, branch))
        url = reverse("pos-cards", args=[business.pk, branch.pk])
        assert not client.get(url).context["page"]
        assert client.post(url, confirmation(receipt)).status_code == 404
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    with pytest.raises(PermissionDenied):
        settle(*context(shop), confirmation(receipt))
    assert not Document.objects.filter(operation="card_settle").exists()


@pytest.mark.django_db(transaction=True)
def test_upgrade_preserves_combined_bank_history(shop, counter, manager):
    from django.db import connection
    from django.db.migrations.executor import MigrationExecutor

    shift, v, _ = counter
    paid = pos.post(*context(shop), "sale", sale(shift, v, cash=0, bank=10))
    req = approved(shop, manager, "sale_return", [line(v, ".5")], source=paid.document_id, payout="bank")
    returned = step(shop, "post", req).document.settlement
    executor = MigrationExecutor(connection)
    current = executor.loader.graph.leaf_nodes()
    try:
        executor.migrate([("accounting", "0006_shop_wallet"), ("pos", "0005_wallet_requests"),
                          ("corrections", "0002_posting_guards")])
        with connection.cursor() as cursor:
            cursor.execute("SELECT bank FROM pos_receipt WHERE id=%s", [paid.pk])
            assert cursor.fetchone() == (10,)
            cursor.execute("SELECT bank FROM corrections_settlement WHERE id=%s", [returned.pk])
            assert cursor.fetchone() == (5,)
    finally:
        MigrationExecutor(connection).migrate(current)
    paid.refresh_from_db()
    returned.refresh_from_db()
    assert (paid.bank, returned.bank, paid.card, returned.card) == (10, 5, 0, 0)
    assert totals(shop)["bank"] == 5
    reconcile(shop)


def test_card_and_wallet_collections_reserve_both_refunds(shop, counter, manager, settings):
    from apps.pos.wallets import decide

    settings.SHOP_WALLETS_ENABLED = True
    shift, v, _ = counter
    receipt = pos.post(*context(shop), "sale", sale(shift, v, cash=0, customer=shop[4].pk, card=5))
    request = pos.post(*context(shop), "collection", dict(key=uuid4(), shift=shift.pk,
        invoice=receipt.document_id, wallet="bkash", wallet_amount=5, wallet_fee=0, wallet_reference="WM123"))
    decide(*context(shop), request.pk, "approve")
    wrong = approved(shop, manager, "sale_return", [line(v, ".5")], source=receipt.document_id, payout="bank")
    with pytest.raises(ValidationError):
        step(shop, "post", wrong)
    for method, proof in (("card", {"card_verified": True}), ("bkash", {"wallet_reference": "WM124"})):
        req = approved(shop, manager, "sale_return", [line(v, ".5")], source=receipt.document_id, payout=method)
        step(shop, "post", req, **proof)
    reconcile(shop)


def test_switching_review_language_does_not_post(client, shop, counter, manager):
    shift, item, _ = counter
    receipt = pos.post(*context(shop), "sale", sale(shift, item, cash=0, card=10))
    req = approved(shop, manager, "sale_return", [line(item, 1)], source=receipt.document_id, payout="card")
    login(client, shop)
    args = context(shop)[2:]
    paths = [
        (reverse("pos-cards", args=args), 'name="fee"', "প্রকৃত চার্জ", "Actual fee"),
        (reverse("correction-detail", args=[*args, req.pk]), 'name="card_verified"',
         "আমি যাচাই করেছি", "I verified the card refund"),
    ]
    count = Document.objects.count()
    for path, field, bn, en in paths:
        for lang, label in (("bn", bn), ("en", en)):
            response = client.post(reverse("set_language"), {"next": path, "language": lang}, follow=True)
            html = response.content.decode()
            assert response.status_code == 200 and field in html and label in html
            assert "data-language-guard" in html and f'<html lang="{lang}">' in html
    req.refresh_from_db()
    assert req.state == "approved" and Document.objects.count() == count
    assert totals(shop)["card_pending"] == 10 and totals(shop)["bank"] == 0
