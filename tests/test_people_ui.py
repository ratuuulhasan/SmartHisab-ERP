from uuid import uuid4

import pytest
from django.urls import reverse

from apps.pos.services import post
from apps.subscriptions.models import Account
from apps.trading.models import Contact
from tests.test_accounting import book
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def paths(client, shop):
    login(client, shop)
    pair = (shop[1].pk, shop[2].pk)
    return (reverse("trade", args=pair) + "?people=1", reverse("trade-ledger", args=(*pair, shop[4].pk)),
            reverse("pos", args=pair))


def test_separate_dues_and_history_filters(client, shop, counter):
    directory, ledger, pos = paths(client, shop)
    shift, a, b = counter
    customer = shop[4].pk
    invoice = post(*context(shop), "sale", sale(shift, a, cash="4", customer=customer))
    order = command(shop, "order", warehouse=shop[3].pk, contact=customer, lines=[line(b, 2, 9)])
    bill = command(shop, "receive", source=order.pk, lines=[line(b, 2)])
    payment = command(shop, "payment", source=bill.pk, amount=8, account="Bank")
    row = client.get(directory + "&role=both&q=rad&balance=receive").context["page"][0]
    assert (row.receivable, row.payable) == (6, 10)
    filtered = client.get(ledger + "?end=2000-01-01").context
    assert not filtered["entries"] and filtered["due"] == 10 and filtered["receivable"] == 6
    assert client.get(ledger + "?start=2026-01-02&end=2026-01-01").context.get("entries") is None
    assert client.get(pos + "?sales=1&payment=unpaid").context["invoices"][0] == invoice
    target = pos + f"?collect={invoice.document_id}"
    response = client.get(target)
    assert response.context["selected"].balance == 6
    assert b'name="cash" autofocus' in response.content
    assert f'name="invoice" value="{invoice.document_id}" readonly'.encode() in response.content
    data = {"key":str(uuid4()), "invoice":invoice.document_id, "cash":"6", "bank":"0", "shift":shift.pk}
    for _ in range(2):
        assert client.post("/api/v1" + pos + "collect/", data, content_type="application/json").status_code == 200
    assert client.get(target).status_code == 404
    command(shop, "reverse", source=payment.pk)
    row = client.get(directory + "&balance=pay").context["page"][0]
    assert (row.receivable, row.payable) == (0, 18)
    assert not client.get(directory + "&balance=receive").context["page"]


def test_contact_edit_and_opening_collection(client, shop):
    directory, ledger, _ = paths(client, shop)
    edit = reverse("trade-contact-edit", args=(shop[1].pk, shop[2].pk, shop[4].pk)) + "?people=1"
    create = reverse("trade-contact", args=(shop[1].pk, shop[2].pk)) + "?people=1&customer=1"
    assert client.get(create).context["form"].initial["customer"]
    added = client.post(create, {"name":"New buyer", "customer":"on", "credit_limit":"0"})
    assert added.status_code == 302 and added.url.endswith("/ledger/")
    assert b"New buyer" in client.get(added.url).content
    ar = command(shop, "opening_ar", contact=shop[4].pk, amount=5)
    data = dict(name="Trader", customer="on", supplier="on", credit_limit="4")
    assert client.post(edit, data).context["form"].errors
    assert client.post(edit, dict(data, credit_limit="15")).url == ledger
    view = client.get(ledger)
    assert ar.pk in view.context["openings"]
    allocation = reverse("book-action", args=(shop[1].pk, shop[2].pk, "book_collect"))
    assert client.get(allocation + f"?source={ar.pk}").context["form"].initial["source"] == ar.pk
    assert client.get(allocation + "?source=999999").status_code == 404
    book(shop, "book_collect", source=ar.pk, debit="Cash", credit="Receivables", amount=5)
    assert client.get(directory + "&balance=clear&q=Trader").context["page"][0].pk == shop[4].pk
    assert not client.get(ledger).context["allocate"]


def test_people_scope_and_cashier_ownership(client, shop, counter, staff):
    member, hidden, worker = staff
    directory, ledger, pos = paths(client, worker)
    shift, a, b = counter
    invoice = post(*context(shop), "sale", sale(shift, a, cash="1", customer=shop[4].pk))
    order = command(shop, "order", warehouse=hidden.pk, contact=shop[4].pk, lines=[line(b, 1, 12)])
    command(shop, "receive", source=order.pk, lines=[line(b, 1)])
    response = client.get(ledger)
    assert response.context["partial_scope"] and response.context["due"] == 0
    assert not response.context["allocate"]
    assert not client.get(directory + "&balance=pay").context["page"]
    assert client.get(pos + f"?collect={invoice.document_id}").status_code == 404
    assert client.get(f"/trade/{shop[1].pk+1}/{shop[2].pk}/?people=1").status_code == 403
    assert client.get(f"/trade/{shop[1].pk}/{shop[2].pk+1}/?people=1").status_code == 403
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(directory).status_code == 403
    assert client.get(ledger).status_code == 403


def test_directory_paging_and_roles(client, shop):
    directory, _, _ = paths(client, shop)
    Contact.objects.bulk_create([Contact(business=shop[1], name=f"Buyer {i:02}", customer=True) for i in range(26)])
    page = client.get(directory + "&q=buyer&role=customer&page=2").context["page"]
    assert len(page) == 1 and page[0].name == "Buyer 25"
    assert not client.get(directory + "&q=buyer&role=supplier").context["page"]
