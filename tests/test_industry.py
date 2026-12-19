from datetime import timedelta
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.http import Http404
from django.urls import reverse
from django.utils import timezone

from apps.industry.models import CaseEvent, DiningTable, Identity, Ticket, Trace
from apps.industry.services import command
from apps.industry.tracking import stock
from apps.pos import services as pos
from apps.pos.operations import operate
from apps.subscriptions.models import Account
from apps.tenants.models import Branch, Warehouse
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_pos import context, counter, sale
from tests.test_trading import command as trade, line, shop

pytestmark = pytest.mark.django_db


def act(shop, op, **data):
    data.setdefault("key", uuid4())
    return command(*context(shop), op, data)


def config(shop, sector, modules):
    act(shop, "setup", sector=sector, modules=modules)


def rule(shop, variant, mode, days=0):
    act(shop, "rule", variant=variant.pk, mode=mode, days=days)


def till(shop):
    reg = operate(*context(shop), "register", {"name":"Till","warehouse":shop[3].pk,"prefix":"ID"})
    return operate(*context(shop), "open", {"register":reg.pk,"opening":0})


def sell(shop, shift, variant, **extra):
    return pos.post(*context(shop), "sale", sale(shift, variant, cash="1", expected="1", **extra))


def test_batch_receiving_fefo_and_expired_rollback(shop, manager, client):
    config(shop, "grocery", ["trace_stock"])
    v = shop[5][0]
    rule(shop, v, "batch")
    today = timezone.localdate()
    po = trade(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk, lines=[line(v,3,2)])
    trace = "\n".join(f"A | {code} | 1 | {today+timedelta(days=days)}" for code,days in [("OLD",-1),("SOON",1),("LAST",90)])
    trade(shop, "receive", source=po.pk, lines=[line(v,3)], tracking=trace)
    receipt = sell(shop,till(shop),v)
    assert Trace.objects.get(document=receipt.document).identity.code == "SOON"
    with pytest.raises(ValidationError):
        sell(shop,receipt.shift,v,tracking="A|OLD|1")
    assert stock(Identity.objects.get(code="OLD"),shop[3]) == 1
    client.force_login(shop[0])
    session = client.session
    session.update(context(shop)[1])
    session.save()
    history = client.get(reverse("industry",args=[shop[1].pk,shop[2].pk]))
    assert history.status_code == 200
    assert [row["identity__code"] for row in history.context["expiry"]] == ["OLD"]
    req = approved(shop,manager,"purchase_return",[line(v,1)],source=po.followups.get().pk,payout="bank",tracking="A|OLD|1")
    step(shop,"post",req)
    reconcile(shop)


def test_imei_warranty_and_return(shop, manager, monkeypatch):
    config(shop,"mobile",["trace_stock","service_desk"])
    v = shop[5][0]
    rule(shop,v,"imei",365)
    identifier = "490154203237518"
    with pytest.raises(ValidationError):
        trade(shop,"opening",warehouse=shop[3].pk,lines=[line(v,1,2)],tracking="A|12345|1")
    trade(shop,"opening",warehouse=shop[3].pk,lines=[line(v,1,2)],tracking=f"A|{identifier}|1")
    shift = till(shop)
    with pytest.raises(ValidationError):
        sell(shop,shift,v)
    receipt = sell(shop,shift,v,tracking=f"A|{identifier}|1")
    after_expiry = timezone.localdate() + timedelta(days=366)
    with monkeypatch.context() as patch:
        patch.setattr(timezone,"localdate",lambda: after_expiry)
        with pytest.raises(ValidationError):
            act(shop,"case",identifier=identifier,sale=receipt.document_id,kind="warranty",note="Expired")
    case = act(shop,"case",identifier=identifier,sale=receipt.document_id,kind="warranty",note="Screen issue")
    with pytest.raises(ValidationError):
        act(shop,"case",identifier=identifier,sale=receipt.document_id,kind="repair",note="Duplicate")
    for state in ("assessed","repairing","ready","closed"):
        act(shop,"progress",case=case.target,state=state,note="Recorded inspection")
    assert CaseEvent.objects.count() == 5
    req = approved(shop,manager,"sale_return",[dict(line(v,1),disposition="damaged")],
                   source=receipt.document_id,payout="bank",tracking=f"A|{identifier}|1")
    step(shop,"post",req)
    assert Trace.objects.latest("pk").delta == 0
    with pytest.raises(ValidationError):
        act(shop,"case",identifier=identifier,sale=receipt.document_id,kind="warranty",note="Returned")
    reconcile(shop)


def test_serial_transfer_and_reversal(shop, manager):
    config(shop,"electronics",["trace_stock","service_desk"])
    v, other = shop[5]
    for variant in (v,other):
        rule(shop,variant,"serial")
    doc = trade(shop,"opening",warehouse=shop[3].pk,lines=[line(v,2,3)],tracking="A|SN1|1\nA|SN2|1")
    with pytest.raises(ValidationError):
        trade(shop,"opening",warehouse=shop[3].pk,lines=[line(other,1,3)],tracking="B|SN1|1")
    otherdoc = trade(shop,"opening",warehouse=shop[3].pk,lines=[line(other,1,3)],tracking="B|SN3|1")
    trade(shop,"reverse",source=otherdoc.pk)
    dest = Warehouse.objects.create(branch=shop[2],business=shop[1],name="Second")
    from tests.warehouse_fixtures import assign
    assign(shop[1].membership_set.get(user=manager), dest)
    req = approved(shop,manager,"transfer",[line(v,1)],destination=dest.pk,tracking="A|SN1|1")
    step(shop,"dispatch",req)
    unit = Identity.objects.get(code="SN1")
    assert stock(unit,shop[3]) == stock(unit,dest) == 0
    step(shop,"receive",req)
    assert stock(unit,dest) == 1
    with pytest.raises(IntegrityError), transaction.atomic():
        Trace.objects.filter(document=doc).update(delta=9)
    shift = till(shop)
    receipt = sell(shop,shift,v,tracking="A|SN2|1")
    with pytest.raises(ValidationError):
        act(shop,"case",identifier="SN2",sale=receipt.document_id,kind="warranty",note="No cover")
    act(shop,"case",identifier="SN2",sale=receipt.document_id,kind="repair",note="Paid service estimate requested")
    reconcile(shop)


def test_restaurant_modifiers_and_atomic_settlement(shop,counter,client):
    config(shop,"restaurant",["restaurant"])
    table = act(shop,"table",name="Window").target
    ticket = act(shop,"open",table=table).target
    with pytest.raises(ValidationError):
        act(shop,"open",table=table)
    shift,v,_ = counter
    act(shop,"item",ticket=ticket,variant=v.pk,qty=1,modifier="No chilli")
    act(shop,"send",ticket=ticket)
    client.force_login(shop[0])
    session = client.session
    session.update(context(shop)[1])
    session.save()
    response = client.get(reverse("industry-kot",args=[shop[1].pk,shop[2].pk,ticket]))
    assert response.status_code == 200 and b"No chilli" in response.content
    endpoint = f"/api/v1/industry/{shop[1].pk}/{shop[2].pk}/serve/"
    request = {"ticket":ticket,"key":str(uuid4())}
    assert client.post(endpoint,request,content_type="application/json").status_code == 200
    assert client.post(endpoint,dict(request,ticket=ticket+1),content_type="application/json").status_code == 409
    with pytest.raises(ValidationError):
        act(shop,"bill",ticket=ticket,shift=shift.pk,cash="8",expected="8")
    assert Ticket.objects.get(pk=ticket).state == "served"
    key = uuid4()
    for _ in range(2):
        act(shop,"bill",ticket=ticket,shift=shift.pk,cash="10",expected="10",key=key)
    billed = Ticket.objects.get(pk=ticket)
    assert billed.invoice.receipt.cash == 10 and billed.state == "billed"
    second = act(shop,"open",table=table).target
    act(shop,"item",ticket=second,variant=v.pk,qty=1,modifier="")
    act(shop,"send",ticket=second)
    act(shop,"serve",ticket=second)
    from uuid import uuid5
    reused = uuid4()
    pos.post(*context(shop),"sale",sale(shift,v,key=uuid5(reused,"table-bill")))
    with pytest.raises(ValidationError, match="already belongs"):
        act(shop,"bill",ticket=second,shift=shift.pk,cash="10",expected="10",key=reused)
    assert Ticket.objects.get(pk=second).invoice_id is None
    reconcile(shop)


def test_industry_scope_and_entitlements(shop,counter,manager):
    with pytest.raises(PermissionDenied):
        act(shop,"open",table=1)
    with pytest.raises(ValidationError):
        config(shop,"grocery",["restaurant"])
    config(shop,"mixed",["trace_stock","restaurant"])
    with pytest.raises(ValidationError):
        rule(shop,counter[1],"batch")
    with pytest.raises(PermissionDenied):
        command(manager, *context(shop)[1:], "table", {"name":"Hidden","key":uuid4()})
    branch = Branch.objects.create(business=shop[1],name="Other")
    foreign = DiningTable.objects.create(branch=branch,name="Private")
    with pytest.raises(Http404):
        act(shop,"open",table=foreign.pk)
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    with pytest.raises(PermissionDenied):
        act(shop,"table",name="Denied")


@pytest.mark.django_db(transaction=True)
def test_concurrent_sale_of_same_serial_with_other_stock_available(shop):
    config(shop,"electronics",["trace_stock"])
    v = shop[5][0]
    rule(shop,v,"serial")
    trade(shop,"opening",warehouse=shop[3].pk,lines=[line(v,2,3)],tracking="A|SN1|1\nA|SN2|1")
    shift = till(shop)
    gate = Barrier(2)

    def checkout(_):
        close_old_connections()
        try:
            gate.wait(timeout=10)
            return sell(shop,shift,v,tracking="A|SN1|1").pk
        except ValidationError:
            return None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        receipts = list(pool.map(checkout, range(2)))
    assert sum(pk is not None for pk in receipts) == 1
    assert stock(Identity.objects.get(code="SN2"),shop[3]) == 1
    reconcile(shop)
