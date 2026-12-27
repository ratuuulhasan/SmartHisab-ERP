"""P22-08-R1A. Only synthetic records on disposable PostgreSQL."""
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import pytest
from django.db import connection

from apps.subscriptions import billing, portability
from apps.subscriptions.models import Event
from apps.tenants.models import Membership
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


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("streamed", [False, True])
def test_revocation_between_snapshot_and_delivery(client, monkeypatch, streamed):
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
    assert response.status_code == 404
    assert not Membership.objects.get(business=business, user=owner).active
    assert "Content-Disposition" not in response and b"PRIVATE-REFERENCE" not in response.content
    assert len(prepared) == 1 and prepared[0].streaming is streamed
    if streamed:
        assert prepared[0].closed
    assert not Event.objects.filter(business=business, action="workspace.export").exists()


def test_export_schema_matches_review_copy():
    from scripts.export_review import inventory

    path = Path(__file__).resolve().parents[1] / "docs" / "UI_33_EXPORT_FIELDS.csv"
    assert inventory() == path.read_text(encoding="utf-8")
