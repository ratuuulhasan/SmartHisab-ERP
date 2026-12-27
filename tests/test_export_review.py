"""P22-08-R1A. Only synthetic records on disposable PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path

import pytest
from django.db import connection

from apps.subscriptions import billing, portability
from apps.subscriptions.models import Account, Event
from apps.tenants.models import Branch, Membership, Warehouse
from apps.tenants.services import open_business
from tests.mfa_fixtures import verified_session
from tests.test_manual_checkout import checkout, proof
from tests.test_subscriptions import select
from tests.test_trading import shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def test_all_staff_grants_do_not_confer_owner_export(client, shop, staff):
    _, business, *_ = shop
    member, _, _ = staff
    select(client, member.user, business)
    assert client.session["business"] == business.pk
    response = client.get(f"/billing/{business.pk}/export/")
    assert response.status_code == 404
    assert "Content-Disposition" not in response
    assert not Event.objects.filter(business=business, action="workspace.export").exists()


@pytest.mark.parametrize("principal", ["unrelated", "platform", "inactive", "other-selected"])
def test_private_export_requires_current_active_ownership(client, principal):
    operator, owner, business, invoice = checkout()
    billing.submit(owner, business.pk, invoice.pk, "PRIVATE-REFERENCE", invoice.total,
                   invoice.currency, method="bank", evidence=proof())
    if principal == "platform":
        verified_session(client, operator)
    elif principal == "unrelated":
        from apps.authentication.models import User
        other = User.objects.create_user("other@example.invalid")
        select(client, other, open_business(other, "Independent"))
    elif principal == "other-selected":
        select(client, owner, open_business(owner, "Second shop"))
    else:
        select(client, owner, business)
        assert Membership.objects.filter(business=business, user=owner).update(active=False) == 1

    response = client.get(f"/billing/{business.pk}/export/")
    assert response.status_code in (403, 404)
    assert "Content-Disposition" not in response and not response.streaming
    assert b"PRIVATE-REFERENCE" not in response.content
    assert not Event.objects.filter(business=business, action="workspace.export").exists()


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("loss", ["membership", "subscription"])
@pytest.mark.parametrize("streamed", [False, True])
def test_revocation_between_snapshot_and_delivery(client, monkeypatch, streamed, loss):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")
    _, owner, business, invoice = checkout()
    billing.submit(owner, business.pk, invoice.pk, "PRIVATE-REFERENCE", invoice.total,
                   invoice.currency, method="bank", evidence=proof())
    select(client, owner, business)
    if streamed:
        monkeypatch.setattr("apps.accounting.exports.BUFFER_LIMIT", 1)
    prepared = []
    download = portability.download
    lock = billing.lock_business

    def capture(*args):
        response = download(*args)
        prepared.append(response)
        return response

    def deactivate(pk):
        try:
            if loss == "subscription":
                return Account.objects.filter(business_id=pk, cancelled=False).update(cancelled=True)
            return Membership.objects.filter(business_id=pk, user_id=owner.pk, active=True).update(active=False)
        finally:
            connection.close()

    def revoke(pk):
        # Deterministic handoff after the read-only snapshot, before the real access recheck.
        assert len(prepared) == 1 and pk == business.pk
        with ThreadPoolExecutor(max_workers=1) as worker:
            assert worker.submit(deactivate, pk).result(timeout=10) == 1
        return lock(pk)

    monkeypatch.setattr(portability, "download", capture)
    monkeypatch.setattr(billing, "lock_business", revoke)
    response = client.get(f"/billing/{business.pk}/export/")
    if loss == "subscription":
        assert Account.objects.get(business=business).cancelled
        assert Membership.objects.get(business=business, user=owner).active
        assert response.status_code == 403
    else:
        assert not Membership.objects.get(business=business, user=owner).active
        assert response.status_code == 404
    assert "Content-Disposition" not in response and b"PRIVATE-REFERENCE" not in response.content
    assert len(prepared) == 1 and prepared[0].streaming is streamed
    if streamed:
        assert prepared[0].closed
    assert not Event.objects.filter(business=business, action="workspace.export").exists()


@pytest.mark.parametrize("streamed", [False, True])
def test_switch_scopes_legacy_export_and_audit(client, shop, staff, monkeypatch, streamed):
    owner, first, branch, warehouse, *_ = shop
    member, restricted, _ = staff
    second = open_business(owner, "Independent outlet")
    outlet = Branch.objects.create(business=second, name="Second branch")
    depot = Warehouse.objects.create(business=second, branch=outlet, name="Second warehouse")
    if streamed:
        monkeypatch.setattr("apps.accounting.exports.BUFFER_LIMIT", 1)

    select(client, owner, first)
    for business, location, warehouses in (
        (first, branch, {warehouse.pk, restricted.pk}), (second, outlet, {depot.pk})
    ):
        if business == second:
            assert client.post("/switch/business/", {"id": second.pk}).status_code == 302
            assert client.get(f"/billing/{first.pk}/export/").status_code == 403
        response = client.get(f"/billing/{business.pk}/export/")
        assert response.status_code == 200 and response.streaming is streamed
        assert "no-store" in response["Cache-Control"]
        raw = b"".join(response.streaming_content) if streamed else response.content
        data = json.loads(raw)
        assert data["business"] == business.name
        assert data["branches"] == [{"id": location.pk, "name": location.name}]
        assert {row["id"] for row in data["warehouses"]} == warehouses
        emails = {owner.email}
        if business == first:
            emails.add(member.user.email)
            assert [row["id"] for row in data["roles"]] == [member.role_id]
            assert data["branch_access"] == [{"membership_id": member.pk, "branch_id": branch.pk}]
            assert data["warehouse_access"] == [{"assignment__membership_id": member.pk,
                                                  "branch_id": branch.pk, "warehouse_id": warehouse.pk}]
        else:
            assert data["roles"] == data["branch_access"] == data["warehouse_access"] == []
            assert member.user.email.encode() not in raw
        assert {row["user__email"] for row in data["memberships"]} == emails
    events = Event.objects.filter(action="workspace.export").order_by("pk")
    assert list(events.values_list("business_id", "actor_id")) == [(first.pk, owner.pk), (second.pk, owner.pk)]


def test_export_schema_matches_review_copy():
    from scripts.export_review import inventory

    path = Path(__file__).resolve().parents[1] / "docs" / "UI_33_EXPORT_FIELDS.csv"
    assert inventory() == path.read_text(encoding="utf-8")
