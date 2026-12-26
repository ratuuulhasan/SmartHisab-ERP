import base64
import hashlib
import hmac
import json
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from django.db import close_old_connections, connections
from django.urls import reverse
from django.utils import timezone

from apps.integrations import services
from apps.integrations.adapters import Conflict, TemporaryFailure
from apps.integrations.models import Job, Mapping, MockObject
from apps.pos.services import post, outstanding
from apps.tenants.models import Branch
from tests.test_pos import context, counter, sale
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


def setup(shop, provider):
    ctx = services.scope(*context(shop))
    return ctx, services.connect(ctx, provider)


def work(job, expected="done"):
    assert services.run_one()
    job.refresh_from_db()
    assert job.state == expected, job.detail


def webhook(client, monkeypatch, connection, data, *, secret="fixture-secret", stamp=None):
    body = json.dumps(data).encode()
    monkeypatch.setenv("INTEGRATION_WEBHOOK_"+connection.public_id.hex.upper(), "fixture-secret")
    if connection.provider == "woo":
        sig = base64.b64encode(hmac.digest(secret.encode(), body, "sha256")).decode()
        headers = {"X-WC-Webhook-Signature": sig}
    else:
        t = str(stamp or int(time.time()))
        sig = hmac.new(secret.encode(), t.encode()+b"."+body, hashlib.sha256).hexdigest()
        headers = {"Stripe-Signature": f"t={t},v1={sig}"}
    return client.post(reverse("integration-webhook", args=[connection.provider, connection.public_id]),
                       body, content_type="application/json", headers=headers)


def test_woo_sync_order_customer_and_remote_conflict(shop, counter, client, monkeypatch):
    ctx, conn = setup(shop, "woo")
    _, variant, _ = counter
    variant.product.kind = "variable"
    variant.product.save()
    key = uuid4()
    job = services.submit(ctx, "publish", variant.product_id, key)
    assert services.submit(ctx, "publish", variant.product_id, key) == job
    work(job)
    parent = Mapping.objects.get(kind="product")
    variation = Mapping.objects.get(kind="variation")
    assert variation.snapshot["stock_quantity"] == 3 and variation.snapshot["regular_price"] == "10.00"
    services.queue_refresh()
    services.queue_refresh()
    refresh = Job.objects.get(key__startswith="refresh:")
    work(refresh)
    work(services.submit(ctx, "customer", shop[4].pk, uuid4(), "34"))
    data = {"id": 12, "customer_id": 34, "date_modified_gmt": "2026-01-01T00:00:00", "currency": "BDT",
            "status": "processing", "total": "10.00", "billing": {"email": "private@example.invalid"},
            "line_items": [{"product_id": int(parent.remote), "variation_id": int(variation.remote), "quantity": 1}]}
    assert webhook(client, monkeypatch, conn, data, secret="wrong").status_code == 403
    res = webhook(client, monkeypatch, conn, data)
    assert res.status_code == 202 and res.json() == webhook(client, monkeypatch, conn, data).json()
    work(Job.objects.get(pk=res.json()["job"]))
    imported = Mapping.objects.get(kind="order")
    assert imported.snapshot["customer"] == str(shop[4].pk) and "billing" not in imported.snapshot
    earlier = webhook(client, monkeypatch, conn, {**data, "date_modified_gmt": "2025-01-01T00:00:00"})
    work(Job.objects.get(pk=earlier.json()["job"]), "review")
    MockObject.objects.filter(kind="variation").update(payload={})
    work(services.enqueue(conn, shop[0], str(uuid4()), "reconcile", {}), "review")
    work(services.submit(ctx, "publish", variant.product_id, uuid4()), "review")
    client.force_login(shop[0])
    session = client.session
    session.update({"business": ctx.business.pk, "branch": ctx.branch.pk})
    session.save()
    detail = reverse("integration-mapping", args=[ctx.business.pk, ctx.branch.pk, variation.pk])
    digest = client.get(detail).context["digest"]
    assert client.post(detail, {"revision": "obsolete"}).status_code == 409
    assert client.post(detail, {"revision": digest}).status_code == 302
    work(services.submit(ctx, "publish", variant.product_id, uuid4()))


def test_mock_payment_reconciliation_and_courier(shop, counter, client, monkeypatch):
    ctx, payment = setup(shop, "payment")
    setup(shop, "courier")
    shift, v, _ = counter
    receipt = post(*context(shop), "sale", sale(shift, v, cash="0", customer=shop[4].pk))
    work(services.submit(ctx, "payment", receipt.pk, uuid4()))
    work(services.submit(ctx, "shipment", receipt.pk, uuid4()))
    shipment = MockObject.objects.get(kind="shipment")
    shipment.payload["status"] = "delivered"
    shipment.save()
    work(services.enqueue(shipment.connection, shop[0], str(uuid4()), "reconcile", {}))
    assert Mapping.objects.get(kind="shipment").snapshot["status"] == "delivered"
    ref = Mapping.objects.get(kind="payment").remote
    obj = {"object": "payment_intent", "id": ref, "currency": "bdt", "status": "succeeded", "amount_received": 1000}
    data = {"type": "payment_intent.succeeded", "id": "evt_ok", "livemode": False, "data": {"object": obj}}
    assert webhook(client, monkeypatch, payment, data, stamp=1).status_code == 403
    assert webhook(client, monkeypatch, payment, dict(data, livemode=True)).status_code == 400
    res = webhook(client, monkeypatch, payment, data)
    work(Job.objects.get(pk=res.json()["job"]))
    assert Mapping.objects.filter(kind="settlement", remote=ref).exists()
    assert outstanding(receipt) == 10
    obj["amount_received"] = 800
    assert webhook(client, monkeypatch, payment, data).status_code == 409
    res = webhook(client, monkeypatch, payment, dict(data, id="evt_review"))
    work(Job.objects.get(pk=res.json()["job"]), "review")


def test_authorization_retry_and_console(shop, client, monkeypatch):
    ctx, conn = setup(shop, "woo")
    user, business, branch, _, _, (v, _) = shop
    client.force_login(user)
    session = client.session
    session.update({"business": business.pk, "branch": branch.pk})
    session.save()
    url = reverse("integrations", args=[business.pk, branch.pk])
    assert client.get(url).status_code == 200
    second = Branch.objects.create(business=business, name="Other")
    assert client.get(reverse("integrations", args=[business.pk, second.pk])).status_code == 403
    key = uuid4()
    assert client.post(url, {"action": "publish", "provider": "woo", "target": v.product_id, "key": key}).status_code == 302
    job = Job.objects.get(connection=conn)
    with pytest.raises(Conflict):
        services.enqueue(conn, user, str(key), "reconcile", {})
    with monkeypatch.context() as patch:
        def fail(*args):
            raise TemporaryFailure
        patch.setattr(services, "project", fail)
        work(job, "pending")
    assert not services.run_one()
    Job.objects.filter(pk=job.pk).update(ready=timezone.now())
    work(job)
    blocked = services.submit(ctx, "publish", v.product_id, uuid4())
    conn.enabled = False
    conn.save()
    work(blocked, "blocked")


def test_manual_message_evidence(shop):
    from tests.test_engagement import enroll, execute
    ctx, conn = setup(shop, "messaging")
    profile = enroll(shop, email="recipient@example.invalid", email_consent=True)
    template, _ = execute(shop, "template", name="Update", channel="email", body="Hello")
    delivery, _ = execute(shop, "schedule", profile=profile.pk, template=template.pk, due=timezone.now(), key=uuid4())
    with pytest.raises(Conflict):
        services.reconcile_message(ctx, delivery.pk, "case-1", True)
    delivery.state = "uncertain"
    delivery.save()
    services.reconcile_message(ctx, delivery.pk, "case-1", True)
    services.reconcile_message(ctx, delivery.pk, "case-1", True)
    delivery.refresh_from_db()
    assert delivery.state == "sent"
    assert Mapping.objects.get(connection=conn).snapshot == {"state": "sent", "operator": shop[0].pk}


@pytest.mark.django_db(transaction=True)
def test_concurrent_duplicate_then_competing_workers(shop):
    ctx, conn = setup(shop, "woo")
    user, _, _, _, _, (variant, _) = shop
    key = str(uuid4())

    def race(callback):
        gate = Barrier(2)
        def attempt(_):
            close_old_connections()
            try:
                gate.wait(timeout=10)
                return callback()
            finally:
                connections.close_all()
        with ThreadPoolExecutor(max_workers=2) as pool:
            return list(pool.map(attempt, range(2)))

    ids = race(lambda: services.enqueue(conn, user, key, "publish", {"id": variant.product_id}).pk)
    assert ids[0] == ids[1]
    assert sorted(race(services.run_one)) == [False, True]
    assert Job.objects.get(pk=ids[0]).state == "done"
    assert Mapping.objects.count() == MockObject.objects.count() == 1


def test_woo_sizes_refresh_and_signed_order_review(shop, counter, client, monkeypatch):
    from apps.catalogue.models import Attribute, Option, Selection, Variant
    from apps.trading.models import Balance, Document, JournalTransfer, Movement
    from tests.test_reporting import login
    from tests.test_trading import command, line

    ctx, conn = setup(shop, "woo")
    shift, first, _ = counter
    product = first.product
    product.kind = "variable"
    product.save(update_fields=["kind"])
    second = Variant.objects.create(business=shop[1], product=product, sku="SH42", barcode="SH42", combination="42", retail=12)
    size = Attribute.objects.create(business=shop[1], name="Size")
    for variant, label in ((first, "41"), (second, "42")):
        option = Option.objects.create(business=shop[1], attribute=size, name=label)
        Selection.objects.create(business=shop[1], variant=variant, option=option)
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(second, 5, 6)])
    work(services.submit(ctx, "publish", product.pk, uuid4()))
    mapped = Mapping.objects.filter(connection=conn)
    parent = mapped.get(kind="product")
    assert parent.snapshot["attributes"] == [{"name": "Size", "options": ["41", "42"], "variation": True}]
    children = [mapped.get(kind="variation", local=str(v.pk)) for v in (first, second)]
    assert [v.snapshot["stock_quantity"] for v in children] == [3, 5]
    assert [v.snapshot["regular_price"] for v in children] == ["10.00", "12.00"]
    remote_ids = [v.remote for v in children]
    post(*context(shop), "sale", sale(shift, first))
    services.queue_refresh()
    services.queue_refresh()
    work(Job.objects.get(connection=conn, key__startswith="refresh:"))
    for child in children:
        child.refresh_from_db()
        assert child.snapshot == MockObject.objects.get(pk=int(child.remote), connection=conn).payload
    assert [v.remote for v in children] == remote_ids
    assert [v.snapshot["stock_quantity"] for v in children] == [2, 5]

    def books():
        return (Document.objects.count(), JournalTransfer.objects.count(), Movement.objects.count(),
                list(Balance.objects.order_by("pk").values_list("qty", flat=True)))

    before = books()
    item = {"product_id": int(parent.remote), "variation_id": int(children[1].remote), "quantity": 1}
    order = {"id": 92, "customer_id": 0, "date_modified_gmt": "2026-12-01T10:00:00",
             "currency": "BDT", "total": "12.00", "status": "processing", "line_items": [item]}

    def deliver(data):
        response = webhook(client, monkeypatch, conn, data)
        assert response.status_code == 202
        return Job.objects.get(connection=conn, pk=response.json()["job"])

    registered = dict(order, customer_id=74)
    pending = deliver(registered)
    work(pending, "review")
    assert not mapped.filter(kind="order").exists()
    work(services.submit(ctx, "customer", shop[4].pk, uuid4(), "74"))
    login(client, shop)
    url = reverse("integrations", args=[shop[1].pk, shop[2].pk])
    assert client.post(url, {"action": "retry", "provider": "woo", "target": pending.pk,
                             "key": uuid4()}).status_code == 302
    work(pending)
    assert deliver(registered) == pending
    record = mapped.get(kind="order")
    assert record.snapshot["line_items"][0]["local"] == str(second.pk)
    assert record.snapshot["customer"] == str(shop[4].pk)
    work(deliver(dict(registered, status="cancelled")), "review")
    work(deliver(dict(registered, status="completed", date_modified_gmt="2026-12-01T10:01:00")))
    record.refresh_from_db()
    assert record.snapshot["status"] == "completed"
    work(deliver(dict(order, id=93, line_items=[dict(item, product_id=99999)])), "review")
    work(deliver(dict(order, id=94, line_items=[dict(item, variation_id=0)])), "review")
    assert mapped.filter(kind="order").count() == 1
    work(services.enqueue(conn, shop[0], str(uuid4()), "reconcile", {}))
    assert books() == before


def test_woo_guest_simple_order_is_connection_local(shop, counter, client, monkeypatch):
    from apps.tenants.services import open_business

    ctx, conn = setup(shop, "woo")
    work(services.submit(ctx, "publish", counter[1].product_id, uuid4()))
    product = Mapping.objects.get(connection=conn, kind="product")
    data = {"id": 101, "customer_id": 0, "date_modified_gmt": "2026-12-02T10:00:00",
            "currency": "BDT", "total": "10.00", "status": "processing",
            "line_items": [{"product_id": int(product.remote), "variation_id": 0, "quantity": 1}]}
    for business in (shop[1], open_business(shop[0], "Other store")):
        branch = Branch.objects.create(business=business, name="Other branch")
        _, other = setup((shop[0], business, branch, *shop[3:]), "woo")
        result = webhook(client, monkeypatch, other, data)
        work(Job.objects.get(connection=other, pk=result.json()["job"]), "review")
        assert not Mapping.objects.filter(connection=other).exists()
    result = webhook(client, monkeypatch, conn, data)
    work(Job.objects.get(connection=conn, pk=result.json()["job"]))
    order = Mapping.objects.get(kind="order")
    assert order.connection == conn and order.snapshot["customer"] is None
    assert order.snapshot["line_items"][0]["local"] == product.local
