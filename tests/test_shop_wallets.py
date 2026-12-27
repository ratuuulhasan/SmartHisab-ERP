from decimal import Decimal
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse

from apps.accounting import money, services
from apps.accounting.models import WalletEntry
from apps.pos import services as pos
from apps.pos.models import Receipt, WalletRequest
from apps.pos.wallets import decide
from apps.trading.models import Balance, JournalTransfer
from tests.test_accounting import book, reports
from tests.test_corrections import approved, manager, step
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import shop, line

pytestmark = pytest.mark.django_db


def receive(shop, counter, ref="Pay01", method="bkash", **kw):
    shift, item, _ = counter
    data = sale(shift, item, cash="0", wallet=method, wallet_amount="10", wallet_reference=ref, wallet_fee="0")
    row = pos.post(*context(shop), "sale", {**data, **kw})
    if isinstance(row, WalletRequest):
        return decide(*context(shop), row.pk, "approve").document.receipt
    return row


def totals(shop):
    return money.workspace(services.scope(*context(shop)), {})


def test_split_collection_replay_and_balance(shop, counter):
    key = str(uuid4())
    fields = dict(cash="2", bank="1", wallet_amount="4", customer=shop[4].pk, key=key)
    receipt = receive(shop, counter, **fields)
    assert receive(shop, counter, ref="PAY01", **fields) == receipt
    assert receipt.due == 3 and receipt.cash == 2 and receipt.bank == 1
    assert pos.shift_cash(counter[0]) == 27
    with pytest.raises(ValidationError):
        receive(shop, counter, ref="pay01")
    assert Balance.objects.get(variant=counter[1]).qty == 2
    pending = pos.post(*context(shop), "collection", dict(shift=counter[0].pk, invoice=receipt.document_id,
             key=str(uuid4()), wallet="nagad", wallet_amount="3", wallet_reference="Pay01", wallet_fee="0"))
    assert pos.outstanding(receipt) == 3
    decide(*context(shop), pending.pk, "approve")
    assert pos.outstanding(receipt) == 0
    rows = totals(shop)
    assert [rows[k] for k in ("cash", "bank", "bkash", "nagad")] == [2, 1, 4, 3]
    assert dict(reports(shop, "cash")[0]["rows"])["Closing"] == 10


@pytest.mark.django_db(transaction=True)
def test_withdraw_fee_and_reverse(shop, counter):
    receive(shop, counter, wallet_fee="0.50")
    details = dict(credit="bKash wallet", debit="Bank", amount="8",
                   wallet_reference="TRX001", key=str(uuid4()))
    doc = book(shop, "transfer", **details)
    assert book(shop, "transfer", **details) == doc
    rows = totals(shop)
    assert rows["bkash"] == Decimal("1.50") and rows["bank"] == 8
    assert dict(reports(shop, "dashboard")[0]["rows"])["Net profit"] == Decimal("5.50")
    assert dict(reports(shop, "cash")[0]["rows"])["Closing"] == Decimal("9.50")
    with pytest.raises(ValidationError):
        book(shop, "transfer", credit="bKash wallet", debit="Cash", amount="3", wallet_reference="TRX002")
    book(shop, "reverse", source=doc.pk)
    rows = totals(shop)
    assert rows["bkash"] == Decimal("9.50") and rows["bank"] == 0
    with pytest.raises(IntegrityError), transaction.atomic():
        WalletEntry.objects.filter(document=doc).update(amount=1)


@pytest.mark.django_db(transaction=True)
def test_original_wallet_limit(shop, counter, manager):
    receipt = receive(shop, counter, wallet_amount="5", bank="5")
    receive(shop, counter, ref="other")
    def returned(method, qty):
        return approved(shop, manager, "sale_return", [line(counter[1], qty)],
                        source=receipt.document_id, payout=method)
    step(shop, "post", returned("bkash", ".4"), wallet_reference="REF001")
    with pytest.raises(ValidationError):
        step(shop, "post", returned("bkash", ".2"), wallet_reference="REF002")
    with pytest.raises(ValidationError):
        step(shop, "post", returned("nagad", ".1"), wallet_reference="REF003")
    with pytest.raises(ValidationError):
        step(shop, "post", returned("bank", ".6"))
    assert totals(shop)["bkash"] == 11


def test_invalid_wallet_and_disabled(shop, counter, settings):
    for fields in ({"wallet_amount": "11"}, {"wallet_amount": "0"}, {"bank": "2"}):
        with pytest.raises(ValidationError):
            receive(shop, counter, **fields)
    settings.SHOP_WALLETS_ENABLED = False
    with pytest.raises(ValidationError):
        receive(shop, counter)
    assert not Receipt.objects.exists() and not WalletEntry.objects.exists()


def request_data(counter):
    return sale(counter[0], counter[1], cash="0", wallet="nagad", wallet_amount="10",
                wallet_reference="REF-123", wallet_fee="0.40")


def test_wait_for_owner_and_print(client, shop, counter):
    from apps.pos.operations import operate
    base = login(client, shop)
    args = [shop[1].pk, shop[2].pk]
    url = reverse("pos-wallets", args=args)
    api = reverse("pos-command", args=[*args, "checkout"])
    data = request_data(counter)
    first = client.post(api, data, content_type="application/json")
    assert first.status_code == 202 and first.json()["url"] == url
    assert first.json() == client.post(api, data, content_type="application/json").json()
    assert totals(shop)["nagad"] == 0 and not Receipt.objects.exists()
    assert Balance.objects.get(variant=counter[1]).qty == 3
    with pytest.raises(ValidationError):
        operate(*context(shop), "close", {"shift": counter[0].pk, "counted": "25"})
    assert b"REF-123" in client.get(url).content
    assert b'data-language-guard' in client.get(url, HTTP_ACCEPT_LANGUAGE="bn").content
    confirm = dict(payment=first.json()["request"], decision="approve")
    assert client.post(url, confirm).status_code == 403
    for _ in range(2):
        assert client.post(url, dict(confirm, verified="on")).status_code == 302
    assert totals(shop)["nagad"] == Decimal("9.60")
    assert len(Receipt.objects.all()) == 1 and WalletEntry.objects.count() == 1
    assert Balance.objects.get(variant=counter[1]).qty == 2
    assert b"Approved" in client.get(url + "?history=1").content
    result = client.post(api, data, content_type="application/json").json()
    assert b"Nagad" in client.get(result["url"]).content
    assert b"9.60" in client.get(base + "cash/?money=1&account=Nagad+wallet").content
    assert b"wallet_reference" in client.get(reverse("book-action", args=[*args, "transfer"])).content


def test_reject_and_permission(shop, counter, manager):
    from django.core.exceptions import PermissionDenied
    from django.http import Http404
    from apps.authentication.models import User
    from apps.tenants.services import open_business
    from apps.tenants.models import Branch
    request = pos.post(*context(shop), "sale", request_data(counter))
    with pytest.raises(PermissionDenied):
        decide(manager, *context(shop)[1:], request.pk, "approve")
    outsider = User.objects.create_user("other@example.invalid")
    other = open_business(outsider, "Other")
    branch = Branch.objects.create(business=other, name="Main")
    with pytest.raises(Http404):
        decide(*context((outsider, other, branch)), request.pk, "approve")
    decide(*context(shop), request.pk, "reject")
    with pytest.raises(ValidationError):
        decide(*context(shop), request.pk, "approve")
    assert not WalletEntry.objects.exists() and not Receipt.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_racing_wallet_reference(shop, counter):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections
    barrier = Barrier(2)

    def submit(index):
        try:
            data = request_data(counter)
            barrier.wait(timeout=12)
            return pos.post(*context(shop), "sale", data).pk
        except ValidationError:
            return None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(value is not None for value in pool.map(submit, range(2))) == 1
    row = WalletRequest.objects.get()
    assert row.status == "pending"
    decide(*context(shop), row.pk, "approve")
    assert Receipt.objects.count() == WalletEntry.objects.count() == 1


def test_cashier_cannot_self_approve_and_revocation_is_checked(shop, counter, client):
    from django.core.exceptions import PermissionDenied
    from apps.authentication.models import User
    from apps.pos.operations import operate
    from apps.tenants.models import Membership, Role, BranchAccess
    from tests.warehouse_fixtures import assign_existing

    actor = User.objects.create_user("wallet.staff@example.invalid")
    role = Role.objects.create(business=shop[1], name="Cashier", grants=["pos.sell"])
    member = Membership.objects.create(business=shop[1], user=actor, role=role)
    assign_existing(BranchAccess.objects.create(business=shop[1], membership=member, branch=shop[2]))
    register = operate(*context(shop), "register", {"name": "Till two", "warehouse": shop[3].pk})
    args = (actor, *context(shop)[1:])
    shift = operate(*args, "open", {"register": register.pk, "opening": "0"})
    data = dict(request_data(counter), shift=shift.pk)
    pending = pos.post(*args, "sale", data)
    with pytest.raises(PermissionDenied):
        decide(*args, pending.pk, "approve")
    role.grants = []
    role.save(update_fields=["grants"])
    with pytest.raises(PermissionDenied):
        decide(*context(shop), pending.pk, "approve")
    assert not Receipt.objects.exists()
    role.grants = ["pos.sell"]
    role.save(update_fields=["grants"])
    approved_request = decide(*context(shop), pending.pk, "approve")
    assert approved_request.document.actor == actor and approved_request.reviewer == shop[0]
    assert not totals(shop)["wallet_mismatch"]
    login(client, shop, actor)
    history = client.get(reverse("pos-wallets", args=[shop[1].pk, shop[2].pk]), {"history": "1"})
    assert b"REF-123" in history.content and b"/invoice/" not in history.content


def test_wallet_fee_and_return_cannot_bypass_controls(shop, counter, manager):
    from django.core.exceptions import PermissionDenied
    from apps.subscriptions.models import PlatformSettings
    request = pos.post(*context(shop), "sale", request_data(counter))
    PlatformSettings.objects.update(maintenance=True)
    with pytest.raises(PermissionDenied):
        decide(*context(shop), request.pk, "approve")
    PlatformSettings.objects.update(maintenance=False)
    receipt = decide(*context(shop), request.pk, "approve").document.receipt
    assert not totals(shop)["wallet_mismatch"]
    req = approved(shop, manager, "sale_return", [line(counter[1], ".5")],
                   source=receipt.document_id, payout="nagad")
    with pytest.raises(ValidationError):
        step(shop, "post", req, wallet_reference="REF-123")
    step(shop, "post", req, wallet_reference="BACK100")
    assert totals(shop)["nagad"] == Decimal("4.60")
    assert not totals(shop)["wallet_mismatch"]
    assert dict(reports(shop, "dashboard")[0]["rows"])["Net profit"] == Decimal("2.60")
