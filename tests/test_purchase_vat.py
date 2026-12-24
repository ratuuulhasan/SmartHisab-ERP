from decimal import Decimal as D
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.http import Http404
from django.utils import timezone
from rest_framework.exceptions import ValidationError as InvalidInput

from apps.trading.models import Balance, Document
from apps.trading.services import KeyConflict, account_due
from tests.test_accounting import book, reports
from tests.test_warehouse_access import staff
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_trading import shop, command, line

pytestmark = pytest.mark.django_db


def order(shop):
    a, b = shop[5]
    return command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk,
                   lines=[line(a, 6, 100), line(b, 5, 20)])


def test_discount_allocation_due_and_replay(shop):
    a, b = shop[5]
    po = order(shop)
    payload = dict(key=str(uuid4()), source=po.pk, landed="36", vat_rate="5",
                   lines=[dict(line(b, 5), discount="10"), dict(line(a, 3), discount_percent="10")])
    doc = command(shop, "receive", **payload)
    assert doc.total == 414 and doc.journal.get(debit__name="Stock").amount == 396
    assert doc.journal.get(debit__name="Input VAT").amount == 18
    assert doc.movements.get(variant=a).value == 297
    assert doc.movements.get(variant=b).value == 99
    assert D(doc.movements.get(variant=b).purchase_terms["input_vat"]) == D("4.50")
    assert command(shop, "receive", **payload) == doc
    with pytest.raises(KeyConflict):
        command(shop, "receive", **dict(payload, vat_rate="6"))
    command(shop, "payment", source=doc.pk, amount=14, account="Cash")
    assert account_due(doc) == 400
    legacy = dict(key=str(uuid4()), source=po.pk, lines=[line(a, 3)])
    second = command(shop, "receive", **legacy)
    assert second.total == 300 and second.movements.get().purchase_terms is None
    assert command(shop, "receive", **dict(legacy, vat_rate="0", lines=[dict(line(a, 3), discount="0")])) == second
    reconcile(shop)


def test_partial_returns_recover_original_vat(shop, manager):
    a = shop[5][0]
    doc = command(shop, "receive", source=order(shop).pk, landed=1, vat_rate=5,
                  lines=[dict(line(a, 3), discount=271)])
    assert doc.total == D("31.45")
    command(shop, "payment", source=doc.pk, account="Bank", amount=doc.total)
    for vat in ("0.48", "0.49", "0.48"):
        request = approved(shop, manager, "purchase_return", [line(a, 1)], source=doc.pk, payout="credit")
        returned = step(shop, "post", request).document
        assert returned.journal.get(credit__name="Input VAT").amount == D(vat)
        assert returned.returned_lines.get().tax == D(vat)
        assert returned.settlement.credit == 10 + D(vat)
    assert Balance.objects.get(variant=a).value == 0
    assert reports(shop, "tax")[-1]["rows"][0][-1] == 0
    reconcile(shop)


def test_round_once_and_reverse(shop):
    a, b = shop[5]
    doc = command(shop, "receive", source=order(shop).pk, vat_rate=10,
                  lines=[dict(line(a, 1), discount="99.95"), dict(line(b, 1), discount="19.95")])
    assert doc.total == D(".11")
    assert sum(D(row.purchase_terms["input_vat"]) for row in doc.movements.all()) == D(".01")
    assert reports(shop, "tax")[-1]["rows"][0][-1] == D(".01")
    reverse = command(shop, "reverse", source=doc.pk)
    assert reverse.journal.get(credit__name="Input VAT").amount == D(".01")
    assert reports(shop, "tax")[-1]["rows"][0][-1] == 0
    reconcile(shop)


def test_invalid_terms_leave_no_posting(shop):
    a = shop[5][0]
    po = order(shop)
    for extras in ({"discount": 101}, {"discount": -1}, {"discount_percent": 101},
                   {"discount": 1, "discount_percent": 1}, {"vat_rate": 10}):
        with pytest.raises((ValidationError, InvalidInput)):
            command(shop, "receive", source=po.pk, lines=[dict(line(a, 1), **extras)])
    with pytest.raises(InvalidInput):
        command(shop, "receive", source=po.pk, vat_rate=101, lines=[line(a, 1)])
    with pytest.raises(ValidationError):
        command(shop, "opening", warehouse=shop[3].pk, lines=[dict(line(a, 1, 100), discount=1)])
    assert Document.objects.count() == 1 and not Balance.objects.exists()


def test_form_and_api(shop, client):
    user, business, branch, _, _, (a, b) = shop
    client.force_login(user)
    session = client.session
    session.update({"business": business.pk, "branch": branch.pk})
    session.save()
    base = f"/trade/{business.pk}/{branch.pk}/"
    url = base + "post/receive/"
    po = order(shop)
    data = dict(source=po.pk, date=timezone.localdate(), key=str(uuid4()), variant=[a.pk, b.pk],
                qty=["1", "2"], discount=["", "10"], discount_percent=["10", ""], vat_rate="5")
    response = client.post(url, data)
    assert response.status_code == 302
    assert b"Input VAT" in client.get(response.url).content
    assert po.followups.get().total == 126
    client.cookies["django_language"] = "bn"
    assert "সমন্বয়যোগ্য ভ্যাট" in client.get(url).content.decode()
    payload = dict(source=po.pk, date=timezone.localdate(), key=str(uuid4()), vat_rate="5",
                   lines=[dict(line(a, 1), discount=10)])
    result = client.post("/api/v1" + base + "receive/", payload, content_type="application/json")
    assert result.status_code == 200 and result.json()["total"] == "94.50"


def test_warehouse_lock_and_subscription(shop, staff):
    from apps.subscriptions.models import Coverage

    _, restricted, worker = staff
    today = timezone.localdate()
    po = command(shop, "order", warehouse=restricted.pk, contact=shop[4].pk, lines=[line(shop[5][0], 1, 50)])
    data = dict(source=po.pk, vat_rate=5, lines=[dict(line(shop[5][0], 1), discount=2)])
    with pytest.raises((Http404, PermissionDenied)):
        command(worker, "receive", **data)
    year = book(shop, "year", start=today, end=today)
    book(shop, "lock", target=year.periods.get().pk)
    with pytest.raises(ValidationError):
        command(shop, "receive", **data)
    from datetime import timedelta
    now = timezone.now()
    Coverage.objects.filter(business=shop[1]).update(starts=now-timedelta(days=30), ends=now-timedelta(days=20))
    with pytest.raises(PermissionDenied):
        command(shop, "receive", **data)
    assert not po.followups.exists()


def test_atomic_vat_posting_failure(shop, monkeypatch):
    from apps.trading import services

    entry = services.entry
    def interrupt(doc, debit, credit, value):
        if debit == "Input VAT":
            raise RuntimeError("Injected before the VAT journal")
        entry(doc, debit, credit, value)
    po = order(shop)
    monkeypatch.setattr(services, "entry", interrupt)
    with pytest.raises(RuntimeError, match="Injected"):
        command(shop, "receive", source=po.pk, vat_rate=10, lines=[line(shop[5][0], 1)])
    assert not po.followups.exists() and not Balance.objects.exists()


def test_fractional_receipt_line_discount_is_not_per_unit(shop):
    a = shop[5][0]
    po = order(shop)
    doc = command(shop, "receive", source=po.pk, landed="2.50", vat_rate="7.5",
                  lines=[dict(line(a, "1.25"), discount="5.00")])
    assert doc.total == D("131.50")
    assert doc.journal.get(debit__name="Input VAT").amount == D("9.00")
    balance = Balance.objects.get(variant=a)
    assert balance.value == D("122.50") and balance.qty == D("1.25")
    reconcile(shop)
