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
from tests.test_pos import counter, context, sale
from apps.pos.operations import operate
from apps.pos.services import post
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
        assert reports(shop, "tax")[4]["rows"][0][:4] == ("5%", 0, 0, D("1.45"))
        assert returned.settlement.credit == 10 + D(vat)
    assert reports(shop, "tax")[4]["rows"] == [("5%", 0, 0, D("1.45"), D("1.45"))]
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


def test_rate_groups_preserve_original_tax_and_sales_returns(shop, counter, manager):
    shift, a, b = counter
    operate(*context(shop), "tax", dict(product=a.product_id, rate="10"))
    operate(*context(shop), "tax", dict(product=b.product_id, rate="5"))
    receipt = post(*context(shop), "sale", sale(shift, a, lines=[line(a, 2), line(b, 1)],
                   customer=shop[4].pk, cash="32.50", expected="32.50"))
    operate(*context(shop), "tax", dict(product=a.product_id, rate="15"))
    req = approved(shop, manager, "sale_return", [line(a, 1)], source=receipt.document_id, payout="bank")
    step(shop, "post", req)
    command(shop, "receive", source=order(shop).pk, lines=[line(b, 1)], vat_rate=5)
    tables = reports(shop, "tax")
    assert tables[4]["rows"] == [("5%", D(".50"), 0, 1, 0), ("10%", 2, 1, 0, 0)]
    assert tables[2]["rows"] == [(D("1.50"), 1, D(".50"), 0)]
    assert tables[3]["rows"] == tables[2]["rows"]


def test_vat_reversal_outside_original_period(shop):
    from datetime import timedelta
    yesterday = timezone.localdate() - timedelta(days=1)
    a = shop[5][0]
    po = command(shop, "order", date=yesterday.isoformat(), warehouse=shop[3].pk,
                 contact=shop[4].pk, lines=[line(a, 2, 100)])
    doc = command(shop, "receive", source=po.pk, date=yesterday.isoformat(), lines=[line(a, 1)], vat_rate="7.5")
    command(shop, "reverse", source=doc.pk)
    original = reports(shop, "tax", start=yesterday, end=yesterday)
    assert original[4]["rows"] == [("7.5%", 0, 0, D("7.50"), 0)]
    assert original[2]["rows"] == [(0, D("7.50"), 0, D("7.50"))]
    today = reports(shop, "tax")
    assert today[4]["rows"] == [("7.5%", 0, 0, 0, D("7.50"))]
    assert today[3]["rows"] == [(0, 0, 0, 0)]


def test_vat_views_and_legacy_receipts(shop, client):
    user, business, branch, _, _, (a, b) = shop
    po = order(shop)
    command(shop, "receive", source=po.pk, lines=[line(a, 1)])
    assert reports(shop, "tax")[4]["rows"] == []
    command(shop, "receive", source=po.pk, lines=[line(b, 1)], vat_rate=5)
    client.force_login(user)
    session = client.session
    session.update({"business": business.pk, "branch": branch.pk})
    session.save()
    url = f"/books/{business.pk}/{branch.pk}/reports/tax/"
    assert b"VAT by recorded rate" in client.get(url).content
    result = client.get("/api/v1" + url).json()["tables"]
    assert result[2]["title"] == "Recoverable input VAT"
    assert result[-1]["rows"][0][0] == "5%"
    export = client.get(url + "export/csv/")
    assert export.status_code == 200
    body = b"".join(export.streaming_content) if export.streaming else export.content
    assert b"VAT by recorded rate" in body and b"5%" in body
    assert client.get(url + "export/xlsx/").content.startswith(b"PK")
    assert client.get(url + "export/pdf/").content.startswith(b"%PDF-")
    assert b"VAT by recorded rate" in client.get(url + "export/print/").content
    client.cookies["django_language"] = "bn"
    assert "হার অনুযায়ী ভ্যাট" in client.get(url).content.decode()


def test_tax_report_branch_warehouse_and_tenant_scope(shop, staff, client):
    from apps.tenants.models import Branch, Warehouse
    from apps.tenants.services import open_business
    from apps.authentication.models import User
    from tests.test_reporting import login

    _, _, worker = staff
    user, business, _, _, contact, variants = shop
    branch = Branch.objects.create(business=business, name="Second branch")
    warehouse = Warehouse.objects.create(business=business, branch=branch, name="Second store")
    other = (user, business, branch, warehouse, contact, variants)
    command(other, "receive", source=order(other).pk, lines=[line(variants[0], 1)], vat_rate=12)
    assert reports(shop, "tax")[4]["rows"] == []
    assert reports(shop, "tax", all_branches=True)[4]["rows"] == [("12%", 0, 0, 12, 0)]
    base = login(client, worker) + "tax/"
    for path in (base, "/api/v1" + base, base + "export/csv/"):
        assert client.get(path).status_code == 403
    login(client, shop)
    foreign = open_business(User.objects.create_user("other-vat@example.invalid"), "Other")
    foreign_branch = Branch.objects.create(business=foreign, name="Main")
    url = f"/books/{foreign.pk}/{foreign_branch.pk}/reports/tax/"
    for path in (url, "/api/v1" + url, url + "export/csv/"):
        assert client.get(path).status_code == 403


def test_unallocated_tax_is_not_a_zero_rate(shop):
    from apps.accounting.reports import table
    from apps.accounting.vat import vat_tables

    # Legacy control totals with no usable rate evidence. No fabricated postings.
    activity = {"Output tax": (1, 10), "Input VAT": (4, 2)}
    balances = {"Output tax": -9, "Input VAT": 2}
    period, closing, groups = vat_tables(shop[1], Document.objects.none(), activity, balances, table)
    assert groups["rows"] == [("Unallocated", 10, 1, 4, 2)]
    assert period["rows"] == closing["rows"] == [(9, 2, 7, 0)]
