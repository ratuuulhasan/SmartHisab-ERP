"""Phase 22.8 release checks run via --release-gates. See docs/PHASE_22_FINAL_REPORT.md."""
import base64
from datetime import timedelta
from uuid import uuid4

import pytest
from django.db import connection
from django.utils import timezone

from apps.subscriptions import billing
from apps.subscriptions.models import Ticket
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
