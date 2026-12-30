"""Phase 22.8 release checks run via --release-gates. See docs/PHASE_22_FINAL_REPORT.md."""
import base64
import json
from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone

from apps.subscriptions import billing
from apps.subscriptions.models import Event, Ticket
from tests.mfa_fixtures import verified_session
from apps.tenants.services import open_business
from tests.test_manual_checkout import checkout, proof
from tests.test_subscriptions import make_shop, select, set_end
from tests.test_support_analytics import upload

pytestmark = pytest.mark.django_db


@pytest.fixture
def audited_export(client):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")
    admin, owner, shop, invoice = checkout()
    payment = billing.submit(owner, shop.pk, invoice.pk, "TEST-ONLY", invoice.total,
                             invoice.currency, method="bank", evidence=proof())
    billing.review(admin, payment.pk, True, "synthetic internal review")
    payment.refresh_from_db()
    assert payment.status == "verified" and payment.evidence and payment.reason
    select(client, owner, shop)
    assert client.get(f"/platform/proof/{payment.pk}/").status_code == 403
    assert payment.reason.encode() not in client.get(f"/billing/{shop.pk}/").content
    export = client.get(f"/billing/{shop.pk}/export/")
    assert export.status_code == 200 and "no-store" in export["Cache-Control"]
    rows = export.json()["tables"]["subscriptions.Payment"]
    assert len(rows) == 1 and rows[0]["id"] == payment.pk and rows[0]["status"] == "verified"
    return export.content, payment


def test_platform_proof_stays_private(audited_export):
    content, payment = audited_export
    included = base64.b64encode(payment.evidence) in content
    assert not included, "Owner export contains normalized payment proof"


def test_operator_verification_note_stays_private(audited_export):
    content, payment = audited_export
    included = payment.reason.encode() in content
    assert not included, "Owner export contains operator verification note"


@pytest.mark.parametrize("streamed", [False, True])
@pytest.mark.parametrize("decision", ["pending", "verified", "rejected"])
def test_owner_payment_projection(client, monkeypatch, streamed, decision):
    admin, owner, shop, invoice = checkout()
    other = open_business(owner, "Separate company")
    other_bill = billing.issue(owner, other.pk, invoice.price_id, uuid4())
    billing.submit(owner, other.pk, other_bill.pk, "OTHER-SHOP", other_bill.total, other_bill.currency)
    payment = billing.submit(owner, shop.pk, invoice.pk, "OWN-REF", invoice.total,
                             invoice.currency, method="bank", evidence=proof())
    if decision != "pending":
        billing.review(admin, payment.pk, decision == "verified",
                       "Public rejection" if decision == "rejected" else "Private matched deposit")
    payment.refresh_from_db()
    assert payment.status == decision
    select(client, owner, shop)
    assert client.get(f"/billing/{other.pk}/export/").status_code == 403
    if streamed:
        monkeypatch.setattr("apps.accounting.exports.BUFFER_LIMIT", 1)
    export = client.get(f"/billing/{shop.pk}/export/")
    assert export.status_code == 200 and export.streaming is streamed
    assert "no-store" in export["Cache-Control"]
    content = b"".join(export.streaming_content) if streamed else export.content
    assert b"Private matched deposit" not in content and b"OTHER-SHOP" not in content
    rows = json.loads(content)["tables"]["subscriptions.Payment"]
    assert len(rows) == 1 and rows[0]["id"] == payment.pk
    assert rows[0]["reference"] == "OWN-REF" and rows[0]["status"] == decision
    assert not {"evidence", "evidence_hash", "owner_reason"}.intersection(rows[0])
    assert rows[0]["reason"] == ("Public rejection" if decision == "rejected" else "")
    assert Event.objects.filter(business=shop, action="workspace.export").count() == 1
    verified_session(client, admin)
    proof_response = client.get(f"/platform/proof/{payment.pk}/")
    assert proof_response.status_code == 200 and "no-store" in proof_response["Cache-Control"]
    assert proof_response.content == bytes(payment.evidence)
    assert Event.objects.filter(business=shop, action="payment.proof_view").count() == 1


@pytest.mark.parametrize("permitted", [False, True])
def test_expired_owner_ticket_export(client, permitted):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")
    _, owner, shop, _ = make_shop(expired_export=permitted, expired_read=False)
    other = open_business(owner, "Separate business")
    for business in (other, shop):
        select(client, owner, business)
        data = dict(category="billing", priority="normal", subject=str(uuid4()),
                    body=f"private ticket {business.pk}", attachment=upload())
        assert client.post(f"/billing/{business.pk}/ticket/", data).status_code == 302
    reply = Ticket.objects.get(business=shop).reply_set.get()
    set_end(shop, timezone.now() - timedelta(days=3))
    export = client.get(f"/billing/{shop.pk}/export/")
    assert export.status_code == (200 if permitted else 403)
    if permitted:
        rows = export.json()["tables"]["subscriptions.Reply"]
        assert [row["id"] for row in rows] == [reply.pk]
        assert base64.b64decode(rows[0]["attachment"]["base64"]) == reply.attachment


@pytest.mark.parametrize("loss", ["demotion", "disabled", "expired"])
def test_private_proof_rechecks_existing_session(client, loss):
    from django.contrib.sessions.models import Session

    admin, owner, shop, invoice = checkout()
    payment = billing.submit(owner, shop.pk, invoice.pk, "PRIVATE-TEST", invoice.total,
                             invoice.currency, method="bank", evidence=proof())
    verified_session(client, admin)
    path = f"/platform/proof/{payment.pk}/"
    events = Event.objects.filter(business=shop, action="payment.proof_view")
    response = client.get(path)
    assert response.status_code == 200 and response.content == bytes(payment.evidence)
    assert "sandbox" in response["Content-Security-Policy"]
    assert response["X-Content-Type-Options"] == "nosniff"
    assert events.count() == 1
    if loss == "expired":
        assert Session.objects.filter(pk=client.session.session_key).update(
            expire_date=timezone.now() - timedelta(seconds=1)
        ) == 1
    elif loss == "disabled":
        admin.is_active = False
        admin.save(update_fields=["is_active"])
    else:
        admin.is_superuser = False
        admin.is_staff = True
        admin.save(update_fields=["is_superuser", "is_staff"])

    denied = client.get(path)
    assert denied.status_code in (302, 403)
    assert bytes(payment.evidence) not in denied.content
    assert events.count() == 1
    for result in (response, denied):
        assert {"private", "no-store"} <= set(result["Cache-Control"].split(", "))
        assert "noindex" in result["X-Robots-Tag"]
