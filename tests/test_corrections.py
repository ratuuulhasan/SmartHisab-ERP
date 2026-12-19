from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.http import Http404

from apps.authentication.models import User
from apps.corrections.models import Action, Request, ReturnLine
from apps.corrections.services import command as correct
from apps.corrections.returns import store_balance
from apps.pos import services as pos
from apps.pos.operations import operate
from tests.warehouse_fixtures import assign_existing, assign
from apps.tenants.models import Branch, BranchAccess, Membership, Role, Warehouse
from apps.trading.models import Balance, Document, JournalTransfer, Movement, PostingEvent
from apps.trading.services import KeyConflict, account_due
from tests.test_pos import context, counter, sale
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


@pytest.fixture
def manager(shop):
    user,b,br,*_ = shop
    actor = User.objects.create_user("review@example.invalid")
    role = Role.objects.create(business=b,name="Stock supervisor",grants=["correct.approve","correct.post"])
    member = Membership.objects.create(business=b,user=actor,role=role)
    assign_existing(BranchAccess.objects.create(business=b,branch=br,membership=member))
    return actor


def step(shop,name,req=None,actor=None,branch=None,**data):
    user,b,br,*_ = shop
    branch = branch or br
    return correct(actor or user,{"business":b.pk,"branch":branch.pk},b.pk,branch.pk,name,
                   {"key":str(uuid4()),**data},req.pk if req else None)


def proposal(shop,kind,lines,**data):
    if kind=="count" and "cutoff_token" not in data:
        from apps.corrections.services import count_sheet, scope
        data["cutoff_token"] = count_sheet(scope(*context(shop)),shop[0],shop[3].pk)
    return step(shop,"create",kind=kind,warehouse=shop[3].pk,reason="Customer or inventory correction",
                lines=lines,**data).request


def approved(shop,manager,kind,lines,**kwargs):
    req = proposal(shop,kind,lines,**kwargs)
    step(shop,"approve",req,manager)
    return req


def reconcile(shop):
    for b in Balance.objects.filter(business=shop[1]):
        rows = Movement.objects.filter(warehouse=b.warehouse,variant=b.variant)
        assert b.qty == sum(m.qty for m in rows)
        assert b.value == sum(m.value for m in rows)
    pairs = JournalTransfer.objects.filter(business=shop[1])
    def net(name):
        return sum(p.amount for p in pairs.filter(debit__name=name))-sum(p.amount for p in pairs.filter(credit__name=name))
    assert net("Stock") == sum(row.value for row in Balance.objects.filter(business=shop[1]))
    assert net("Return clearing") == 0
    assert Document.objects.filter(business=shop[1]).count()==PostingEvent.objects.filter(business=shop[1]).count()


def test_partial_returns_due_credit_quarantine_and_redeem(shop,counter,manager):
    shift,a,_ = counter
    original = pos.post(*context(shop),"sale",sale(shift,a,lines=[line(a,2)],cash="5",customer=shop[4].pk,expected="20"))
    def request_row(disposition,**values):
        return approved(shop,manager,"sale_return",[dict(line(a,1),disposition=disposition,**values)],
                        source=original.document_id,payout="credit")
    first = request_row("resellable")
    doc = step(shop,"post",first).document
    assert doc.settlement.applied_due==10 and pos.outstanding(original)==5
    second = request_row("damaged",recoverable="1")
    key = str(uuid4())
    last = step(shop,"post",second,key=key)
    assert step(shop,"post",second,key=key)==last
    assert last.document.settlement.credit==5 and store_balance(shop[4])==5
    assert pos.outstanding(original)==0
    assert Balance.objects.get(variant=a).qty==2
    assert last.document.journal.get(debit__name="Quarantine").amount==1
    assert last.document.journal.get(debit__name="Stock loss").amount==3
    with pytest.raises(ValidationError):
        request_row("resellable")
    pos.post(*context(shop),"sale",sale(shift,a,cash="5",credit="5",customer=shop[4].pk))
    assert store_balance(shop[4])==0
    with pytest.raises(ValidationError):
        pos.post(*context(shop),"sale",sale(shift,a,cash="5",credit="5",customer=shop[4].pk))
    with pytest.raises(IntegrityError), transaction.atomic():
        ReturnLine.objects.filter(document=doc).update(qty=9)
    reconcile(shop)


def test_exchange_atomic_link_and_refund_drawer(shop,counter,manager,monkeypatch):
    shift,a,b = counter
    source = pos.post(*context(shop),"sale",sale(shift,a,lines=[line(a,2)],cash="20",expected="20"))
    req = approved(shop,manager,"exchange",[line(a,2)],source=source.document_id,payout="cash",
                   replacement={"lines":[line(b,1)]})
    with monkeypatch.context() as patch:
        original = PostingEvent.objects.create
        def fail(**kw):
            if kw["document"].operation=="sale_return":
                raise RuntimeError("Simulated return failure")
            return original(**kw)
        patch.setattr(PostingEvent.objects,"create",fail)
        with pytest.raises(RuntimeError):
            step(shop,"post",req,shift=shift.pk)
    assert Document.objects.filter(operation="sale").count()==1 and not ReturnLine.objects.exists()
    doc = step(shop,"post",req,shift=shift.pk).document
    assert doc.settlement.replacement.receipt.credit==10 and doc.settlement.exchanged==10
    assert doc.settlement.cash==10 and pos.shift_cash(shift)==35
    assert Balance.objects.get(variant=a).qty==3 and Balance.objects.get(variant=b).qty==1
    reconcile(shop)


def test_purchase_return_carrying_variance_and_credit(shop,counter,manager):
    shift,a,b = counter
    w,c = shop[3:5]
    order = command(shop,"order",warehouse=w.pk,contact=c.pk,lines=[line(a,1,12)])
    purchase = command(shop,"receive",source=order.pk,lines=[line(a,1)])
    command(shop,"payment",source=purchase.pk,account="Bank",amount=8)
    req = approved(shop,manager,"purchase_return",[line(a,1)],source=purchase.pk,payout="credit")
    doc = step(shop,"post",req).document
    assert doc.movements.get().value==-6 and doc.total==12 and account_due(purchase)==0
    assert doc.settlement.applied_due==4 and doc.settlement.credit==8
    assert doc.journal.get(credit__name="Purchase variance").amount==6
    opening = command(shop,"opening_ap",contact=c.pk,amount=15)
    command(shop,"payment",source=opening.pk,amount=8,account="Supplier credit")
    assert account_due(opening)==7
    with pytest.raises(ValidationError):
        command(shop,"payment",source=opening.pk,amount=1,account="Supplier credit")
    reconcile(shop)


def test_transfer_custody_and_recall(shop,counter,manager):
    _,a,b = counter
    br = Branch.objects.create(business=shop[1],name="Destination")
    dest = Warehouse.objects.create(business=shop[1],branch=br,name="Annex")
    assign(Membership.objects.get(user=manager, business=shop[1]), dest)
    req = approved(shop,manager,"transfer",[line(a,2),line(b,1)],destination=dest.pk)
    out = step(shop,"dispatch",req).document
    assert out.total==13 and out.journal.filter(credit__name="Stock").count()==2
    assert Balance.objects.get(variant=a).qty==1 and not Balance.objects.filter(warehouse=dest).exists()
    with pytest.raises(PermissionDenied):
        step(shop,"receive",req)
    received = step(shop,"receive",req,branch=br).document
    assert received.total==13 and received.operation=="transfer_in"
    assert Balance.objects.get(warehouse=dest,variant=a).value==8
    assert sum(j.amount for j in received.journal.filter(credit__name="Stock in transit"))==13
    with pytest.raises(ValidationError):
        step(shop,"recall",req,manager)
    req = approved(shop,manager,"transfer",[line(a,1)],destination=dest.pk)
    step(shop,"dispatch",req)
    step(shop,"recall",req,manager)
    assert Balance.objects.get(warehouse=shop[3],variant=a).value==4
    reconcile(shop)


def test_count_cutoff_approval_and_adjustment(shop,counter,manager):
    _,a,_ = counter
    req = proposal(shop,"count",[line(a,0)])
    with pytest.raises(PermissionDenied):
        step(shop,"approve",req)
    adj = approved(shop,manager,"adjust",[line(a,-1)])
    step(shop,"post",adj)
    step(shop,"approve",req,manager)
    with pytest.raises(ValidationError):
        step(shop,"post",req)
    step(shop,"cancel",req)
    fresh = approved(shop,manager,"count",[line(a,0)])
    assert step(shop,"post",fresh).document.movements.get().value==-8
    gain = approved(shop,manager,"adjust",[line(a,2,5)])
    assert step(shop,"post",gain).document.movements.get().value==10
    rejected = proposal(shop,"count",[line(a,1)])
    step(shop,"reject",rejected,manager)
    with pytest.raises(ValidationError):
        step(shop,"post",rejected)
    reconcile(shop)


@pytest.mark.django_db(transaction=True)
def test_race_last_return_quantity(shop,counter,manager):
    shift,a,_ = counter
    sale_doc = pos.post(*context(shop),"sale",sale(shift,a))
    requests = [approved(shop,manager,"sale_return",[line(a,1)],source=sale_doc.document_id,payout="bank") for _ in range(2)]
    gate = Barrier(2)
    def attempt(req):
        close_old_connections()
        try:
            gate.wait(timeout=10)
            return step(shop,"post",req).document_id
        except ValidationError:
            return None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(attempt,requests)).count(None)==1
    assert ReturnLine.objects.get().qty==1 and Balance.objects.get(variant=a).qty==3
    reconcile(shop)


def test_form_api_and_approval_scope(shop,counter,manager,client):
    _,a,_ = counter
    user,b,br,w,*_ = shop
    def login(actor):
        client.force_login(actor)
        session = client.session
        session.update(context(shop)[1])
        session.save()
    login(user)
    url=f"/corrections/{b.pk}/{br.pk}/"
    page = client.get(url+"new/adjust/")
    assert page.status_code==200
    response = client.post(url+"new/adjust/",{"key":str(uuid4()),"warehouse":w.pk,"variant":a.pk,"qty":"-1","reason":"Damage"})
    assert response.status_code==302
    req=Request.objects.get()
    assert client.get(response.url).status_code==200
    api="/api/v1"+url+"requests/"+str(req.pk)+"/"
    assert client.post(api+"approve/",{"key":str(uuid4())},content_type="application/json").status_code==403
    login(manager)
    assert client.post(api+"approve/",{"key":str(uuid4())},content_type="application/json").status_code==200
    key=str(uuid4())
    assert client.post(api+"post/",{"key":key},content_type="application/json").status_code==200
    assert client.post(api+"cancel/",{"key":key},content_type="application/json").status_code==409
    assert client.get(response.url).status_code==200


def test_original_price_tax_cost_and_rounding_residual(shop,counter,manager):
    shift,a,_ = counter
    operate(*context(shop),"tax",{"product":a.product_id,"rate":"10","inclusive":True})
    receipt = pos.post(*context(shop),"sale",sale(shift,a,lines=[dict(line(a,3),discount="0.01")],
                       discount=".02",expected="29.97",cash="30"))
    a.retail = 20
    a.save(update_fields=["retail"])
    operate(*context(shop),"tax",{"product":a.product_id,"rate":"15"})
    results = []
    for condition in ("resellable","damaged","scrap"):
        req = approved(shop,manager,"sale_return",[dict(line(a,1),disposition=condition)],
                       source=receipt.document_id,payout="bank")
        results.append(step(shop,"post",req).document.returned_lines.get())
    source = receipt.snapshot["lines"][0]
    for field in ("net","tax"):
        assert sum(getattr(r,field) for r in results)==Decimal(source[field])
    for field in ("gross","discount","invoice_discount"):
        assert sum(Decimal(r.snapshot[field]) for r in results)==Decimal(source[field])
    assert sum(Decimal(r.snapshot["stock"][0]["cost"]) for r in results)==12
    assert Balance.objects.get(variant=a).qty==1
    reconcile(shop)


def test_count_sheet_staleness_scope_and_cancelled_entitlement(shop,counter,manager,client):
    from apps.corrections.services import count_sheet, scope
    from apps.subscriptions.models import Account
    _,a,_ = counter
    user,b,br,w,*_ = shop
    signed = count_sheet(scope(*context(shop)),user,w.pk)
    change=approved(shop,manager,"adjust",[line(a,-1)])
    step(shop,"post",change)
    with pytest.raises(ValidationError):
        proposal(shop,"count",[line(a,1)],cutoff_token=signed)
    with pytest.raises(ValidationError):
        proposal(shop,"count",[line(a,1)],cutoff_token="invalid")
    client.force_login(user)
    session=client.session
    session.update(context(shop)[1])
    session.save()
    base=f"/corrections/{b.pk}/{br.pk}/"
    assert b"Open count sheet" in client.get(base+"new/count/").content
    assert b"cutoff_token" in client.get(base+"new/count/",{"warehouse":w.pk}).content
    Account.objects.filter(business=b).update(cancelled=True)
    assert client.get(base).status_code==403


@pytest.mark.django_db(transaction=True)
def test_receipt_and_recall_race_preserves_value(shop,counter,manager):
    _,a,_ = counter
    dest = Warehouse.objects.create(business=shop[1],branch=shop[2],name="Second room")
    assign(Membership.objects.get(user=manager, business=shop[1]), dest)
    req=approved(shop,manager,"transfer",[line(a,2)],destination=dest.pk)
    step(shop,"dispatch",req)
    barrier=Barrier(2)
    def finish(action):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            return step(shop,action,req,manager).state
        except ValidationError:
            return None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert list(pool.map(finish,["receive","recall"])).count(None)==1
    assert sum(b.qty for b in Balance.objects.filter(variant=a))==3
    pairs=JournalTransfer.objects.filter(business=shop[1])
    assert sum(p.amount for p in pairs.filter(debit__name="Stock in transit"))==sum(p.amount for p in pairs.filter(credit__name="Stock in transit"))
    reconcile(shop)


def test_combo_return_uses_issued_components_after_catalogue_change(shop,counter,manager):
    from apps.catalogue.models import Component, Product, Variant
    shift,a,b=counter
    business=shop[1]
    product=Product.objects.create(business=business,unit=a.product.unit,kind="combo",name="Bundle")
    bundle=Variant.objects.create(business=business,product=product,sku="SET",barcode="SET",retail=20)
    part=Component.objects.create(business=business,product=product,variant=a,quantity=2)
    Component.objects.create(business=business,product=product,variant=b,quantity=1)
    receipt=pos.post(*context(shop),"sale",sale(shift,bundle,expected="20",cash="20"))
    part.quantity=1
    part.save(update_fields=["quantity"])
    req=approved(shop,manager,"sale_return",[line(bundle,".5")],source=receipt.document_id,payout="bank")
    doc=step(shop,"post",req).document
    assert doc.movements.get(variant=a).qty==1 and doc.movements.get(variant=a).value==4
    assert doc.movements.get(variant=b).qty==Decimal(".5") and doc.movements.get(variant=b).value==Decimal("2.50")
    assert doc.total==10
    reconcile(shop)


def test_foreign_warehouse_document_and_revoked_membership(shop,counter,manager,client):
    from apps.tenants.services import open_business
    shift,a,_=counter
    user,b,br,w,*_=shop
    foreign=open_business(user,"Other business")
    outlet=Branch.objects.create(business=foreign,name="Private outlet")
    location=Warehouse.objects.create(business=foreign,branch=outlet,name="Private stock")
    with pytest.raises(Http404):
        proposal(shop,"transfer",[line(a,1)],destination=location.pk)
    source=pos.post(*context(shop),"sale",sale(shift,a))
    client.force_login(user)
    session=client.session
    session.update({"business":foreign.pk,"branch":outlet.pk})
    session.save()
    endpoint=f"/api/v1/corrections/{foreign.pk}/{outlet.pk}/"
    assert client.get(endpoint+f"eligible/{source.document_id}/").status_code==404
    req=proposal(shop,"adjust",[line(a,-1)])
    member=Membership.objects.get(business=b,user=manager)
    member.active=False
    member.save(update_fields=["active"])
    with pytest.raises(Http404):
        step(shop,"approve",req,manager)
    assert Request.objects.get(pk=req.pk).state=="draft"
