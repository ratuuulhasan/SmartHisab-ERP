from datetime import UTC, datetime, timedelta
from decimal import Decimal

import pytest
from django.utils import timezone

from apps.accounting import calendar
from apps.pos import services as pos
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_overview import urls
from tests.test_pos import context, counter, sale
from tests.test_trading import line, shop

pytestmark = pytest.mark.django_db


def midnight(monkeypatch, module):
    day = timezone.localdate()
    instant = datetime(day.year, day.month, day.day, 17, 59, 59, tzinfo=UTC)
    monkeypatch.setattr(timezone, "now", lambda: instant)
    assert timezone.localdate() == day
    check = module.require_open

    def cross_boundary(business, date):
        nonlocal instant
        check(business, date)
        instant += timedelta(seconds=1)

    monkeypatch.setattr(module, "require_open", cross_boundary)
    return day


def test_midnight_post_replay_and_reports(client, shop, counter, monkeypatch):
    shift, first, _ = counter
    data = sale(shift, first)
    day = midnight(monkeypatch, pos)
    # Sign in at 23:59:59 so the simulated jump from wall time cannot expire the session.
    api, _ = urls(client, shop)
    receipt = pos.post(*context(shop), "sale", data)
    tomorrow = day + timedelta(days=1)
    assert timezone.localdate() == tomorrow
    assert receipt.document.date == day
    assert receipt.document.currency == "BDT"
    assert pos.post(*context(shop), "sale", data) == receipt
    second = pos.post(*context(shop), "sale", sale(shift, first, lines=[line(first, 2)], cash=20, expected=20))
    assert second.document.date == tomorrow
    for date, amount in ((day, 10), (tomorrow, 20)):
        report = client.get(api, {"start": date, "end": date})
        assert report.status_code == 200
        assert Decimal(report.json()["values"]["Net sales"]) == amount
    reconcile(shop)


def test_exchange_uses_one_checked_date(shop, counter, manager, monkeypatch):
    shift, first, second = counter
    source = pos.post(*context(shop), "sale", sale(shift, first))
    request = approved(shop, manager, "exchange", [line(first, 1)], source=source.document_id,
                       payout="cash", replacement={"lines": [line(second, 1)]})
    day = midnight(monkeypatch, calendar)
    returned = step(shop, "post", request, shift=shift.pk).document
    assert timezone.localdate() == day + timedelta(days=1)
    assert returned.date == day
    assert returned.settlement.replacement.date == day
    reconcile(shop)
