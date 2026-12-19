from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.http import Http404
from django.utils import timezone

from apps.authentication.models import User
from apps.catalogue.models import Product, Unit, Variant
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import AccessEvent, Branch, BranchAccess, Membership, Role, Warehouse
from apps.tenants.services import open_business
from apps.trading import services
from apps.trading.models import Balance, Contact, Document, JournalTransfer, Movement, PostingEvent

pytestmark = pytest.mark.django_db


@pytest.fixture
def shop(configured_trial):
    user = User.objects.create_user("buyer@example.invalid")
    business = open_business(user, "Retail")
    branch = Branch.objects.create(business=business, name="Main")
    warehouse = Warehouse.objects.create(business=business, branch=branch, name="Store")
    unit = Unit.objects.create(business=business, name="Each", dimension="count")
    variants = []
    for sku in ["A","B"]:
        product = Product.objects.create(business=business, unit=unit, name=sku, kind="simple")
        variants.append(Variant.objects.create(business=business, product=product, sku=sku, barcode=sku, retail=1))
    contact = Contact.objects.create(business=business, name="Trader", customer=True, supplier=True, credit_limit=100)
    return user,business,branch,warehouse,contact,variants


def command(shop, op, **data):
    user,business,branch,*_ = shop
    return services.post(user, {"business":business.pk,"branch":branch.pk}, business.pk,branch.pk,op,
                         {"date":timezone.localdate().isoformat(),"key":str(uuid4()),**data})


def line(v, qty, price=None):
    row = {"variant":v.pk,"qty":str(qty)}
    if price is not None:
        row["unit_cost"] = str(price)
    return row


def test_posting_reconciles_partial_receipts_and_payments(shop):
    _,b,_,w,c,(a,d) = shop
    command(shop,"opening",warehouse=w.pk,lines=[line(a,10,100)])
    po = command(shop,"order",warehouse=w.pk,contact=c.pk,lines=[line(a,10,120),line(d,5,30)])
    assert po.total == 1350 and Movement.objects.count() == 1
    data = dict(source=po.pk,lines=[line(a,5),line(d,5)],landed="62.50",key=str(uuid4()))
    receipt = command(shop,"receive",**data)
    assert command(shop,"receive",**data) == receipt
    with pytest.raises(ValidationError):
        command(shop,"receive",**{**data,"landed":"60"})
    assert receipt.total == Decimal("812.50")
    balance = Balance.objects.get(variant=a)
    assert balance.qty == 15 and balance.average == 110
    assert balance.issue_cost(Decimal("3")) == 330
    assert balance.issue_cost(balance.qty) == balance.value
    with pytest.raises(ValidationError):
        balance.issue_cost(Decimal("16"))
    assert sum(row.freight for row in receipt.movements.all()) == Decimal("62.50")
    for stock in Balance.objects.all():
        movements = Movement.objects.filter(variant=stock.variant,warehouse=w)
        assert stock.qty == sum(m.qty for m in movements)
        assert stock.value == sum(m.value for m in movements)
    pair = receipt.journal.get()
    assert (pair.debit.name,pair.credit.name,pair.amount) == ("Stock","Payables",receipt.total)
    pay = command(shop,"payment",source=receipt.pk,account="Bank",amount="312.50")
    assert services.account_due(receipt) == 500 and pay.journal.get().debit.name == "Payables"
    with pytest.raises(ValidationError):
        command(shop,"payment",source=receipt.pk,account="Cash",amount="500.01")
    with pytest.raises(ValidationError):
        command(shop,"reverse",source=receipt.pk)
    command(shop,"reverse",source=pay.pk)
    command(shop,"reverse",source=receipt.pk)
    assert Balance.objects.get(variant=a).qty == 10
    assert Balance.objects.get(variant=d).value == 0
    command(shop,"receive",source=po.pk,lines=[line(a,10)])
    with pytest.raises(ValidationError):
        command(shop,"receive",source=po.pk,lines=[line(a,1)])
    assert PostingEvent.objects.count() == Document.objects.count()


@pytest.mark.parametrize("stage", ["movement","journal","audit","outbox"])
def test_rolls_back_entire_command_on_failure(shop, monkeypatch, stage):
    _,_,_,w,_,(a,_) = shop
    def fail(*args, **kwargs):
        raise RuntimeError("Injected failure")
    manager = {"movement":Movement,"journal":JournalTransfer,"audit":AccessEvent,"outbox":PostingEvent}[stage].objects
    monkeypatch.setattr(manager,"create",fail)
    with pytest.raises(RuntimeError):
        command(shop,"opening",warehouse=w.pk,lines=[line(a,10,12)])
    assert not any(m.objects.exists() for m in [Document,Balance,Movement,JournalTransfer,PostingEvent])
    assert not AccessEvent.objects.filter(action="trading.opening").exists()


def test_customer_credit_and_immutable_scope(shop):
    user,b,br,w,c,(a,_) = shop
    doc = command(shop,"opening_ar",contact=c.pk,amount="90")
    assert services.credit_available(c) == 10
    with pytest.raises(ValidationError):
        command(shop,"opening_ar",contact=c.pk,amount="11")
    command(shop,"reverse",source=doc.pk)
    assert services.credit_available(c) == 100
    with pytest.raises(IntegrityError), transaction.atomic():
        doc.journal.update(amount=12)
    with pytest.raises(IntegrityError), transaction.atomic():
        JournalTransfer.objects.create(business=b,document=doc,debit=doc.journal.get().debit,
                                       credit=doc.journal.get().credit,amount=2)
    other = open_business(user,"Other")
    with pytest.raises(IntegrityError), transaction.atomic():
        Movement.objects.create(business=other,document=doc,warehouse=w,variant=a,qty=1,value=1)
    foreign = Branch.objects.create(business=b,name="Another branch")
    with pytest.raises(PermissionDenied):
        services.post(user,{"business":b.pk,"branch":br.pk},b.pk,foreign.pk,"reverse",{})
    outside = Warehouse.objects.create(business=b,branch=foreign,name="Other warehouse")
    with pytest.raises(Http404):
        command(shop,"opening",warehouse=outside.pk,lines=[line(a,1,1)])


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("race",["replay","overreceive","overpay","credit","distinct"])
def test_independent_posting_connections(shop,race):
    _,_,_,w,c,(a,_) = shop
    po = command(shop,"order",warehouse=w.pk,contact=c.pk,lines=[line(a,1,100)])
    data = dict(source=po.pk,lines=[line(a,1)])
    op = "receive"
    if race == "distinct":
        second = command(shop,"order",warehouse=w.pk,contact=c.pk,lines=[line(a,1,160)])
    if race == "overpay":
        received = command(shop,op,**data)
        op,data = "payment",dict(source=received.pk,amount="60",account="Cash")
    if race == "credit":
        op,data = "opening_ar",dict(contact=c.pk,amount="60")
    if race == "replay":
        data["key"] = str(uuid4())
    barrier = Barrier(2)
    def attempt(index):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            payload = {**data,"source":second.pk} if race == "distinct" and index else data
            return command(shop,op,**payload).pk
        except ValidationError:
            return None
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        ids = list(pool.map(attempt,range(2)))
    if race == "distinct":
        assert None not in ids and len(set(ids)) == 2
        stock = Balance.objects.get(variant=a)
        assert stock.qty == 2 and stock.value == 260 and stock.average == 130
        return
    assert Document.objects.filter(operation=op).count() == 1
    if race == "replay":
        assert ids[0] == ids[1] and ids[0]
    else:
        assert ids.count(None) == 1
    if race != "credit":
        assert Balance.objects.get(variant=a).qty == 1


def test_web_forms_api_and_subscription(shop,client):
    user,b,br,w,c,(a,_) = shop
    client.force_login(user)
    session = client.session
    session.update({"business":b.pk,"branch":br.pk})
    session.save()
    base = f"/trade/{b.pk}/{br.pk}/"
    assert client.get(base).status_code == 200
    assert client.get(base+"post/order/").status_code == 200
    assert client.post(base+"contacts/new/",{"name":"Retail buyer","customer":"on","credit_limit":"5.50"}).status_code == 302
    po = client.post(base+"post/order/",{"warehouse":w.pk,"contact":c.pk,"qty":"2","unit_cost":"4",
                      "variant":a.pk,"date":timezone.localdate(),"key":uuid4()})
    assert po.status_code == 302
    assert b"Remaining" in client.get(po.url).content
    api = f"/api/v1/trade/{b.pk}/{br.pk}/receive/"
    posted = client.post(api,{"source":Document.objects.get().pk,"lines":[line(a,1)],
                         "date":timezone.localdate(),"key":uuid4()},content_type="application/json")
    assert posted.status_code == 200, posted.content
    assert b"Carrying value" in client.get(base+f"stock/{Balance.objects.get().pk}/").content
    assert b"Supplier due" in client.get(base+f"contacts/{c.pk}/ledger/").content
    from apps.subscriptions.models import Coverage, Edition
    term = Coverage.objects.get(business=b)
    now = timezone.now()
    Coverage.objects.filter(pk=term.pk).update(starts=now-timedelta(days=20),ends=now-timedelta(days=10))
    assert client.get(base).status_code == 200
    assert client.post(api,{},content_type="application/json").status_code == 403
    edition = Edition.objects.create(package=term.edition.package,revision=2,features=["branch"])
    Coverage.objects.create(business=b,edition=edition,kind="paid",starts=now,ends=now+timedelta(days=7))
    assert client.get(base).status_code == 403
    assert client.post(api,{},content_type="application/json").status_code == 403


def test_grants_and_branch_visibility(shop, client):
    user,b,br,w,c,(a,_) = shop
    doc = command(shop,"order",warehouse=w.pk,contact=c.pk,lines=[line(a,2,4)])
    worker = User.objects.create_user("stockviewer@example.invalid")
    role = Role.objects.create(business=b,name="Stock reader",grants=["trade.view"])
    member = Membership.objects.create(business=b,user=worker,role=role)
    assign_existing(BranchAccess.objects.create(business=b,branch=br,membership=member))
    client.force_login(worker)
    session = client.session
    session.update({"business":b.pk,"branch":br.pk})
    session.save()
    base = f"/trade/{b.pk}/{br.pk}/"
    assert client.get(base + f"documents/{doc.pk}/").status_code == 200
    assert client.get(base + "contacts/new/").status_code == 403
    assert client.post(base + "post/receive/",{}).status_code == 403
    other = Branch.objects.create(business=b,name="Private")
    assert client.get(f"/trade/{b.pk}/{other.pk}/documents/{doc.pk}/").status_code == 403
    member.active = False
    member.save(update_fields=["active"])
    assert client.get(base).status_code == 404
