from io import BytesIO
from datetime import timedelta
from zipfile import ZipFile

import pytest
from django.core.exceptions import ValidationError
from django.core.files.uploadedfile import SimpleUploadedFile
from django.urls import reverse
from django.utils import timezone

from apps.catalogue.imports import read_rows
from apps.catalogue.models import ProductImage
from apps.catalogue.services import image_bytes
from apps.integrations.models import Job, Mapping
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from apps.authentication.models import User
from tests.test_catalogue import shops, create
from tests.test_integrations import setup, webhook
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


def test_publication_rechecks_destination_and_disabled_job(shop):
    from django.http import Http404
    from apps.integrations.models import Connection, MockObject
    from apps.integrations.services import enqueue, execute, publish
    ctx, connection = setup(shop, "woo")
    branch = Branch.objects.create(business=shop[1], name="Other outlet")
    other = Connection.objects.create(branch=branch, operator=shop[0], provider="woo")
    product = shop[5][0].product_id
    with pytest.raises(Http404):
        publish(ctx, other, product)
    job = enqueue(connection, shop[0], "publication", "publish", {"id":product})
    Connection.objects.filter(pk=connection.pk).update(enabled=False)
    with pytest.raises(Http404):
        execute(job)
    assert not MockObject.objects.exists()


def test_message_reconciliation_refreshes_grants(shop):
    from django.core.exceptions import PermissionDenied
    from apps.integrations.services import reconcile_message, scope
    user = User.objects.create_user("operator@example.invalid")
    role = Role.objects.create(business=shop[1], name="Operator", grants=["integrations.manage","messaging.send"])
    member = Membership.objects.create(business=shop[1], user=user, role=role)
    BranchAccess.objects.create(business=shop[1], membership=member, branch=shop[2])
    session = {"business":shop[1].pk,"branch":shop[2].pk}
    ctx = scope(user, session, shop[1].pk, shop[2].pk)
    role.grants = ["integrations.manage"]
    role.save()
    with pytest.raises(PermissionDenied):
        reconcile_message(ctx, 1, "ticket", True)

def test_publication_excludes_expired_branch_stock(shop):
    from apps.integrations.services import publish
    from tests.test_industry import config, rule
    from tests.test_trading import command, line
    config(shop, "grocery", ["trace_stock"])
    v = shop[5][0]
    rule(shop, v, "batch")
    today = timezone.localdate()
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(v, 5, 1)],
            tracking=f"A|OLD|3|{today-timedelta(days=1)}\nA|CURRENT|2|{today}")
    ctx, connection = setup(shop, "woo")
    publish(ctx, connection, v.product_id)
    assert Mapping.objects.get(connection=connection, kind="product").snapshot["stock_quantity"] == 2

def test_private_image_reauthorized_after_business_switch(shops, client):
    _, first, second = shops
    product = create(client, first)
    image = ProductImage.objects.create(business=first, product=product, jpeg=b"private fixture", alt="Test")
    url = reverse("catalogue-image", args=[first.pk, image.pk])
    response = client.get(url)
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    client.post("/switch/business/", {"id":second.pk})
    assert client.get(url).status_code in (403, 404)
    assert client.get(reverse("catalogue-image", args=[second.pk, image.pk])).status_code == 404


def test_mapping_revocation_and_branch_scope(shop, client):
    _, connection = setup(shop, "woo")
    row = Mapping.objects.create(connection=connection, kind="customer", local="1", remote="7")
    user = User.objects.create_user("reviewer@example.invalid")
    role = Role.objects.create(business=shop[1], name="Reviewer", grants=["integrations.manage"])
    member = Membership.objects.create(user=user, business=shop[1], role=role)
    other = Branch.objects.create(business=shop[1], name="Second")
    for branch in (shop[2], other):
        assign_existing(BranchAccess.objects.create(business=shop[1], membership=member, branch=branch))
    client.force_login(user)
    client.post("/switch/business/", {"id":shop[1].pk})
    assert client.post("/switch/branch/", {"business":shop[1].pk, "id":other.pk}).status_code == 302
    def url(branch):
        return reverse("integration-mapping", args=[shop[1].pk, branch.pk, row.pk])
    assert client.get(url(other)).status_code == 404
    assert client.get(url(shop[2])).status_code == 403
    assert client.post("/switch/branch/", {"business":shop[1].pk, "id":shop[2].pk}).status_code == 302
    assert client.get(url(shop[2])).status_code == 200
    role.grants = []
    role.save()
    assert client.get(url(shop[2])).status_code == 403


def test_upload_allowlist_and_archive_validation():
    with pytest.raises(ValidationError):
        image_bytes(SimpleUploadedFile("item.jpg", b"invalid image", content_type="image/jpeg"))
    for part in ("xl/VBAPROJECT.bin", "xl/EXTERNALLINKS/link.xml", "xl/WORKBOOK.xml"):
        stream = BytesIO()
        with ZipFile(stream, "w") as archive:
            archive.writestr("xl/workbook.xml", "fixture")
            archive.writestr(part, "fixture")
        with pytest.raises(ValidationError, match="unique|macros"):
            list(read_rows(SimpleUploadedFile("items.xlsx", stream.getvalue())))


def test_webhook_rejection_before_queue(shop, client, monkeypatch):
    _, connection = setup(shop, "payment")
    url = reverse("integration-webhook", args=["payment", connection.public_id])
    monkeypatch.setenv("INTEGRATION_WEBHOOK_"+connection.public_id.hex.upper(), "fixture-secret")
    assert client.post(url, b"{}", content_type="application/json",
                       HTTP_STRIPE_SIGNATURE="t=invalid,v1=bad").status_code == 403
    assert client.post(url, b"x"*262145, content_type="application/json").status_code == 413
    event = {"id":"evt_invalid","type":"payment_intent.succeeded","livemode":False,
             "data":{"object":{"id":"invalid reference","object":"payment_intent","status":"succeeded",
                               "amount_received":100,"currency":"bdt"}}}
    assert webhook(client, monkeypatch, connection, event).status_code == 400
    assert not Job.objects.filter(connection=connection).exists()
