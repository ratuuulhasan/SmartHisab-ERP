from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from io import BytesIO
from threading import Barrier
from unittest.mock import patch
from uuid import uuid4

import pytest
from tests.mfa_fixtures import verified_session
from PIL import Image
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import connections
from django.utils import timezone

from apps.subscriptions import analytics, billing
from apps.subscriptions.models import ConfirmedRefund, Event, Ticket
from apps.tenants.services import open_business
from apps.website.services import change
from tests.test_subscriptions import make_shop, select, set_end

pytestmark = pytest.mark.django_db


def upload():
    image = BytesIO()
    Image.new("RGB", (4, 4)).save(image, "JPEG")
    return SimpleUploadedFile("private.jpg", image.getvalue() + b"metadata")


def test_private_ticket_roundtrip(client):
    admin, user, shop, _ = make_shop()
    other = open_business(user, "Other")
    select(client, user, shop)
    base = f"/billing/{shop.pk}/"
    data = dict(subject="Private case", body="Details", category="billing", priority="urgent")
    client.post(base+"ticket/", dict(data, attachment=SimpleUploadedFile("bad.png", b"<script>")))
    assert not Ticket.objects.exists()
    assert client.post(base+"ticket/", dict(data, attachment=upload())).status_code == 302
    ticket = Ticket.objects.get()
    path = base+f"tickets/{ticket.pk}/"
    link = path+f"file/{ticket.reply_set.get().pk}/"
    assert link.encode() in client.get(path).content
    response = client.get(link)
    assert response.content.startswith(b"\x89PNG") and b"metadata" not in response.content
    assert "no-store" in response["Cache-Control"]
    assert client.get(link.replace(base+"tickets/", "/platform/ticket/")).status_code == 403
    select(client, user, other)
    assert client.get(link).status_code == 403
    assert client.get(link.replace(base, f"/billing/{other.pk}/")).status_code == 404
    verified_session(client, admin)
    assert b"Private case" in client.get("/platform/support/?priority=urgent").content
    assert b"Private case" not in client.get("/platform/support/?category=technical").content
    assert client.get(link.replace(base+"tickets/", "/platform/ticket/")).status_code == 200
    assert client.post(f"/platform/ticket/{ticket.pk}/", {"body": "Answer", "attachment": upload()}).status_code == 302
    select(client, user, shop)
    assert b"Platform support" in client.get(path).content
    assert client.post(path, {"close": "1"}).status_code == 302
    client.post(path, {"body": "Too late"})
    assert ticket.reply_set.count() == 2


def test_public_help_publication_and_search(client):
    admin, owner, _, _ = make_shop()
    values = dict(version="0", title="Scanner instructions", body="Unique instructions", position=1)
    with pytest.raises(PermissionDenied):
        change(owner, "en", "guide", "scanner", "save", values, {})
    change(admin, "en", "guide", "scanner", "save", values, {})
    assert b"Unique instructions" not in client.get("/help/").content
    change(admin, "en", "guide", "scanner", "publish", {"version": "1"}, {})
    assert b"Unique instructions" in client.get("/help/?q=SCANNER").content
    assert b"Unique instructions" not in client.get("/help/?q=printing").content
    assert b"How do I print receipts?" in client.get("/faq/?q=58").content
    assert b"How do I print receipts?" not in client.get("/faq/?q=zzzzz").content


def test_revenue_net_recurring_and_refund_limits(client):
    admin, user, shop, edition = make_shop(setup_fee=Decimal("20"))
    select(client, user, shop)
    for path in ("support/", "analytics/", "analytics/refund/"):
        assert client.get("/platform/"+path).status_code == 403
    assert analytics.report(admin)["trials"] == 1
    set_end(shop, timezone.now()-timedelta(days=4))
    assert analytics.report(admin)["expired"] == 1
    price = edition.price_set.get(months=12)
    invoice = billing.issue(user, shop.pk, price.pk, uuid4())
    assert dict(analytics.report(admin)["totals"])["BDT"]["outstanding"] == invoice.total
    def submit(reference):
        return billing.submit(user, shop.pk, invoice.pk, reference, invoice.total, invoice.currency)
    billing.review(admin, submit("failed").pk, False, "No match")
    receipt = submit("success")
    billing.review(admin, receipt.pk, True, "Matched")
    verified_session(client, admin)
    values = dict(payment=receipt.pk, reference="REF-32", amount="10.00", confirmed="on")
    for _ in range(2):
        assert client.post("/platform/analytics/refund/", values).status_code == 302
    assert ConfirmedRefund.objects.count() == 1
    assert Event.objects.filter(action="subscription.refund_recorded").count() == 1
    with pytest.raises(ValidationError):
        analytics.record_refund(admin, receipt.pk, "extra", invoice.total, True)
    data = analytics.report(admin)
    assert data["new"] == data["active"] == data["failed"] == 1
    cash = dict(data["totals"])["BDT"]
    assert cash["mrr"] == 75 and cash["arr"] == 900 and cash["net"] == 910
    assert dict(data["segments"])["Plan", "Merchants", "BDT"]["net"] == 910
    summary = client.get("/platform/analytics/").content
    assert b"910.00" in summary
    assert b"Estimated customer churn" in summary and b"Historical suspensions are unavailable" in summary
    invoice = billing.issue(user, shop.pk, price.pk, uuid4())
    billing.review(admin, submit("renewed").pk, True, "Matched")
    data = analytics.report(admin)
    assert data["renewals"] == 1 and dict(data["totals"])["BDT"]["mrr"] == 75


@pytest.mark.django_db(transaction=True)
def test_refund_race_and_lapsed_cohort():
    admin, user, shop, edition = make_shop()
    set_end(shop, timezone.now()-timedelta(days=1))
    assert analytics.report(admin)["grace"] == 1
    price = edition.price_set.get(months=1)
    invoice = billing.issue(user, shop.pk, price.pk, uuid4())
    receipt = billing.submit(user, shop.pk, invoice.pk, "race", invoice.total, invoice.currency)
    billing.review(admin, receipt.pk, True, "Verified")
    barrier = Barrier(2)

    def attempt(reference):
        try:
            barrier.wait(timeout=10)
            analytics.record_refund(admin, receipt.pk, reference, Decimal("60"), True)
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(attempt, ["one", "two"])) == 1
    invoice.refresh_from_db()
    with patch("apps.subscriptions.analytics.timezone.now", return_value=invoice.coverage.ends+timedelta(days=5)):
        data = analytics.report(admin)
    assert data["expired"] == data["lost"] == data["opening"] == 1
    assert data["churn"] == 100 and not data["active"]
