from datetime import timedelta
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.urls import reverse
from django.utils import timezone
from rest_framework.exceptions import ValidationError as InvalidInput

from apps.corrections.models import Request
from apps.industry.models import Identity
from apps.industry.tracking import stock
from apps.tenants.models import Warehouse
from apps.trading.models import Balance, JournalTransfer, Movement
from tests.test_accounting import reports
from tests.test_corrections import approved, manager, proposal, reconcile, step
from tests.test_industry import config, rule
from tests.test_reporting import login
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


@pytest.fixture
def lots(shop):
    config(shop, "grocery", ["trace_stock"])
    v = shop[5][0]
    rule(shop, v, "batch")
    day = timezone.localdate()
    for code, days, price in [("OLD", -1, 4), ("TODAY", 0, 6), ("NEW", 1, 8)]:
        order = command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk, lines=[line(v, 2, price)])
        command(shop, "receive", source=order.pk, lines=[line(v, 2)],
                tracking=f"A|{code}|2|{day + timedelta(days=days)}")
    return v


@pytest.mark.django_db(transaction=True)
def test_expired_loss_approval_replay_and_cost(shop, manager, lots, client):
    args = [shop[1].pk, shop[2].pk]
    base = login(client, shop)
    url = reverse("correction-new", args=[*args, "adjust"])
    response = client.post(url, dict(key=uuid4(), warehouse=shop[3].pk, reason="Shelf check",
                           variant=lots.pk, qty="-2", loss_kind="expiry", tracking="A|OLD|2"))
    assert response.status_code == 302
    req = Request.objects.get()
    review = client.get(response.url)
    assert b"Expired stock" in review.content and b"A|OLD|2" in review.content
    with pytest.raises(PermissionDenied):
        step(shop, "approve", req)
    with pytest.raises(ValidationError):
        step(shop, "post", req)
    step(shop, "approve", req, manager)
    assert Balance.objects.get().qty == 6
    key = str(uuid4())
    posted = step(shop, "post", req, key=key)
    assert step(shop, "post", req, key=key) == posted
    assert stock(Identity.objects.get(code="OLD"), shop[3]) == 0
    assert stock(Identity.objects.get(code="TODAY"), shop[3]) == 2
    assert Balance.objects.get().value == 24
    assert JournalTransfer.objects.get(document=posted.document, debit__name="Stock loss",
                                       credit__name="Stock").amount == 12
    tables = reports(shop, "losses")
    assert tables[0]["rows"][0][3:] == ("Expired stock", -2, -12, "Shelf check")
    assert tables[2]["rows"] == [("Expired stock", 12)]
    assert b"Expired stock" in client.get(base+"losses/").content
    client.cookies["django_language"] = "bn"
    assert "মেয়াদ শেষ" in client.get(url).content.decode()
    assert "মেয়াদ শেষ" in client.get(base+"losses/").content.decode()
    reconcile(shop)


def test_no_implicit_lot_spoofed_date_or_wrong_location(shop, lots):
    yesterday = timezone.localdate() - timedelta(days=1)
    for trace in ["A|NEW|1", "A|TODAY|1", f"A|NEW|1|{yesterday}", "A|OLD|2", "A|UNKNOWN|1", "B|OLD|1"]:
        with pytest.raises(ValidationError):
            proposal(shop, "adjust", [line(lots, -1)], loss_kind="expiry", tracking=trace)
    for kind in ["damage", "expiry"]:
        with pytest.raises(ValidationError):
            proposal(shop, "adjust", [line(lots, -1)], loss_kind=kind)
    other = Warehouse.objects.create(business=shop[1], branch=shop[2], name="Empty")
    with pytest.raises(ValidationError):
        step(shop, "create", kind="adjust", warehouse=other.pk, reason="Count", lines=[line(lots, -1)],
             loss_kind="expiry", tracking="A|OLD|1")
    assert not Request.objects.exists()


def test_damage_does_not_auto_select_oldest_batch_or_double_post(shop, lots, manager):
    def damaged():
        return approved(shop, manager, "adjust", [line(lots, -2)], loss_kind="damage", tracking="A|NEW|2")
    first, stale = damaged(), damaged()
    step(shop, "post", first)
    with pytest.raises(ValidationError):
        step(shop, "post", stale)
    stale.refresh_from_db()
    assert stale.state == "approved"
    assert stock(Identity.objects.get(code="OLD"), shop[3]) == 2
    assert stock(Identity.objects.get(code="NEW"), shop[3]) == 0
    assert Movement.objects.filter(document__operation="adjust").count() == 1
    assert reports(shop, "losses")[2]["rows"] == [("Damaged stock", 12)]
    reconcile(shop)


def test_plain_damage_legacy_and_invalid_inputs(shop, manager, client):
    v = shop[5][0]
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(v, 4, 3)])
    for row in [line(v, 1), line(v, -1, 8)]:
        with pytest.raises(InvalidInput):
            proposal(shop, "adjust", [row], loss_kind="damage")
    with pytest.raises(InvalidInput):
        proposal(shop, "count", [line(v, 1)], loss_kind="damage")
    with pytest.raises(ValidationError):
        proposal(shop, "adjust", [line(v, -1)], loss_kind="expiry")
    login(client, shop)
    url = f"/api/v1/corrections/{shop[1].pk}/{shop[2].pk}/requests/"
    data = dict(key=str(uuid4()), warehouse=shop[3].pk, kind="adjust", reason="Broken",
                lines=[line(v, -1)], loss_kind="damage")
    assert client.post(url, data, content_type="application/json").status_code == 200
    step(shop, "reject", Request.objects.get(), manager)
    assert Balance.objects.get().qty == 4
    for kwargs in [{}, {"loss_kind": "damage"}]:
        req = approved(shop, manager, "adjust", [line(v, -1)], **kwargs)
        step(shop, "post", req)
    assert reports(shop, "losses")[2]["rows"] == [("Damaged stock", 3), ("Other adjustment", 3)]
    reconcile(shop)
