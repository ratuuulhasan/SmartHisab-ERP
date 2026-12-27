"""Selected-owner JSON v2. Exercise actual workflows with synthetic records."""
import json
from datetime import timedelta

import pytest
from django.utils import timezone

from apps.accounting import recurring
from apps.accounting.models import ExpenseDraft
from apps.pos import services as pos
from apps.pos.wallets import decide
from apps.tenants.services import open_business
from apps.trading.models import StockThreshold
from tests.test_pos import context, counter
from tests.test_recurring import make, payment
from tests.test_shop_wallets import request_data
from tests.test_subscriptions import make_shop, select, set_end
from tests.test_trading import shop

pytestmark = pytest.mark.django_db

COLUMNS = {
    "accounting.ExpenseSchedule": "id business_id branch_id category_id label estimate first_due next_due active",
    "accounting.ExpenseDraft": "id business_id schedule_id due document_id rejected decided_at",
    "trading.StockThreshold": "id business_id warehouse_id product_id minimum",
    "pos.WalletRequest": "id business_id shift_id operation provider status created decided document_id",
}


def download(client, business, streamed):
    response = client.get(f"/billing/{business.pk}/export/")
    assert response.status_code == 200 and response.streaming is streamed
    assert "no-store" in response["Cache-Control"]
    content = b"".join(response.streaming_content) if streamed else response.content
    data = json.loads(content)
    assert data["format_version"] == 2
    return content, data["tables"]


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("state", ["pending", "approved", "rejected"])
def test_selected_owner_projection(client, shop, counter, monkeypatch, streamed, state):
    owner, business, branch, warehouse, _, variants = shop
    make(shop)
    draft = ExpenseDraft.objects.get(business=business)
    wallet = pos.post(*context(shop), "sale", request_data(counter))
    if state != "pending":
        action = "approve" if state == "approved" else "reject"
        recurring.change(*context(shop), action, payment(draft))
        decide(*context(shop), wallet.pk, action)
    if state == "rejected":
        recurring.change(*context(shop), "stop", {"target": draft.schedule_id})
    draft.refresh_from_db()
    wallet.refresh_from_db()
    for variant, minimum in zip(variants, ["0", "1.234567"]):
        StockThreshold.objects.create(business=business, product=variant.product, warehouse=warehouse, minimum=minimum)

    other = open_business(owner, "Another shop")
    select(client, owner, business)
    if streamed:
        monkeypatch.setattr("apps.accounting.exports.BUFFER_LIMIT", 1)
    content, tables = download(client, business, streamed)
    for label, columns in COLUMNS.items():
        assert tables[label]
        for row in tables[label]:
            assert row.keys() == set(columns.split())
            assert row["business_id"] == business.pk
    for private in (draft.key, wallet.key, wallet.digest):
        assert str(private).encode() not in content
    if state != "approved":
        assert wallet.reference.encode() not in content

    schedule, = tables["accounting.ExpenseSchedule"]
    expense, = tables["accounting.ExpenseDraft"]
    request, = tables["pos.WalletRequest"]
    assert schedule["branch_id"] == branch.pk and schedule["estimate"] == "700.00"
    assert schedule["active"] is (state != "rejected")
    assert expense["schedule_id"] == schedule["id"] == draft.schedule_id
    assert expense["rejected"] is (state == "rejected")
    assert request["status"] == state and request["shift_id"] == counter[0].pk
    assert request["operation"] == "sale" and request["provider"] == "nagad"
    assert bool(request["decided"]) == bool(expense["decided_at"]) == (state != "pending")
    assert request["document_id"] == wallet.document_id
    assert expense["document_id"] == draft.document_id
    if state == "approved":
        documents = {row["id"]: row["total"] for row in tables["trading.Document"]}
        assert documents[expense["document_id"]] == "649.25"
        entry, = tables["accounting.WalletEntry"]
        assert entry["document_id"] == request["document_id"]
        assert entry["reference"] == wallet.reference and entry["fee"] == "0.40"
    else:
        assert request["document_id"] is None and expense["document_id"] is None
        assert not tables["accounting.WalletEntry"]
    assert [(r["warehouse_id"], r["product_id"], r["minimum"]) for r in tables["trading.StockThreshold"]] == [
        (warehouse.pk, variants[0].product_id, "0.000000"), (warehouse.pk, variants[1].product_id, "1.234567")
    ]

    select(client, owner, other)
    assert client.get(f"/billing/{business.pk}/export/").status_code == 403
    _, foreign = download(client, other, streamed)
    for label in COLUMNS:
        assert foreign[label] == []


@pytest.mark.parametrize("allowed", [True, False])
def test_expired_export_notice_follows_policy(client, allowed):
    _, owner, business, _ = make_shop(expired_read=False, expired_export=allowed)
    set_end(business, timezone.now() - timedelta(days=3))
    select(client, owner, business)
    for language, message in [("en", "remove copies from shared computers"), ("bn", "কপি রেখে যাবেন না")]:
        page = client.get(f"/billing/{business.pk}/", HTTP_ACCEPT_LANGUAGE=language)
        assert page.status_code == 200
        html = page.content.decode()
        assert (message in html) is allowed
        assert ('aria-describedby="export-privacy"' in html) is allowed
        assert (f'href="/billing/{business.pk}/export/"' in html) is allowed
