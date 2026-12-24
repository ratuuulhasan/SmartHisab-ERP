from datetime import timedelta
from decimal import Decimal
from io import BytesIO
from uuid import uuid4

import pytest
from tests.mfa_fixtures import verified_session
from PIL import Image
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.subscriptions import billing
from apps.subscriptions.models import Coupon, Coverage, Event, Invoice, Payment, PlatformSettings
from apps.tenants.services import open_business
from tests.test_subscriptions import make_shop, select

pytestmark = pytest.mark.django_db


def proof():
    output = BytesIO()
    Image.new("RGB", (10, 10), "red").save(output, "JPEG")
    return SimpleUploadedFile("proof.jpg", output.getvalue(), "image/jpeg")


def checkout():
    admin, user, shop, edition = make_shop(setup_fee=Decimal("15.00"))
    PlatformSettings.objects.update(bank_instructions="Branch A", mobile_instructions="Transfer here")
    price = edition.price_set.get(months=1)
    Coupon.objects.create(code="SAVE", percent=10, ends=timezone.now() + timedelta(days=1))
    key = uuid4()
    invoice = billing.issue(user, shop.pk, price.pk, key, "save")
    assert billing.issue(user, shop.pk, price.pk, key, "SAVE") == invoice
    assert invoice.total == Decimal("104.95") and invoice.discount == Decimal("10.00")
    return admin, user, shop, invoice


def test_statement_review_and_documents(client):
    admin, user, shop, invoice = checkout()
    select(client, user, shop)
    url = f"/billing/{shop.pk}/receipt/{invoice.pk}/"
    docs = f"/billing/{shop.pk}/documents/{invoice.pk}/"
    page = client.get(url)
    assert b"Branch A" in page.content and not page.context["form"].is_bound
    assert page.context["form"]["amount"].value() == invoice.total
    assert b"104.95" in client.get(docs + "invoice/").content
    data = dict(method="bank", reference=" abc-1 ", amount="104.95", currency="BDT")
    for _ in range(2):
        assert client.post(url, dict(data, evidence=proof())).status_code == 302
    payment = Payment.objects.get()
    assert payment.reference == "ABC-1" and payment.status == "pending"
    assert client.get(docs + "receipt/").status_code == 404
    review = f"/platform/verify/{payment.pk}/"
    image = f"/platform/proof/{payment.pk}/"
    assert client.get(image).status_code == client.get(review).status_code == 403
    user.is_superuser = True
    with pytest.raises(PermissionDenied):
        billing.review(user, payment.pk, True, "Self")
    # The simulated self-review privilege was never persisted. Login must
    # capture the actual owner role, or the session guard invalidates it.
    user.refresh_from_db()
    assert not user.is_superuser
    verified_session(client, admin)
    client.post("/language/setlang/", {"language": "bn", "next": review})
    screen = client.get(review).content.decode()
    assert 'value="approve">পেমেন্ট অনুমোদন করুন' in screen
    assert 'value="reject">পেমেন্ট বাতিল করুন' in screen
    client.post("/language/setlang/", {"language": "en", "next": review})
    response = client.get(image)
    assert response.content.startswith(b"\x89PNG") and "no-store" in response["Cache-Control"]
    for _ in range(2):
        assert client.post(review, {"decision": "approve", "reason": "private statement"}).status_code == 302
    assert Event.objects.filter(action="payment.verified").count() == 1
    assert Coverage.objects.filter(kind="paid").count() == 1
    select(client, user, shop)
    receipt = client.get(docs + "receipt/")
    assert receipt.status_code == 200
    assert b"ABC-1" in receipt.content and "attachment" in receipt["Content-Disposition"]
    assert b"private statement" not in client.get(f"/billing/{shop.pk}/").content
    renewal = billing.issue(user, shop.pk, invoice.price_id, uuid4())
    assert renewal.setup_fee == 0 and renewal.total == Decimal("99.95")
    with pytest.raises(IntegrityError), transaction.atomic():
        Invoice.objects.filter(pk=invoice.pk).update(setup_fee=0)


def test_duplicate_evidence_and_reference_rollback():
    admin, user, shop, invoice = checkout()
    def submit(inv, ref):
        return billing.submit(user, shop.pk, inv.pk, ref, inv.total, inv.currency, method="mobile", evidence=proof())
    first = submit(invoice, "A1")
    billing.review(admin, first.pk, True, "Matched")
    next_invoice = billing.issue(user, shop.pk, invoice.price_id, uuid4())
    with pytest.raises(ValidationError):
        submit(next_invoice, "a1")
    duplicate = submit(next_invoice, "A2")
    with pytest.raises(ValidationError):
        billing.review(admin, duplicate.pk, True, "Same image")
    assert Coverage.objects.filter(kind="paid").count() == 1
    next_invoice.refresh_from_db()
    assert next_invoice.status == "open"
    billing.review(admin, duplicate.pk, False, "Duplicate proof")
    assert submit(next_invoice, "A3").status == "pending"


def test_disabled_methods_upload_and_tenant_scope(client):
    admin, user, shop, invoice = checkout()
    select(client, user, shop)
    url = f"/billing/{shop.pk}/receipt/{invoice.pk}/"
    data = dict(method="bank", amount=invoice.total, currency="BDT", reference="BANK")
    for payload in (dict(evidence=SimpleUploadedFile("x.png", b"<script>")), dict(method="manual"),
                    dict(amount="1.00"), dict(currency="USD")):
        client.post(url, {**data, **payload})
    PlatformSettings.objects.update(bank_instructions="")
    client.post(url, data)
    assert not Payment.objects.exists()
    other = open_business(user, "Another shop")
    select(client, user, other)
    assert client.post(url, data).status_code == 403
    assert client.get(f"/billing/{other.pk}/documents/{invoice.pk}/invoice/").status_code == 404
    assert not Payment.objects.exists()
