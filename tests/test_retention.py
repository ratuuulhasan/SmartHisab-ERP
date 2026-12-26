from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch
from uuid import uuid4
from zoneinfo import ZoneInfo

import pytest
from django.core.exceptions import PermissionDenied
from django.utils import timezone

from apps.subscriptions import analytics, billing
from apps.subscriptions.models import Coverage, Event
from apps.subscriptions.retention import monthly_retention
from apps.tenants.services import open_business
from tests.mfa_fixtures import verified_session
from tests.test_subscriptions import make_shop, set_end

pytestmark = pytest.mark.django_db
DHAKA = ZoneInfo("Asia/Dhaka")


def day(month, number=1, year=2028):
    return datetime(year, month, number, tzinfo=DHAKA)


def paid(shop, edition, start, end):
    return Coverage.objects.create(business=shop, edition=edition, kind="paid", starts=start, ends=end)


def change(shop, action, when):
    Event.objects.create(business=shop, action="business." + action, at=when, detail=str(shop.pk))


def test_calendar_suspension_and_reactivation(django_assert_num_queries):
    admin, owner, shop, edition = make_shop()
    paid(shop, edition, day(2, year=2027), day(8))
    # Carry the latest status from before this six-month window.
    change(shop, "suspend", day(3, year=2027))
    change(shop, "activate", day(11, year=2027))
    change(shop, "suspend", day(1))
    change(shop, "activate", day(2))
    change(shop, "suspend", day(2, 14))
    change(shop, "activate", day(2, 29))
    change(shop, "cancel", day(3, 3))
    change(shop, "activate", day(4, 2))
    with timezone.override("UTC"), django_assert_num_queries(4):
        data = monthly_retention(admin, day(4, 20))
    assert data["history_gaps"] == 0
    april, march, feb, jan, dec, nov = data["months"]
    assert april["partial"] and not march["partial"]
    assert dec["month"] == date(2027, 12, 1) and nov["opening"] == 0
    assert nov["returned"] == dec["closing"] == jan["opening"] == 1
    assert jan["lost"] == jan["suspended"] == 1 and jan["churn"] == 100
    assert feb["returned"] == 1 and feb["new_active"] == 0 and feb["retention"] is None
    assert march["cancelled"] == march["lost"] == 1
    assert april["returned"] == 1 and april["churn"] is None
    for row in data["months"]:
        assert row["opening"] == row["retained"] + row["lost"]
        assert row["closing"] == row["retained"] + row["new_active"] + row["returned"]


def test_grace_same_month_recovery_and_midnight_renewal():
    admin, user, first, edition = make_shop()
    second = open_business(user, "Second")
    third = open_business(user, "Third")
    for shop in (first, second, third):
        paid(shop, edition, day(1), day(3))
    paid(first, edition, day(3), day(4))
    paid(second, edition, day(3, 3), day(5))
    change(first, "suspend", day(3, 4))
    change(first, "activate", day(3, 7))
    # Grace still counts as loss. A break restored before the close does not.
    april, march, feb, jan, *_ = monthly_retention(admin, day(4, 1))["months"]
    assert jan["new_active"] == feb["retained"] == 3
    assert march["retained"] == 2 and march["lost"] == 1 and march["returned"] == 0
    assert march["retention"] == Decimal(200) / 3
    assert april["opening"] == 2 and april["lost"] == 1 and april["retention"] == 50


def test_verified_renewal_counts_distinct_shops_and_excludes_future():
    admin, user, shop, edition = make_shop()
    set_end(shop, day(3))
    price = edition.price_set.get(months=1)

    def settle(when, reference, approve=True):
        with patch("django.utils.timezone.now", return_value=when):
            bill = billing.issue(user, shop.pk, price.pk, uuid4())
            receipt = billing.submit(user, shop.pk, bill.pk, reference, bill.total, bill.currency)
            billing.review(admin, receipt.pk, approve, "Statement checked")

    settle(day(3) - timedelta(microseconds=1), "initial")
    settle(day(3), "renewal-one")
    settle(day(3, 5), "renewal-two")
    settle(day(4), "renewal-three")
    settle(day(4, 2), "rejected", False)
    march, feb, *_ = monthly_retention(admin, day(3, 15))["months"]
    assert feb["first_payments"] == 1 and feb["renewed"] == feb["closing"] == 0
    assert march["first_payments"] == 0 and march["new_active"] == march["renewed"] == 1
    april = monthly_retention(admin, day(4, 3))["months"][0]
    assert april["renewed"] == april["retained"] == 1 and april["first_payments"] == 0
    with patch("django.utils.timezone.now", return_value=day(3, 15)):
        assert analytics.report(admin)["renewals"] == 2


def test_guard_history_warning_and_bilingual_empty_rates(client):
    admin, user, shop, edition = make_shop()
    with pytest.raises(PermissionDenied):
        monthly_retention(user, timezone.now())
    client.force_login(user)
    path = "/platform/analytics/"
    assert client.get(path).status_code == 403
    verified_session(client, admin)
    now = timezone.now()
    set_end(shop, now - timedelta(days=60))
    paid(shop, edition, now - timedelta(days=50), now + timedelta(days=2))
    shop.active = False
    shop.save(update_fields=["active"])
    response = client.get(path)
    assert response.context["history_gaps"] == 1
    assert response.context["months"][0]["closing"] == response.context["active"] == 0
    assert b"Current access differs" in response.content and "no-store" in response["Cache-Control"]
    client.cookies["django_language"] = "bn"
    html = client.get(path).content.decode()
    assert "গ্রাহক ধরে রেখেছেন" in html and "আগের মাসের হিসাব আনুমানিক" in html
    assert "None%" not in html


def test_audited_operator_suspension_and_activation():
    admin, user, shop, edition = make_shop()
    now = timezone.now()
    set_end(shop, now - timedelta(days=60))
    paid(shop, edition, now - timedelta(days=50), now + timedelta(days=3))
    billing.business_status(admin, shop.pk, "suspend")
    result = analytics.report(admin)
    assert result["history_gaps"] == 0 and result["months"][0]["suspended"] == 1
    billing.business_status(admin, shop.pk, "activate")
    row = analytics.report(admin)["months"][0]
    assert row["retained"] == 1 and row["lost"] == row["returned"] == 0
