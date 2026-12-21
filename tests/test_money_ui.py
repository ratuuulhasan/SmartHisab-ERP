from datetime import timedelta
from uuid import uuid4

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.subscriptions.models import Account
from tests.test_accounting import book, reports
from tests.test_reporting import login
from tests.test_trading import shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def test_money_filters_and_reconciliation(client, shop):
    base = login(client, shop)
    url = base + "cash/?money=1"
    empty = client.get(url).context
    assert empty["cash"] == empty["bank"] == 0
    assert not empty["page"]
    today = timezone.localdate()
    yesterday = today - timedelta(days=1)
    for name, code, kind in [("Rent", "5400", "expense"), ("Fees", "4200", "income")]:
        book(shop, "account", name=name, code=code, kind=kind, flow="operating")
    opening = book(shop, "journal", debit="Bank", credit="Opening equity", amount=100, date=yesterday)
    book(shop, "income", debit="Cash", credit="Fees", amount=20)
    expense = book(shop, "expense", debit="Rent", credit="Cash", amount=7, reason="Shop rent")
    transfer = book(shop, "transfer", debit="Bank", credit="Cash", amount=10)
    for query, count in [("", 4), ("&flow=transfer", 1), ("&account=Cash", 3), ("&flow=out", 1),
                         ("&q=Shop+rent", 1), (f"&end={yesterday}", 1), ("&flow=in", 2)]:
        response = client.get(url + query)
        assert response.status_code == 200
        assert response.context["page"].paginator.count == count
        assert response.context["cash"] == 3 and response.context["bank"] == 110
    assert reports(shop, "cash")[0]["rows"][-1][1] == 113
    assert client.get(url + f"&start={today}&end={yesterday}").context.get("page") is None
    book(shop, "reverse", source=expense.pk)
    assert client.get(url).context["cash"] == 10
    book(shop, "reconcile", start=yesterday, end=yesterday, opening=0, closing=100,
         lines=f"{opening.journal.get().pk}|{yesterday}|100|DEP")
    reconcile = reverse("book-action", args=(shop[1].pk, shop[2].pk, "reconcile"))
    form = client.get(reconcile).context["form"]
    assert form.initial["opening"] == 100 and form.initial["start"] == today
    assert client.get(url + "&flow=transfer").context["page"][0].document_id == transfer.pk


def test_money_actions_and_replay(client, shop):
    base = login(client, shop)
    def action(op):
        return reverse("book-action", args=(shop[1].pk, shop[2].pk, op))
    assert client.get(action("expense")).context["needs_category"]
    assert client.get(action("account")+"?category=income").context["form"].initial["kind"] == "income"
    assert client.get(action("transfer")).context["form"].initial["credit"] == "Cash"
    book(shop, "journal", debit="Cash", credit="Opening equity", amount=25)
    data = dict(key=uuid4(), date=timezone.localdate(), reason="Deposit", debit="Bank", credit="Cash", amount=10)
    for _ in range(2):
        assert client.post(action("transfer"), data).status_code == 302
    assert client.post(action("transfer"), dict(data, key=uuid4(), debit="Cash")).context["form"].errors
    page = client.get(base + "cash/?money=1").context
    assert page["cash"] == 15 and page["bank"] == 10
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(base + "cash/?money=1").status_code == 403


def test_money_denies_partial_scope_and_foreign_routes(client, shop, staff):
    member, hidden, worker = staff
    base = login(client, shop, worker[0])
    assert client.get(base + "cash/?money=1").status_code == 403
    assert client.get(f"/books/{shop[1].pk+1}/{shop[2].pk}/reports/cash/?money=1").status_code == 403
    assert client.get(f"/books/{shop[1].pk}/{shop[2].pk+1}/reports/cash/?money=1").status_code == 403
