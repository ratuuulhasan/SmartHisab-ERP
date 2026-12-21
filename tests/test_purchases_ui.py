import pytest
from django.utils import timezone

from apps.trading.services import account_due
from tests.test_corrections import approved, manager, step
from tests.test_pos import counter
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def test_bills_payments_returns_and_filters(client, shop, counter, manager):
    login(client, shop)
    path = f"/trade/{shop[1].pk}/{shop[2].pk}/"
    a = shop[5][0]
    order = command(shop, "order", contact=shop[4].pk, warehouse=shop[3].pk, lines=[line(a, 2, 12)])
    bill = command(shop, "receive", source=order.pk, lines=[line(a, 1)])
    payment = command(shop, "payment", source=bill.pk, account="Bank", amount=8)

    def rows(**filters):
        response = client.get(path, {"purchases": 1, **filters})
        assert response.status_code == 200
        return list(response.context["purchases"])

    assert rows() == [payment, bill, order]
    assert rows(kind="due", supplier=shop[4].pk, start=timezone.localdate())[0].remaining == account_due(bill) == 4
    assert rows(number=bill.pk) == [bill]
    assert not rows(end="2000-01-01")
    assert client.get(path + f"documents/{order.pk}/").context["order_rows"][0][1] == 1
    assert client.get(path + f"post/payment/?source={bill.pk}").context["balance"] == 4
    assert list(client.get(path + f"post/receive/?source={order.pk}").context["variants"]) == [a]
    step(shop, "post", approved(shop, manager, "purchase_return", [line(a, 1)], source=bill.pk, payout="credit"))
    assert rows(kind="paid")[0].remaining == account_due(bill) == 0
    assert not rows(kind="due")
    assert rows(kind="bills")[0].has_return
    assert len(rows(kind="purchase_return")) == 1


def test_restricted_purchase_history(client, shop, staff):
    member, restricted, worker = staff
    a = shop[5][0]
    order = command(shop, "order", contact=shop[4].pk, warehouse=restricted.pk, lines=[line(a, 2, 12)])
    login(client, shop, worker[0])
    path = f"/trade/{shop[1].pk}/{shop[2].pk}/"
    assert not list(client.get(path + "?purchases=1").context["purchases"])
    assert client.get(path + f"post/receive/?source={order.pk}").status_code == 404
    assert client.get(path + f"documents/{order.pk}/").status_code == 404
    assert client.get(f"/trade/{shop[1].pk+1}/{shop[2].pk}/?purchases=1").status_code == 403
    assert client.get(f"/trade/{shop[1].pk}/{shop[2].pk+1}/?purchases=1").status_code == 403


def test_reversed_payment_bill_and_cancelled_plan(client, shop):
    from apps.subscriptions.models import Account

    login(client, shop)
    path = f"/trade/{shop[1].pk}/{shop[2].pk}/"
    a = shop[5][0]
    order = command(shop, "order", contact=shop[4].pk, warehouse=shop[3].pk, lines=[line(a, 1, 12)])
    bill = command(shop, "receive", source=order.pk, lines=[line(a, 1)])
    payment = command(shop, "payment", source=bill.pk, account="Cash", amount=12)
    command(shop, "reverse", source=payment.pk)
    response = client.get(path + "?purchases=1&kind=due")
    assert response.context["purchases"][0].remaining == account_due(bill) == 12
    command(shop, "reverse", source=bill.pk)
    assert not list(client.get(path + "?purchases=1&kind=due").context["purchases"])
    assert list(client.get(path + "?purchases=1&kind=reversed").context["purchases"]) == [payment, bill]
    assert client.get(path + f"post/payment/?source={bill.pk}").status_code == 404
    assert client.get(path + f"documents/{order.pk}/").context["can_receive"]
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(path + "?purchases=1").status_code == 403
