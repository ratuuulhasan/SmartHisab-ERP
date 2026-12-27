"""Independent day-end expectations in docs/UI_33_FINANCE_REVIEW.md."""
from collections import defaultdict
from decimal import Decimal as D
from uuid import uuid4

import pytest
from django.db import connection
from django.db.models import Sum

from apps.accounting import recurring
from apps.accounting.models import ExpenseDraft
from apps.pos import services as pos
from apps.pos.cards import settle
from apps.pos.operations import operate
from apps.pos.wallets import decide
from apps.trading.models import Balance, JournalTransfer
from apps.trading.services import account_due
from tests.test_accounting import book, reports
from tests.test_cards import confirmation
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_pos import context, counter, sale
from tests.test_recurring import make, payment
from tests.test_shop_wallets import totals
from tests.test_trading import command, line, shop


def ledger(shop):
    # Debit-positive, derived directly from persisted pairs without the report engine.
    amounts = defaultdict(D)
    for debit, credit, value in JournalTransfer.objects.filter(business=shop[1]).values_list(
            "debit__name", "credit__name", "amount"):
        assert debit != credit and value > 0
        amounts[debit] += value
        amounts[credit] -= value
    return {name: amount for name, amount in amounts.items() if amount}


@pytest.mark.django_db(transaction=True)
def test_one_trading_day(shop, counter, manager):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")
    ctx = context(shop)
    shift, a, b = counter
    contact = shop[4]
    book(shop, "journal", debit="Bank", credit="Opening equity", amount=1000)
    po = command(shop, "order", warehouse=shop[3].pk, contact=contact.pk,
                 lines=[line(a, 3, 8), line(b, 2, 7)])
    receive = dict(key=str(uuid4()), source=po.pk, landed="3", vat_rate="5",
                   lines=[dict(line(a, 3), discount_percent="25"), dict(line(b, 2), discount="2")])
    purchase = command(shop, "receive", **receive)
    assert command(shop, "receive", **receive) == purchase
    assert purchase.total == D("34.50")
    assert purchase.movements.get(variant=a).value == D("19.80")
    assert purchase.movements.get(variant=b).value == D("13.20")
    command(shop, "payment", source=purchase.pk, account="Bank", amount="10")
    req = approved(shop, manager, "purchase_return", [line(a, 1)], source=purchase.pk, payout="credit")
    returned = step(shop, "post", req).document
    assert returned.total == D("6.90") and returned.movements.get().value == D("-5.30")
    assert account_due(purchase) == D("17.60")

    first = pos.post(*ctx, "sale", sale(shift, b))
    req = approved(shop, manager, "exchange", [line(b, 1)], source=first.document_id,
                   payout="cash", replacement={"lines": [line(a, 1)]})
    swap = step(shop, "post", req, shift=shift.pk).document
    assert swap.settlement.exchanged == 10 and swap.movements.get().value == D("5.80")
    assert swap.settlement.replacement.movements.get().value == D("-5.30")
    assert pos.shift_cash(shift) == 35

    for method, item, fee, expected in (("bkash", a, "0.20", "9.80"), ("nagad", b, "0.30", "9.70")):
        before = ledger(shop)
        data = sale(shift, item, cash="0", wallet=method, wallet_amount="10",
                    wallet_reference="DAY-" + method.upper(), wallet_fee=fee)
        pending = pos.post(*ctx, "sale", data)
        assert pending.status == "pending" and ledger(shop) == before
        decide(*ctx, pending.pk, "approve")
        assert totals(shop)[method] == D(expected)

    operate(*ctx, "tax", {"product": a.product_id, "rate": "10"})
    basket = sale(shift, a, customer=contact.pk, lines=[dict(line(a, 2), discount="2")],
                  discount="1", expected="18.70", cash="5", card="4")
    invoice = pos.post(*ctx, "sale", basket)
    assert pos.post(*ctx, "sale", basket) == invoice
    assert invoice.due == D("9.70") and invoice.document.total == D("18.70")
    assert totals(shop)["card_pending"] == 4 and totals(shop)["bank"] == 990
    req = approved(shop, manager, "sale_return", [line(a, 1)], source=invoice.document_id, payout="credit")
    partial = step(shop, "post", req).document
    assert partial.settlement.applied_due == D("9.35") and partial.movements.get().value == D("5.30")
    assert pos.outstanding(invoice) == D("0.35")
    collect = dict(key=str(uuid4()), shift=shift.pk, invoice=invoice.document_id, cash="0.35")
    assert pos.post(*ctx, "collection", collect) == pos.post(*ctx, "collection", collect)
    assert pos.outstanding(invoice) == 0
    deposit = confirmation(invoice, "0.40")
    assert settle(*ctx, deposit) == settle(*ctx, deposit)
    assert totals(shop)["card_pending"] == 0 and totals(shop)["bank"] == D("993.60")

    before = ledger(shop)
    make(shop)
    draft = ExpenseDraft.objects.get(business=shop[1])
    assert draft.schedule.estimate == 700 and ledger(shop) == before
    recurring.change(*ctx, "approve", dict(payment(draft), amount="7.25"))
    closed = operate(*ctx, "close", {"shift": shift.pk, "counted": "40.35"})
    assert closed.expected == closed.counted == D("40.35")
    reconcile(shop)
    assert {row.variant_id: (row.qty, row.value) for row in Balance.objects.filter(business=shop[1])} == {
        a.pk: (2, D("10.60")), b.pk: (3, D("17.40"))}
    expected = {
        "Stock": "28", "Bank": "986.35", "Cash": "15.35", "Input VAT": "1.20",
        "bKash wallet": "9.80", "Nagad wallet": "9.70", "Opening equity": "-1022",
        "Payables": "-17.60", "Output tax": "-0.85", "Purchase variance": "-1.30",
        "Sales": "-38.50", "Cost of goods sold": "21.70", "Wallet fees": "0.50",
        "Card fees": "0.40", "Utilities": "7.25",
    }
    assert ledger(shop) == {key: D(value) for key, value in expected.items()}
    assert reports(shop, "parties")[0]["rows"] == [(contact.name, 0, D("17.60"), 0, D("17.60"), 0, 0)]
    assert reports(shop, "stock")[1]["rows"] == [(28, 28, 0)]
    tax = reports(shop, "tax")
    assert tax[2]["rows"] == tax[3]["rows"] == [(D("0.85"), D("1.20"), 0, D("0.35"))]
    assert tax[4]["rows"] == [
        ("0%", 0, 0, 0, 0), ("5%", 0, 0, D("1.50"), D("0.30")),
        ("10%", D("1.70"), D("0.85"), 0, 0),
    ]
    assert reports(shop, "profit")[0]["rows"][-1][-1] == D("9.95")
    assert reports(shop, "cash")[0]["rows"][-1][-1] == D("1021.20")
    assets, claims = reports(shop, "balance")
    assert assets["rows"][-1][-1] == claims["rows"][-1][-1] == D("1050.40")
    trial = reports(shop, "trial")[0]["rows"][-1]
    assert trial[2] == trial[3] == D("1272.20")
    assert trial[4] == trial[5] == D("1080.25")
    vouchers = JournalTransfer.objects.filter(business=shop[1]).order_by().values(
        "document_id").annotate(turnover=Sum("amount"))
    assert sorted(row["turnover"] for row in vouchers) == sorted(map(D, (
        "22", "1000", "34.50", "10", "13.80", "25.80", "15.80", "25.30",
        "25.30", "25.80", "38.30", "24", "0.35", "4", "7.25",
    )))
    summary = dict(reports(shop, "dashboard")[0]["rows"])
    assert summary["Net sales"] == D("38.50")
    assert summary["Net purchases"] == D("27.60")
    assert summary["Gross margin"] == D("16.80")
    assert summary["Net profit"] == D("9.95")
    assert summary["Customer due"] == 0 and summary["Supplier due"] == D("17.60")
    assert summary["Closing stock value"] == 28
