from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.utils import timezone

from apps.accounting import services
from apps.accounting.models import Period, Statement
from apps.accounting.reports import report
from apps.pos import services as pos
from apps.pos.operations import operate
from apps.subscriptions.models import Account
from apps.trading.models import ControlAccount, Document
from apps.authentication.models import User
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from apps.trading.services import KeyConflict, account_due
from tests.test_corrections import approved, manager, step
from tests.test_pos import context, counter, sale
from tests.test_trading import shop, command, line

pytestmark = pytest.mark.django_db


def book(shop,op,**data):
    if op not in services.SETUP:
        data.setdefault("key",str(uuid4()))
        if op!="reconcile":
            data.setdefault("reason","Verified transaction")
            data.setdefault("date",timezone.localdate())
    return services.command(*context(shop),op,data)


def reports(shop,kind,**kwargs):
    today = timezone.localdate()
    return report(services.scope(*context(shop)),kind,kwargs.pop("start",today),kwargs.pop("end",today),**kwargs)


def test_statements_and_reversal(shop):
    yesterday = timezone.localdate()-timedelta(days=1)
    for name,code,kind,flow in [("Rent","5400","expense","operating"),("Fees","4200","income","operating"),("Equipment","1400","asset","investing")]:
        book(shop,"account",name=name,code=code,kind=kind,flow=flow)
    book(shop,"journal",debit="Bank",credit="Opening equity",amount=100,date=yesterday)
    book(shop,"journal",debit="Equipment",credit="Bank",amount=20)
    book(shop,"income",debit="Bank",credit="Fees",amount=15)
    expense = dict(debit="Rent",credit="Cash",amount=3,key=str(uuid4()))
    doc = book(shop,"expense",**expense)
    assert book(shop,"expense",**expense)==doc
    with pytest.raises(KeyConflict):
        book(shop,"expense",**{**expense,"amount":4})
    book(shop,"transfer",debit="Cash",credit="Bank",amount=10)
    assert reports(shop,"cash")[0]["rows"]==[("Opening",100),("operating",12),("investing",-20),("financing",0),("Closing",92)]
    assert reports(shop,"profit")[0]["rows"][-1][-1]==12
    assets,claims = reports(shop,"balance")
    assert assets["rows"][-1][-1]==claims["rows"][-1][-1]==112
    totals = reports(shop,"trial")[0]["rows"][-1]
    assert totals[2]==totals[3] and totals[4]==totals[5]
    assert reports(shop,"ledger",account="Bank")[0]["rows"][-1][-1]==85
    assert reports(shop,"balance",start=yesterday,end=yesterday)[0]["rows"][-1][-1]==100
    book(shop,"archive",account="Rent")
    assert book(shop,"expense",**expense)==doc
    with pytest.raises(ValidationError):
        book(shop,"expense",**{**expense,"key":str(uuid4())})
    assert book(shop,"reverse",source=doc.pk).journal.get().credit.name=="Rent"
    with pytest.raises(IntegrityError),transaction.atomic():
        ControlAccount.objects.filter(business=shop[1],name="Rent").update(kind="income")
    with pytest.raises(ValidationError):
        book(shop,"reverse",source=doc.pk)
    assert reports(shop,"profit")[0]["rows"][-1][-1]==15


def test_subledgers_and_inventory(shop,counter,manager):
    shift,a,b = counter
    customer = shop[4]
    ar = command(shop,"opening_ar",amount="20",contact=customer.pk)
    po = command(shop,"order",warehouse=shop[3].pk,contact=customer.pk,lines=[line(b,2,6)])
    purchase = command(shop,"receive",source=po.pk,lines=[line(b,2)])
    invoice = pos.post(*context(shop),"sale",sale(shift,a,cash=0,customer=customer.pk))
    book(shop,"book_collect",source=invoice.document_id,debit="Bank",credit="Receivables",amount=3)
    payment = book(shop,"book_collect",source=ar.pk,debit="Cash",credit="Receivables",amount=5)
    book(shop,"book_pay",source=purchase.pk,debit="Payables",credit="Bank",amount=4)
    req = approved(shop,manager,"sale_return",[line(a,".5")],source=invoice.document_id,payout="bank")
    step(shop,"post",req)
    req = approved(shop,manager,"purchase_return",[line(b,1)],source=purchase.pk,payout="bank")
    step(shop,"post",req)
    assert pos.outstanding(invoice)==2 and account_due(purchase)==2
    assert reports(shop,"parties")[0]["rows"]==[(customer.name,17,2,17,2,0,0)]
    assert reports(shop,"stock")[1]["rows"][0][-1]==0
    with pytest.raises(ValidationError):
        book(shop,"book_pay",source=purchase.pk,debit="Payables",credit="Bank",amount=3)
    book(shop,"reverse",source=payment.pk)
    assert reports(shop,"parties")[0]["rows"]==[(customer.name,22,2,22,2,0,0)]


def test_bank_reconciliation(shop):
    today = timezone.localdate()
    doc = book(shop,"journal",debit="Bank",credit="Opening equity",amount=100)
    book(shop,"transfer",debit="Cash",credit="Bank",amount=12)
    data = dict(start=today,end=today,opening=0,closing=100,key=str(uuid4()),lines=f"{doc.journal.get().pk}|{today}|100|DEP-01")
    with pytest.raises(ValidationError):
        book(shop,"reconcile",**{**data,"closing":95})
    assert not Statement.objects.exists()
    statement = book(shop,"reconcile",**data)
    assert book(shop,"reconcile",**data)==statement
    assert reports(shop,"bank")[0]["rows"]==[(88,100,-12,0)]
    with pytest.raises(ValidationError):
        book(shop,"reconcile",**{**data,"key":str(uuid4())})


def test_period_lock_across_apps(shop,counter,manager):
    shift,a,_ = counter
    today = timezone.localdate()
    doc = book(shop,"journal",debit="Cash",credit="Opening equity",amount=4)
    req = approved(shop,manager,"adjust",[line(a,-1)])
    year = book(shop,"year",start=today,end=today)
    with pytest.raises(ValidationError):
        book(shop,"year",start=today,end=today)
    with pytest.raises(ValidationError):
        book(shop,"close",target=year.pk)
    book(shop,"lock",target=year.periods.get().pk)
    book(shop,"close",target=year.pk)
    for blocked in (lambda:book(shop,"reverse",source=doc.pk),lambda:pos.post(*context(shop),"sale",sale(shift,a)),
                    lambda:step(shop,"post",req),lambda:command(shop,"opening_ap",contact=shop[4].pk,amount=4)):
        with pytest.raises(ValidationError,match="locked"):
            blocked()
    with pytest.raises(IntegrityError),transaction.atomic():
        Period.objects.filter(year=year).update(locked=False)
    with pytest.raises(IntegrityError),transaction.atomic():
        Document.objects.create(business=shop[1],branch=shop[2],actor=shop[0],date=today,operation="journal",key=uuid4(),total=1)


@pytest.mark.django_db(transaction=True)
def test_period_close_competes_with_post(shop):
    today = timezone.localdate()
    period = book(shop,"year",start=today,end=today).periods.get()
    barrier = Barrier(2)
    def worker(close):
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            if close:
                book(shop,"lock",target=period.pk)
                return "locked"
            try:
                book(shop,"journal",debit="Cash",credit="Opening equity",amount=1)
                return "posted"
            except ValidationError:
                return "rejected"
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(worker,[True,False]))
    assert outcomes[0]=="locked" and outcomes[1] in ("posted","rejected")
    assert Document.objects.filter(operation="journal").count()==int(outcomes[1]=="posted")
    with pytest.raises(ValidationError):
        book(shop,"journal",debit="Cash",credit="Opening equity",amount=2)


def test_view_scope_entitlements_and_cross_period_reversal(shop,client):
    owner,business,branch,*_ = shop
    today = timezone.localdate()
    yesterday = today-timedelta(days=1)
    doc = book(shop,"journal",debit="Bank",credit="Opening equity",amount=8,date=yesterday)
    period = book(shop,"year",start=yesterday,end=yesterday).periods.get()
    book(shop,"lock",target=period.pk)
    book(shop,"reverse",source=doc.pk,date=today)
    assert reports(shop,"balance",start=yesterday,end=yesterday)[0]["rows"][-1][-1]==8
    assert reports(shop,"balance")[0]["rows"][-1][-1]==0
    reader = User.objects.create_user("reader@example.invalid")
    role = Role.objects.create(business=business,name="Book reader",grants=["books.view","trade.view"])
    member = Membership.objects.create(user=reader,business=business,role=role)
    assign_existing(BranchAccess.objects.create(business=business,branch=branch,membership=member))
    other = Branch.objects.create(business=business,name="Other shop")
    client.force_login(reader)
    session = client.session
    session.update({"business":business.pk,"branch":branch.pk})
    session.save()
    root = f"/books/{business.pk}/{branch.pk}/"
    assert client.get(root+"reports/trial/").status_code==200
    assert client.get("/api/v1"+root+"reports/ledger/").status_code==200
    assert client.get(root+"reports/trial/?all_branches=on").status_code==403
    assert client.get(f"/api/v1/books/{business.pk}/{other.pk}/reports/trial/").status_code==403
    assert client.post("/api/v1"+root+"actions/expense/",{}).status_code==403
    assert client.get(root+"actions/account/").status_code==403
    member.active=False
    member.save(update_fields=["active"])
    assert client.get(root+"reports/trial/").status_code==404


def test_tax_branch_consolidation_and_cancelled_subscription(shop,counter):
    from django.core.exceptions import PermissionDenied
    shift,a,_ = counter
    operate(*context(shop),"tax",{"product":a.product_id,"rate":"10"})
    pos.post(*context(shop),"sale",sale(shift,a,cash="11",expected="11"))
    assert reports(shop,"tax")[0]["rows"]==[(0,0,1,1)]
    owner,business,*_ = shop
    branch = Branch.objects.create(business=business,name="Secondary")
    services.command(owner,{"business":business.pk,"branch":branch.pk},business.pk,branch.pk,"journal",
        dict(date=timezone.localdate(),key=str(uuid4()),debit="Bank",credit="Opening equity",amount="9",reason="Opening bank"))
    assert reports(shop,"cash")[0]["rows"][-1][-1]==11
    assert reports(shop,"cash",all_branches=True)[0]["rows"][-1][-1]==20
    Account.objects.filter(business=business).update(cancelled=True)
    with pytest.raises(PermissionDenied):
        book(shop,"transfer",debit="Bank",credit="Cash",amount=1)
