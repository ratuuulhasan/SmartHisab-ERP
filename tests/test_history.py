from uuid import uuid4

import pytest
from django.utils import timezone

from apps.authentication.models import User
from apps.pos.operations import operate
from apps.pos.services import outstanding, post
from apps.tenants.models import BranchAccess, Membership, Role
from tests.test_corrections import manager
from tests.test_pos import context, counter, sale
from tests.test_trading import line, shop
from tests.warehouse_fixtures import assign_existing

pytestmark = pytest.mark.django_db


def test_sales_history_current_due_returns_and_filters(client, shop, counter, manager):
    from tests.test_corrections import step, approved
    from tests.test_reporting import login

    shift, a, b = counter
    login(client, shop)
    path = f"/pos/{shop[1].pk}/{shop[2].pk}/"
    invoice = post(*context(shop), "sale", sale(shift, a, cash="0", customer=shop[4].pk))
    paid = post(*context(shop), "sale", sale(shift, b))
    def rows(**params):
        response = client.get(path, {"sales": 1, **params})
        assert response.status_code == 200
        return list(response.context["invoices"])

    assert rows(sort="old") == [invoice, paid]
    assert rows(customer=0) == [paid]
    assert rows(payment="due", customer=shop[4].pk) == [invoice]
    assert rows(invoice=paid.number.lower()) == [paid]
    assert rows(start=timezone.localdate(), end=timezone.localdate()) == [paid, invoice]
    assert not rows(end="2000-01-01")
    invalid = client.get(path, {"sales":1, "start":"2026-02-01", "end":"2026-01-01"})
    assert invoice.number.encode() not in invalid.content
    post(*context(shop), "collection", {"shift":shift.pk, "invoice":invoice.document_id,
                                        "cash":"5", "key":str(uuid4())})
    assert rows(payment="partial")[0].balance == outstanding(invoice) == 5
    assert len(rows()) == 2
    step(shop, "post", approved(shop, manager, "sale_return", [line(a, ".5")],
                                source=invoice.document_id, payout="bank"))
    assert rows(payment="returned")[0].balance == outstanding(invoice) == 0
    assert rows(payment="paid") == [paid, invoice]
    assert not rows(payment="partial")


def test_sales_history_cashier_scope(client, shop, counter):
    from tests.test_reporting import login
    shift, a, b = counter
    private = post(*context(shop), "sale", sale(shift, a, customer=shop[4].pk))
    other = User.objects.create_user("history@example.invalid")
    role = Role.objects.create(business=shop[1], name="History staff", grants=["pos.sell"])
    membership = Membership.objects.create(business=shop[1], user=other, role=role)
    assign_existing(BranchAccess.objects.create(business=shop[1], membership=membership, branch=shop[2]))
    ctx = (other, *context(shop)[1:])
    register = operate(*context(shop), "register", {"name":"Other", "warehouse":shop[3].pk})
    second = operate(*ctx, "open", {"register":register.pk, "opening":"0"})
    own = post(*ctx, "sale", sale(second, b))
    login(client, shop, other)
    url = f"/pos/{shop[1].pk}/{shop[2].pk}/"
    response = client.get(url, {"sales":1})
    assert list(response.context["invoices"]) == [own]
    assert private.number.encode() not in response.content
    assert not list(response.context["customers"])
    assert b"/invoice/" not in response.content and b"new/sale_return" not in response.content
    assert client.get(url + f"invoice/{own.document_id}/80mm/").status_code == 403
    assert client.get(f"/pos/{shop[1].pk + 1}/{shop[2].pk}/?sales=1").status_code == 403
    assert client.get(f"/pos/{shop[1].pk}/{shop[2].pk + 1}/?sales=1").status_code == 403
