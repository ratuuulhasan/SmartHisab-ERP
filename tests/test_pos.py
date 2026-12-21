from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.http import Http404
from django.utils import timezone

from apps.authentication.models import User
from apps.catalogue.models import Attribute, Component, Option, PriceRule, Product, Selection, Variant
from apps.pos.models import Receipt, SavedCart
from apps.pos.operations import operate
from apps.pos.services import outstanding, post, shift_cash
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from apps.trading.models import Balance, Document, Movement, PostingEvent
from apps.trading.services import KeyConflict, credit_available
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def context(shop):
    u,b,br,*_ = shop
    return u,{"business":b.pk,"branch":br.pk},b.pk,br.pk


@pytest.fixture
def counter(shop):
    user,business,branch,w,customer,(a,b) = shop
    Variant.objects.filter(pk__in=[a.pk,b.pk]).update(retail=10)
    command(shop,"opening",warehouse=w.pk,lines=[line(a,3,4),line(b,2,5)])
    register = operate(*context(shop),"register",{"name":"Main","warehouse":w.pk,"prefix":"SHOP"})
    shift = operate(*context(shop),"open",{"register":register.pk,"opening":"25"})
    return shift,a,b


def sale(shift,v,**kw):
    return {"shift":shift.pk,"key":str(uuid4()),"lines":[{"variant":v.pk,"qty":"1"}],
            "cash":"10","expected":"10",**kw}


def test_cart_fetches_tiers_once_without_sharing_quantities_or_tax(shop, counter, django_assert_num_queries):
    from apps.pos.pricing import Cart, price_cart, validated
    from apps.pos.services import scope

    _, a, b = counter
    for item in (a, b):
        PriceRule.objects.create(business=shop[1], variant=item, branch=shop[2],
                                 min_quantity=2, amount=7, starts=timezone.localdate())
    operate(*context(shop), "tax", {"product":a.product_id, "rate":"10"})
    ctx = scope(*context(shop))
    cart = validated(Cart, {"lines":[line(a, 1), line(b, 2)]})
    with django_assert_num_queries(4):
        _, rows, total = price_cart(ctx, cart)
    assert [(row["price"], row["tax"]) for row in rows] == [(10, 1), (7, 0)]
    assert total == 25
    Product.objects.filter(pk=b.product_id).update(active=False)
    with pytest.raises(Http404):
        price_cart(ctx, cart)


def test_sale_replay_posted_invariants_and_collection(shop,counter):
    shift,a,b = counter
    ctx = context(shop)
    contact = shop[4]
    operate(*ctx,"tax",{"product":a.product_id,"rate":"10"})
    data = sale(shift,a,lines=[{"variant":a.pk,"qty":"2","discount":"2"}],
                discount="1",cash="4",bank="5",customer=contact.pk,expected="18.70")
    receipt = post(*ctx,"sale",data)
    assert receipt == post(*ctx,"sale",data)
    assert receipt.due == Decimal("9.70") and receipt.document.total == Decimal("18.70")
    assert receipt.document.movements.get().value == -8
    assert Balance.objects.get(variant=a).qty == 1
    pairs = {(p.debit.name,p.credit.name):p.amount for p in receipt.document.journal.all()}
    assert pairs == {("Cost of goods sold","Stock"):8,("Receivables","Sales"):17,
                     ("Receivables","Output tax"):Decimal("1.70"),("Cash","Receivables"):4,
                     ("Bank","Receivables"):5}
    assert credit_available(contact) == Decimal("90.30")
    with pytest.raises(KeyConflict):
        post(*ctx,"sale",{**data,"cash":"5"})
    payment = {"shift":shift.pk,"invoice":receipt.document_id,"cash":"5","key":str(uuid4())}
    assert post(*ctx,"collection",payment) == post(*ctx,"collection",payment)
    assert outstanding(receipt) == Decimal("4.70")
    with pytest.raises(ValidationError):
        post(*ctx,"collection",{**payment,"key":str(uuid4())})
    closed = operate(*ctx,"close",{"shift":shift.pk,"counted":"33"})
    assert closed.expected == 34 and closed.counted == 33
    assert post(*ctx,"sale",data) == receipt
    with pytest.raises(Http404):
        post(*ctx,"sale",{**data,"key":str(uuid4())})
    with pytest.raises(IntegrityError), transaction.atomic():
        Receipt.objects.filter(pk=receipt.pk).update(cash=0)


def test_combo_service_inclusive_tax_and_cash_change(shop,counter):
    shift,a,b = counter
    ctx = context(shop)
    def variant(name,kind,price):
        product = Product.objects.create(business=shop[1],name=name,kind=kind,unit=a.product.unit)
        return Variant.objects.create(business=shop[1],product=product,sku=name.upper(),barcode=name.upper(),retail=price)
    combo = variant("Kit","combo",22)
    service = variant("Repair","service",5)
    Component.objects.create(business=shop[1],product=combo.product,variant=a,quantity=2)
    operate(*ctx,"tax",{"product":combo.product_id,"rate":"10","inclusive":True})
    rows = [{"variant":v.pk,"qty":"1"} for v in (combo,service,a)]
    r = post(*ctx,"sale",sale(shift,a,lines=rows,cash="40",expected="37"))
    assert r.change == 3 and shift_cash(shift) == 62
    assert r.document.movements.count() == 1
    assert r.document.movements.get().qty == -3 and r.document.movements.get().value == -12
    kit = next(row for row in r.snapshot["lines"] if row["variant"]==combo.pk)
    assert kit["net"] == "20.00" and kit["tax"] == "2.00" and Decimal(kit["stock"][0]["cost"]) == 8


def test_saved_quote_to_order_to_delivered_and_atomic_rollback(shop,counter,monkeypatch):
    shift,a,b = counter
    ctx = context(shop)
    cart = {"lines":[{"variant":a.pk,"qty":"1"}]}
    draft = operate(*ctx,"save",{"kind":"quote","label":"Customer quote","cart":cart})
    assert not Document.objects.filter(operation="sale").exists()
    assert Balance.objects.get(variant=a).qty == 3
    order = operate(*ctx,"save",{"kind":"order","label":"Order","cart":cart,"draft":draft.pk,"revision":1})
    assert order.revision == 2
    data = sale(shift,a,draft=order.pk,revision=order.revision)
    with pytest.raises(ValidationError):
        post(*ctx,"sale",{**data,"revision":1})
    with monkeypatch.context() as patch:
        def fail(**kwargs):
            raise RuntimeError("Acceptance failure after posting")
        patch.setattr(PostingEvent.objects,"create",fail)
        with pytest.raises(RuntimeError):
            post(*ctx,"sale",data)
    assert not Receipt.objects.exists() and not Document.objects.filter(operation="sale").exists()
    assert Balance.objects.get(variant=a).qty == 3 and SavedCart.objects.get().invoice_id is None
    receipt = post(*ctx,"sale",data)
    assert SavedCart.objects.get().invoice_id == receipt.document_id
    with pytest.raises(ValidationError):
        post(*ctx,"sale",{**data,"key":str(uuid4())})


def test_fractional_issue_retains_full_landed_average(shop,counter):
    shift,a,_ = counter
    business,warehouse,contact = shop[1],shop[3],shop[4]
    product = Product.objects.create(business=business,name="Precision part",kind="simple",unit=a.product.unit)
    v = Variant.objects.create(business=business,product=product,sku="PART",barcode="PART",retail=10000)
    order = command(shop,"order",warehouse=warehouse.pk,contact=contact.pk,lines=[line(v,".000001","10000")])
    command(shop,"receive",source=order.pk,lines=[line(v,".000001")],landed="1000000")
    receipt = post(*context(shop),"sale",sale(shift,v,lines=[{"variant":v.pk,"qty":".000001"}],
                                              cash=".01",expected=".01"))
    movement = receipt.document.movements.get()
    assert movement.unit_cost == Decimal("1000000010000") and movement.value == Decimal("-1000000.01")
    assert Balance.objects.get(variant=v).value == 0


def test_variant_selection_and_branch_quantity_pricing(shop,counter,client):
    shift,base,_ = counter
    actor,business,branch,warehouse,*_ = shop
    product = Product.objects.create(business=business,name="Walking shoe",kind="variable",unit=base.product.unit)
    size = Attribute.objects.create(business=business,name="Size")
    for name in ("40","41"):
        option = Option.objects.create(business=business,attribute=size,name=name)
        v = Variant.objects.create(business=business,product=product,sku="SH-"+name,barcode="000"+name,
                                   combination=str(option.pk),retail=25)
        Selection.objects.create(business=business,variant=v,option=option)
    chosen = product.variants.get(sku="SH-41")
    command(shop,"opening",warehouse=warehouse.pk,lines=[line(chosen,2,5)])
    PriceRule.objects.create(business=business,branch=branch,variant=chosen,min_quantity=2,amount=22,
                             starts=timezone.localdate())
    client.force_login(actor)
    session = client.session
    session.update(context(shop)[1])
    session.save()
    api = f"/api/v1/pos/{business.pk}/{branch.pk}/"
    matches = client.get(api+"items/",{"q":"Walking shoe"}).json()
    assert [row["options"] for row in matches] == ["40","41"]
    scanned = client.get(api+"items/",{"barcode":"00041"}).json()
    assert len(scanned) == 1 and scanned[0]["variant"] == chosen.pk
    cart = {"lines":[{"variant":chosen.pk,"qty":"2"}]}
    assert client.post(api+"preview/",cart,content_type="application/json").json()["total"] == "44.00"
    receipt = post(*context(shop),"sale",sale(shift,chosen,**cart,cash="44",expected="44"))
    assert receipt.snapshot["lines"][0]["options"] == {"Size":"41"}
    assert receipt.document.movements.get().variant == chosen


def test_credit_price_scope_and_stock_checks(shop,counter,client):
    shift,a,b = counter
    ctx = context(shop)
    contact = shop[4]
    contact.credit_limit = 5
    contact.save()
    for extra in [{"customer":contact.pk,"cash":"0"},{"expected":"1"},{"bank":"11"},{"lines":[{"variant":a.pk,"qty":4}],"cash":"40","expected":"40"}]:
        with pytest.raises(ValidationError):
            post(*ctx,"sale",sale(shift,a,**extra))
    assert Receipt.objects.count() == 0
    user = User.objects.create_user("seller@example.invalid")
    role = Role.objects.create(business=shop[1],name="Seller",grants=["pos.sell"])
    member = Membership.objects.create(business=shop[1],user=user,role=role)
    assign_existing(BranchAccess.objects.create(business=shop[1],membership=member,branch=shop[2]))
    client.force_login(user)
    session = client.session
    session.update(ctx[1])
    session.save()
    api = f"/api/v1/pos/{ctx[2]}/{ctx[3]}/"
    assert b'data-can-credit="0"' in client.get(f"/pos/{ctx[2]}/{ctx[3]}/").content
    assert client.post(api+"checkout/",sale(shift,a),content_type="application/json").status_code == 404
    assert client.post(api+"preview/",{"lines":[{"variant":a.pk,"qty":1,"discount":1}]},content_type="application/json").status_code == 403
    assert client.get(api+"items/",{"barcode":a.barcode}).json()[0]["variant"] == a.pk
    assert client.post(api+"tax/",{},content_type="application/json").status_code == 403
    other = Branch.objects.create(business=shop[1],name="Other")
    assert client.get(f"/pos/{ctx[2]}/{other.pk}/").status_code == 403


def test_api_replay_entitlements_and_tenant_references(shop,counter,client):
    from apps.subscriptions.models import Account
    from apps.tenants.services import open_business
    from apps.trading.models import Contact
    shift,a,_ = counter
    ctx = context(shop)
    client.force_login(ctx[0])
    session = client.session
    session.update(ctx[1])
    session.save()
    endpoint = f"/api/v1/pos/{ctx[2]}/{ctx[3]}/checkout/"
    other = open_business(ctx[0],"Second tenant")
    foreign = Contact.objects.create(business=other,name="Private",customer=True,credit_limit=100)
    data = sale(shift,a)
    header = {"HTTP_IDEMPOTENCY_KEY":data.pop("key")}
    assert client.post(endpoint,{**data,"customer":foreign.pk},content_type="application/json",**header).status_code == 404
    first = client.post(endpoint,data,content_type="application/json",**header)
    assert first.status_code == 200, first.content
    assert first.json() == client.post(endpoint,data,content_type="application/json",**header).json()
    assert client.post(endpoint,{**data,"bank":"1"},content_type="application/json",**header).status_code == 409
    assert client.get(first.json()["url"]).status_code == 200
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.post(endpoint,data,content_type="application/json",**header).status_code == 403
    assert client.get(first.json()["url"]).status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("same_key",[True,False])
def test_last_units_concurrent_checkouts(shop,counter,same_key):
    shift,a,b = counter
    other = User.objects.create_user("second@example.invalid")
    role = Role.objects.create(business=shop[1],name="Till staff",grants=["pos.sell"])
    membership = Membership.objects.create(business=shop[1],user=other,role=role)
    assign_existing(BranchAccess.objects.create(business=shop[1],membership=membership,branch=shop[2]))
    ctx = context(shop)
    register = operate(*ctx,"register",{"name":"Second","warehouse":shop[3].pk})
    second = operate(other,*ctx[1:],"open",{"register":register.pk,"opening":"0"})
    data = sale(shift,a,lines=[{"variant":a.pk,"qty":"3"}],cash="30",expected="30")
    barrier = Barrier(2)
    def attempt(i):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            if i and not same_key:
                return post(other,*ctx[1:],"sale",{**data,"key":str(uuid4()),"shift":second.pk}).pk
            return post(*ctx,"sale",data).pk
        except ValidationError:
            return None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        result = list(pool.map(attempt,range(2)))
    assert (result[0] == result[1] and result[0]) if same_key else result.count(None)==1
    assert Receipt.objects.count() == 1 and Balance.objects.get(variant=a).qty == 0
    assert Movement.objects.filter(document__operation="sale").count() == 1
