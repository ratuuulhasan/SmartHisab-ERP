"""Six independent operating cycles. All six businesses coexist in pytest's PostgreSQL database."""
import re
from collections import Counter
from datetime import timedelta
from decimal import Decimal as D
from unittest.mock import patch
from uuid import uuid4

import pytest
from django.core import mail
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connection
from django.http import Http404
from django.test import Client
from django.utils import timezone

from apps.authentication.models import User
from apps.catalogue.models import Attribute, Option, PriceGroup, PriceRule
from apps.industry.models import Identity, Trace
from apps.industry.tracking import stock
from apps.onboarding.models import Progress
from apps.pos.models import Register
from apps.pos.operations import operate
from apps.pos.services import outstanding, post, shift_cash
from apps.subscriptions import billing
from apps.subscriptions.models import Edition, Feature
from apps.signup.models import Offer
from apps.subscriptions.policy import policy
from apps.tenants.models import Branch, Business, Warehouse
from apps.tenants.services import manage
from apps.trading.models import Balance, Contact, Document, JournalTransfer, Movement, PostingEvent
from apps.trading.services import account_due
from tests.test_accounting import book, reports
from tests.test_catalogue import create
from tests.test_corrections import approved, step
from tests.test_industry import act, rule
from tests.test_onboarding import enter, submit
from tests.test_pos import context, sale
from tests.test_reporting import login
from tests.test_signup import PASSWORD, listing, payload
from tests.test_trading import command, line

SECTORS = ("shoe", "clothing", "super_shop", "cosmetics", "electronics", "wholesale")


@pytest.fixture
def offer(listing):
    plan = Edition.objects.create(package=listing.edition.package,revision=2,features=Feature.values,
                                  trial_days=9,grace_days=2,limits={"branches":2})
    plan.price_set.create(months=1,amount="100.00",currency="BDT")
    return Offer.objects.create(edition=plan,visible=True,prefix="SIM")


@pytest.fixture
def stores(offer):
    assert connection.vendor == "postgresql" and connection.settings_dict["NAME"].startswith("test_")
    businesses = {}
    for i, sector in enumerate(SECTORS):
        client = Client()
        data = dict(payload(offer), email=f"shop{i}@example.invalid", shop=f"Simulation {sector}",
                    sector=sector, phone=f"0171234567{i}")
        assert client.post("/signup/", data).url == "/signup/verify/"
        code = re.search(r"Email code: (\d{8})", mail.outbox[-1].body)[1]
        assert client.post("/signup/verify/", dict(email_code=code, password=PASSWORD,
                                                   confirm=PASSWORD)).url == "/signup/complete/"
        b = Business.objects.get(name=data["shop"])
        assert policy(b).state == "trial"
        businesses[sector] = b
    return businesses


def setup(client, b, sector):
    owner = b.owner
    br = Branch.objects.get(business=b)
    w = Warehouse.objects.get(branch=br)
    reg = Register.objects.get(warehouse=w)
    url = enter(client, owner, b)
    for fields in [dict(name=b.name), dict(industry=sector), dict(location=br.pk),
                   dict(location=w.pk), dict(currency="BDT", timezone="Asia/Dhaka"),
                   dict(register=reg.pk), dict(rate="10"), dict(confirm="on")]:
        submit(client, url, **fields)
    for _ in range(3):
        submit(client, url, action="skip")
    submit(client, url)
    assert Progress.objects.get(business=b).step == 13

    def change(action, branch=br, **values):
        return manage(owner, {"business":b.pk, "branch":branch.pk}, action, values,
                      expected_business=b.pk, expected_branch=branch.pk)

    annex = change("branch", name="Outlet")
    dest = change("warehouse", annex, name="Back room")
    staff = []
    for name, grants in [("review", ["correct.approve"]),
                         ("seller", ["pos.sell","pos.print","pos.credit","pos.discount",
                                     "correct.request","correct.post"])]:
        employee = User.objects.create_user(f"{name}-{sector}@example.invalid", PASSWORD)
        role = change("role", name=name, grants=grants)
        change("member", email=employee.email, role=role, active=True,
               branches=[br, annex] if name == "review" else [br],
               warehouses=[w, dest] if name == "review" else [w])
        staff.append(employee)

    login(client, (owner,b,br))
    for role in ("customer","supplier"):
        values = {"name":role, role:"on", "credit_limit":100 if role=="customer" else 0}
        assert client.post(f"/trade/{b.pk}/{br.pk}/contacts/new/", values).status_code == 302
    customer = Contact.objects.get(business=b, customer=True)
    axes = ["Size","Color"] if sector in ("shoe","clothing") else ["Pack"]
    choices = [Attribute.objects.create(business=b, name=x) for x in axes]
    def options(names):
        return [Option.objects.create(business=b, attribute=axis, name=name).pk
                for axis, name in zip(choices, names)]

    first, second = (["42","Black"],["40","Red"]) if sector=="shoe" else (["L","Black"],["M","Red"])
    if len(axes)==1:
        first, second = ["Standard"], ["Premium"]
    product = create(client,b,"A",name=sector,kind="variable",options=options(first),
                     branch_id=br.pk,retail="10",minimum="0",cost="4")
    assert client.post(f"/catalogue/{b.pk}/manage/variant/{product.pk}/",
                       dict(sku="B",retail="10",branch_id=br.pk,options=options(second))).status_code == 302
    a, other = product.variants.order_by("sku")
    assert a.selections.count() == other.selections.count() == len(axes)
    if sector == "wholesale":
        group = PriceGroup.objects.create(business=b,name="Dealer")
        PriceRule.objects.create(business=b,branch=br,group=group,variant=a,amount="9.50",
                                 min_quantity=3,starts=timezone.localdate())
        assert client.post(f"/trade/{b.pk}/{br.pk}/contacts/{customer.pk}/edit/",
                           dict(name=customer.name,customer="on",credit_limit=100,price_group=group.pk)).status_code == 302
    return (owner,b,br,w,customer,[a,other]), dest, reg, staff


def specialized(client, shop, till, shift, sector):
    _, b, br, w, c, _ = shop
    if sector not in ("electronics","super_shop","cosmetics"):
        return 0
    for sku, mode, code in ([("I","imei","490154203237518"),("S","serial","SN1")]
                            if sector=="electronics" else [("T","batch","GOOD")]):
        v = create(client,b,sku,name=mode,branch_id=br.pk,retail="10",minimum="0",cost="5").variants.get()
        rule(shop,v,mode,365 if mode=="imei" else 0)
        trace = f"{sku}|{code}|1"
        batch = mode=="batch"
        today = timezone.localdate()
        inbound = trace + f"|{today+timedelta(days=7)}\nT|OLD|1|{today-timedelta(days=1)}" if batch else trace
        command(shop,"opening",warehouse=w.pk,lines=[line(v,2 if batch else 1,5)],tracking=inbound)
        def sell(value):
            return post(*context(till),"sale",sale(shift,v,customer=c.pk,expected="11",cash="11",tracking=value))
        if batch:
            with pytest.raises(ValidationError):
                sell("T|OLD|1")
            assert stock(Identity.objects.get(variant=v,code="OLD"),w)==1
        bill = sell(trace)
        assert Trace.objects.get(document=bill.document).identity.code == code
        if mode=="imei":
            case = act(shop,"case",identifier=code,sale=bill.document_id,kind="warranty",note="Display issue")
            for state in ("assessed","repairing","ready","closed"):
                act(shop,"progress",case=case.target,state=state,note="Simulation inspection")
    return 2 if sector=="electronics" else 1


def exercise(client, stores, listing, sector):
    b = stores[sector]
    shop, dest, reg, (reviewer, cashier) = setup(client,b,sector)
    owner, _, br, w, c, (a, other) = shop
    vendor = Contact.objects.get(business=b, supplier=True)
    till = (cashier,*shop[1:])
    book(shop,"account",name="Rent",code="5400",kind="expense",flow="operating")
    book(shop,"journal",debit="Bank",credit="Opening equity",amount=100)
    command(shop,"opening",warehouse=w.pk,lines=[line(a,10,4),line(other,4,5)])
    order = command(shop,"order",warehouse=w.pk,contact=vendor.pk,lines=[line(a,10,6)])
    purchase = command(shop,"receive",source=order.pk,lines=[line(a,10)])
    assert account_due(purchase)==60
    command(shop,"payment",source=purchase.pk,account="Bank",amount=20)
    assert account_due(purchase)==40
    shift = operate(*context(till),"open",dict(register=reg.pk,opening="0"))
    def checkout(qty, total, cash, **values):
        return post(*context(till),"sale",sale(shift,a,customer=c.pk,lines=[line(a,qty)],
                                               expected=total,cash=cash,**values))

    first = checkout(3,"29.70","29.70",discount="1.50" if sector=="wholesale" else "3")
    assert D(first.snapshot["lines"][0]["price"]) == (D("9.50") if sector=="wholesale" else 10)
    assert D(first.snapshot["lines"][0]["tax"]) == D("2.70")
    if sector == "shoe":
        login(client, till)
        station = f"/pos/{b.pk}/{br.pk}/"
        assert b'data-can-credit="1"' in client.get(station).content
        api = "/api/v1" + station
        items = client.get(api+"items/", {"q": "shoe"}).json()
        assert {row["variant"]: set(row["options"].split(", ")) for row in items} == {
            a.pk: {"42", "Black"}, other.pk: {"40", "Red"}}
        payload = sale(shift, a, customer=c.pk, lines=[line(a, 2)], expected="22", cash="5")
        result = client.post(api+"checkout/", payload, content_type="application/json").json()
        assert D(result["total"]) == 22 and D(result["due"]) == 17
        assert client.get(result["url"]).status_code == 200
        assert client.post(api+"checkout/", payload, content_type="application/json").json() == result
        from apps.pos.models import Receipt
        due = Receipt.objects.get(document_id=result["id"])
        assert outstanding(due) == 17
    else:
        due = checkout(2,"22","0")
        assert outstanding(due)==22
    split = checkout(2,"22","10",bank="12")
    req = approved(till,reviewer,"sale_return",[line(a,1)],source=first.document_id,payout="cash")
    assert step(till,"post",req,shift=shift.pk).document.total==D("9.90")
    req = approved(till,reviewer,"exchange",[line(a,1)],source=split.document_id,payout="cash",
                   replacement={"lines":[line(other,1)]})
    assert step(till,"post",req,shift=shift.pk).document.settlement.exchanged==11
    req = approved(shop,reviewer,"purchase_return",[line(a,2)],source=purchase.pk,payout="credit")
    assert step(shop,"post",req).document.total==12
    assert account_due(purchase)==28
    command(shop,"payment",source=purchase.pk,account="Bank",amount=28)
    assert account_due(purchase)==0
    req = approved(shop,reviewer,"transfer",[line(a,2)],destination=dest.pk)
    assert step(shop,"dispatch",req).document.total==10
    assert not Balance.objects.filter(warehouse=dest).exists()
    with pytest.raises(PermissionDenied):
        step(shop,"receive",req)
    assert step(shop,"receive",req,branch=dest.branch).document.total==10
    step(shop,"post",approved(shop,reviewer,"adjust",[line(a,-1)]))
    book(shop,"expense",debit="Rent",credit="Cash",amount=3)
    post(*context(till),"collection",dict(shift=shift.pk,invoice=due.document_id,cash="7" if sector=="shoe" else "12",key=str(uuid4())))
    assert outstanding(due)==10
    extra = specialized(client,shop,till,shift,sector)
    drawer = D("41.80")+11*extra  # separate company cash expense is outside the shift
    assert shift_cash(shift)==drawer
    closed = operate(*context(till),"close",dict(shift=shift.pk,counted=str(drawer)))
    assert closed.counted == closed.expected == drawer
    login(client,shop,cashier)
    foreign = next(o for o in stores.values() if o!=b)
    for business, branch in [(foreign,Branch.objects.filter(business=foreign).first()),(b,dest.branch)]:
        assert client.get(f"/api/v1/pos/{business.pk}/{branch.pk}/items/").status_code==403
        assert client.get(f"/pos/{business.pk}/{branch.pk}/invoice/{first.document_id}/80mm/").status_code==403
    assert client.post("/switch/branch/",dict(business=b.pk,id=dest.branch_id)).status_code in (403,404)
    assert client.post("/switch/business/",dict(id=foreign.pk)).status_code in (403,404)
    for wrong in (dest, Warehouse.objects.filter(business=foreign).first()):
        with pytest.raises(Http404):
            command(shop,"order",warehouse=wrong.pk,contact=vendor.pk,lines=[line(a,1,6)])
    expiry = renew(b, listing)
    with patch("django.utils.timezone.now",return_value=expiry):
        with pytest.raises(PermissionDenied):
            operate(*context(till),"open",dict(register=reg.pk,opening="0"))
    audit(shop,dest,sector,extra)
    return till, first.document_id


def renew(b, listing):
    admin = User.objects.get(is_superuser=True)
    price = listing.edition.price_set.get(months=1)
    end = policy(b).term.ends
    for period in range(2):
        inv = billing.issue(b.owner,b.pk,price.pk,uuid4())
        pay = billing.submit(b.owner,b.pk,inv.pk,f"PAY-{b.pk}-{period}",inv.total,inv.currency)
        assert policy(b,end).state == "grace"
        billing.review(admin,pay.pk,True,"Matched simulation payment")
        inv.refresh_from_db()
        assert inv.coverage.starts == end
        end = inv.coverage.ends
        assert policy(b,inv.coverage.starts).state=="paid"
    assert policy(b,end).state=="grace"
    expired = policy(b,end+timedelta(days=2))
    assert expired.state=="expired" and not expired.permits("pos","write")
    return end+timedelta(days=2)


def audit(shop,dest,sector,extra):
    _,b,_,w,c,_ = shop
    # Expected flows in BDT. 10 @ 4 plus 10 @ 6 gives 5 weighted average.
    # A retains 2 discounted units, 2 credit units and 1 split unit. B replaces 1 A.
    revenue = 2*9 + 4*10 + 10*extra
    cost = (6+extra)*5
    tax = D(revenue)/10
    profit = revenue-cost-5-3+2
    additional_stock = 10 if extra else 0
    inventory = (10+2+3)*5 + additional_stock - 5*extra
    cash = D("19.80")+10+12-3+11*extra
    bank = 100-20-28+12
    assets = cash+bank+inventory+10
    expected = {"Cash":cash,"Bank":bank,"Receivables":10,"Stock":inventory,
                "Opening equity":-160-additional_stock,"Sales":-revenue,"Output tax":-tax,
                "Cost of goods sold":cost,"Purchase variance":-2,"Stock loss":5,"Rent":3}
    assert sum(expected.values()) == 0
    actual = Counter()
    docs = Document.objects.filter(business=b)
    assert PostingEvent.objects.filter(business=b).count() == docs.count()
    journals = 0
    for doc in docs.prefetch_related("journal__debit","journal__credit"):
        entries = list(doc.journal.all())
        if doc.operation=="order":
            assert not entries
            continue
        assert entries, doc.operation
        journals += 1
        signed = Counter()
        for pair in entries:
            assert pair.business_id == pair.debit.business_id == pair.credit.business_id == b.pk
            assert pair.debit_id != pair.credit_id and pair.amount>0
            signed[pair.debit.name] += pair.amount
            signed[pair.credit.name] -= pair.amount
        assert sum(signed.values()) == 0
        actual.update(signed)
    assert {k:v for k,v in actual.items() if v} == expected
    expected_units = {(w.pk,"A"):10,(dest.pk,"A"):2,(w.pk,"B"):3}
    if extra==1:
        expected_units[w.pk,"T"]=1
    if extra==2:
        expected_units.update({(w.pk,"I"):0,(w.pk,"S"):0})
    balances = {(r.warehouse_id,r.variant.sku):(r.qty,r.value)
                for r in Balance.objects.filter(business=b).select_related("variant")}
    assert balances == {k:(q,q*5) for k,q in expected_units.items()}
    quantities, values = Counter(), Counter()
    for m in Movement.objects.filter(business=b).select_related("variant","warehouse","document").order_by("pk"):
        assert m.document.business_id == m.variant.business_id == m.warehouse.business_id == b.pk
        key = m.warehouse_id,m.variant.sku
        quantities[key] += m.qty
        values[key] += m.value
        assert quantities[key]>=0 and values[key]>=0
    assert {k:(q,values[k]) for k,q in quantities.items()} == balances
    def rows(kind):
        return reports(shop,kind,all_branches=True)
    assert rows("stock")[1]["rows"] == [(inventory,inventory,0)]
    parties = {r[0]:r[1:] for r in rows("parties")[0]["rows"]}
    assert parties == {c.name:(10,0,10,0,0,0),"supplier":(0,0,0,0,0,0)}
    assert rows("profit")[0]["rows"][-1][-1]==profit
    left,right = rows("balance")
    assert left["rows"][-1][-1]==right["rows"][-1][-1]==assets
    print("SIM",sector,"journals",journals,"pairs",JournalTransfer.objects.filter(business=b).count(),
          "units",sum(quantities.values()),"stock",actual["Stock"],"profit",profit,
          "tax",-actual["Output tax"],"assets",assets,"cash",actual["Cash"],"bank",actual["Bank"])


@pytest.mark.django_db
def test_cycle(client,stores,offer):
    cycles = [exercise(client,stores,offer,sector) for sector in stores]
    # Use a valid local route with another tenant's real document ID.
    for till, own in cycles:
        login(client,till)
        base = f"/pos/{till[1].pk}/{till[2].pk}/invoice/"
        for _, pk in cycles:
            assert client.get(f"{base}{pk}/80mm/").status_code == (200 if pk==own else 404)
