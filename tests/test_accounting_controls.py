"""Accounting boundaries and independently calculated examples on PostgreSQL."""
from datetime import timedelta
from decimal import Decimal as D
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounting.models import FiscalYear, Period
from apps.trading.models import Document, JournalTransfer, PostingEvent
from tests.test_accounting import book, reports
from tests.test_corrections import approved, manager, step
from tests.test_pos import context, counter, sale
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


@pytest.mark.parametrize("method", ["payment", "book_pay", "book_collect"])
def test_no_historical_overallocation_between_payment_and_reversal(shop, method):
    today = timezone.localdate()
    yesterday = today - timedelta(days=1)
    customer = method == "book_collect"
    source = command(shop, "opening_ar" if customer else "opening_ap",
                     date=yesterday, contact=shop[4].pk, amount=40)

    def pay(day):
        if method == "payment":
            return command(shop, method, account="Cash", amount=40, source=source.pk, date=day)
        return book(shop, method, debit="Bank" if customer else "Payables",
                    credit="Receivables" if customer else "Bank", amount=40, source=source.pk, date=day)

    paid = pay(yesterday)
    (command if method == "payment" else book)(shop, "reverse", source=paid.pk)
    with pytest.raises(ValidationError):
        pay(yesterday)
    pay(today)
    for cutoff in (yesterday, today):
        assert reports(shop, "parties", start=yesterday, end=cutoff)[0]["rows"] == [
            (shop[4].name, 0, 0, 0, 0, 0, 0)]
    assert reports(shop, "cash", start=yesterday)[0]["rows"][-1][-1] == (40 if customer else -40)


def test_closed_year_requires_locked_complete_coverage(shop):
    today = timezone.localdate()
    year = book(shop, "year", start=today, end=today)
    with pytest.raises(IntegrityError), transaction.atomic():
        FiscalYear.objects.filter(pk=year.pk).update(closed=True)
    book(shop, "lock", target=year.periods.get().pk)
    book(shop, "close", target=year.pk)
    with pytest.raises(IntegrityError), transaction.atomic():
        Period.objects.create(year=year, business=shop[1], start=today, end=today)
    empty = FiscalYear.objects.create(business=shop[1], start=today-timedelta(days=3), end=today-timedelta(days=1))
    with pytest.raises(ValidationError):
        book(shop, "close", target=empty.pk)


def raw_doc(shop, operation="journal", **kwargs):
    return Document.objects.create(business=shop[1], branch=shop[2], actor=shop[0], key=uuid4(),
                                   date=timezone.localdate(), operation=operation, total=10, **kwargs)


@pytest.mark.parametrize("amount", [0, 9, 11])
def test_reject_empty_or_wrong_voucher_at_seal(shop, amount):
    good = book(shop, "journal", debit="Cash", credit="Opening equity", amount=10)
    pair = good.journal.get()
    with pytest.raises(IntegrityError), transaction.atomic():
        doc = raw_doc(shop)
        if amount:
            JournalTransfer.objects.create(business=shop[1], document=doc, debit=pair.debit,
                                           credit=pair.credit, amount=amount)
        PostingEvent.objects.create(business=shop[1], document=doc)
    assert Document.objects.count() == 1
    assert reports(shop, "trial")[0]["rows"][-1] == ["Total", 0, 10, 10, 10, 10]


def test_reversal_must_exactly_mirror_source_and_only_once(shop):
    doc = book(shop, "journal", debit="Cash", credit="Opening equity", amount=10)
    pair = doc.journal.get()
    for duplicate in (False, True):
        if duplicate:
            book(shop, "reverse", source=doc.pk)
        with pytest.raises(IntegrityError), transaction.atomic():
            wrong = raw_doc(shop, "reverse", source=doc)
            JournalTransfer.objects.create(business=shop[1], document=wrong, amount=10,
                debit=pair.credit if duplicate else pair.debit, credit=pair.debit if duplicate else pair.credit)
            PostingEvent.objects.create(business=shop[1], document=wrong)
    assert reports(shop, "cash")[0]["rows"][-1][-1] == 0


@pytest.mark.django_db(transaction=True)
def test_unfinished_document_cannot_commit(shop):
    with pytest.raises(IntegrityError, match="atomically"), transaction.atomic():
        raw_doc(shop)
    assert not Document.objects.exists()


def test_stock_posting_without_movement_and_change_after_seal(shop):
    opening = command(shop, "opening", warehouse=shop[3].pk, lines=[line(shop[5][0], 2, 5)])
    pair = opening.journal.get()
    with pytest.raises(IntegrityError, match="Stock journal"), transaction.atomic():
        wrong = raw_doc(shop, "opening", warehouse=shop[3])
        JournalTransfer.objects.create(document=wrong, business=shop[1], debit=pair.debit,
                                       credit=pair.credit, amount=10)
        PostingEvent.objects.create(business=shop[1], document=wrong)
    for action in (lambda: opening.journal.update(amount=4), lambda: opening.journal.all().delete(),
                   lambda: opening.journal.create(business=shop[1], debit=pair.debit, credit=pair.credit, amount=4)):
        with pytest.raises(IntegrityError), transaction.atomic():
            action()
    assert reports(shop, "stock")[1]["rows"] == [(10, 10, 0)]


def test_landed_cost_split_tender_tax_and_partial_refund(shop, counter, manager):
    from apps.pos.operations import operate
    from apps.pos.services import post, shift_cash

    shift, a, b = counter
    # Three A at 4 and two B at 5. Freight 1.01 splits 0.76 and 0.25.
    po = command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk,
                 lines=[line(a, 1, 6), line(b, 1, 2)])
    purchase = command(shop, "receive", source=po.pk, landed="1.01", lines=[line(a, 1), line(b, 1)])
    assert list(purchase.movements.order_by("variant_id").values_list("freight", flat=True)) == [D(".76"), D(".25")]
    book(shop, "book_pay", debit="Payables", credit="Bank", amount="4.01", source=purchase.pk)
    operate(*context(shop), "tax", dict(product=a.product_id, rate="10"))
    # A now costs 18.76 / 4 = 4.69 each. Discounted base 19.90, VAT 1.99.
    receipt = post(*context(shop), "sale", sale(shift, a, customer=shop[4].pk,
                   lines=[line(a, 2)], discount=".10", cash="8", bank="12", expected="21.89"))
    assert receipt.due == D("1.89")
    req = approved(shop, manager, "sale_return", [line(a, 1)], source=receipt.document_id, payout="bank")
    refund = step(shop, "post", req).document
    # Half of 1.99 rounds up to 1.00. 10.95 clears 1.89 due and refunds 9.06.
    assert refund.total == D("10.95") and refund.settlement.bank == D("9.06")
    assert reports(shop, "tax")[0]["rows"] == [(0, 1, D("1.99"), D(".99"))]
    assert reports(shop, "parties")[0]["rows"] == [(shop[4].name, 0, 5, 0, 5, 0, 0)]
    assert reports(shop, "stock")[1]["rows"] == [(D("26.32"), D("26.32"), 0)]
    assert reports(shop, "profit")[0]["rows"][-1][-1] == D("5.26")
    assert reports(shop, "ledger", account="Bank")[0]["rows"][-1][-1] == D("-1.07")
    assert shift_cash(shift) == 33
    assert reports(shop, "cash")[0]["rows"][-1][-1] == D("6.93")
    assets, claims = reports(shop, "balance")
    assert assets["rows"][-1][-1] == claims["rows"][-1][-1] == D("33.25")
    totals = reports(shop, "trial")[0]["rows"][-1]
    assert totals[2] == totals[3] and totals[4] == totals[5]
    assert not Document.objects.filter(postingevent__isnull=True).exists()


def test_reconciled_payment_reversal_remains_outstanding_until_next_statement(shop):
    today = timezone.localdate()
    yesterday = today - timedelta(days=1)
    original = book(shop, "journal", debit="Bank", credit="Opening equity", amount="18.27", date=yesterday)
    pair = original.journal.get()
    with pytest.raises(ValidationError):
        book(shop, "reconcile", start=yesterday, end=yesterday, opening=0, closing="18.27",
             lines=f"{2**64}|{yesterday}|18.27|bad")
    book(shop, "reconcile", start=yesterday, end=yesterday, opening=0, closing="18.27",
         lines=f"{pair.pk}|{yesterday}|18.27|deposit")
    reversal = book(shop, "reverse", source=original.pk)
    assert reports(shop, "bank", start=yesterday, end=yesterday)[0]["rows"] == [
        (D("18.27"), D("18.27"), 0, 0)]
    assert reports(shop, "bank")[0]["rows"] == [(0, D("18.27"), D("-18.27"), 0)]
    book(shop, "reconcile", start=today, end=today, opening="18.27", closing=0,
         lines=f"{reversal.journal.get().pk}|{today}|-18.27|correction")
    assert reports(shop, "bank")[0]["rows"] == [(0, 0, 0, 0)]


def test_new_period_cannot_overlap_or_escape_year(shop):
    today = timezone.localdate()
    year = book(shop, "year", start=today, end=today)
    for day in (today, today + timedelta(days=1)):
        with pytest.raises(IntegrityError), transaction.atomic():
            Period.objects.create(year=year, business=shop[1], start=day, end=day)
    with pytest.raises(IntegrityError), transaction.atomic():
        FiscalYear.objects.create(business=shop[1], start=today, end=today)


def test_zero_cost_stock_allowed_but_no_empty_cash_voucher(shop):
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(shop[5][0], 1, 0)])
    assert reports(shop, "stock")[1]["rows"] == [(0, 0, 0)]
    with pytest.raises(IntegrityError), transaction.atomic():
        doc = Document.objects.create(business=shop[1], branch=shop[2], actor=shop[0], key=uuid4(),
                                      date=timezone.localdate(), operation="journal", total=0)
        PostingEvent.objects.create(business=shop[1], document=doc)
