from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import IntegrityError, close_old_connections, connections, transaction
from django.urls import reverse
from django.utils import timezone

from apps.authentication.models import User
from apps.corrections.returns import store_balance
from apps.engagement import notifications
from apps.engagement.benefits import point_balance
from apps.engagement.models import Benefit, ConsentEvent, Delivery, Profile
from apps.engagement.services import command
from apps.pos import services as pos
from apps.subscriptions.models import Account
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from apps.tenants.services import open_business
from apps.trading.models import JournalTransfer
from apps.trading.services import KeyConflict
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_pos import context, counter, sale
from tests.test_trading import shop, line

pytestmark = pytest.mark.django_db


def execute(shop,op,**data):
    if op in ("redeem","claim","issue","schedule"):
        data.setdefault("key",uuid4())
    return command(*context(shop),op,data)


def enroll(shop,**fields):
    return execute(shop,"profile",contact=shop[4].pk,enrolled=True,evidence="Opt-in at checkout",**fields)[0]


def test_promotion_points_commission_and_partial_returns(shop,counter,manager):
    shift,a,_ = counter
    group,_ = execute(shop,"group",name="Retail club")
    profile = enroll(shop,group=group.pk)
    today = timezone.localdate()
    execute(shop,"promotion",code="CLUB",group=group.pk,starts=today,ends=today,percent=10,active=True)
    execute(shop,"reward",points_per_hundred=100,point_value=".50")
    member = Membership.objects.get(business=shop[1],user=shop[0])
    execute(shop,"commission",member=member.pk,percent=10)
    data = sale(shift,a,lines=[line(a,2)],promotion="club",cash=18,expected=18)
    with pytest.raises(ValidationError):
        pos.post(*context(shop),"sale",data)
    data["customer"] = shop[4].pk
    receipt = pos.post(*context(shop),"sale",data)
    assert pos.post(*context(shop),"sale",data)==receipt
    assert point_balance(profile)==18
    assert receipt.document.benefits.get(kind="commission").value==Decimal("1.80")
    execute(shop,"redeem",profile=profile.pk,points=12)
    assert point_balance(profile)==6 and store_balance(shop[4])==6
    execute(shop,"commission",member=member.pk,percent=80)
    for _ in range(2):
        req = approved(shop,manager,"sale_return",[line(a,1)],source=receipt.document_id,payout="bank")
        step(shop,"post",req)
    assert point_balance(profile)==-12
    assert sum(Benefit.objects.filter(member=member).values_list("value",flat=True))==0
    assert JournalTransfer.objects.filter(credit__name="Commission payable").get().amount==Decimal("1.80")
    assert sum(JournalTransfer.objects.filter(debit__name="Commission payable").values_list("amount",flat=True))==Decimal("1.80")
    with pytest.raises(ValidationError):
        execute(shop,"redeem",profile=profile.pk,points=1)
    with pytest.raises(IntegrityError),transaction.atomic():
        Benefit.objects.filter(profile=profile).update(points=0)
    reconcile(shop)


def test_gift_card_wallet_and_pos(shop,counter):
    shift,a,_ = counter
    profile = enroll(shop)
    key = uuid4()
    issue,code = execute(shop,"issue",amount=10,tender="Bank",key=key)
    assert execute(shop,"issue",amount=10,tender="Bank",key=key)==(issue,code)
    with pytest.raises(KeyConflict):
        execute(shop,"issue",amount=12,tender="Bank",key=key)
    claim_key = uuid4()
    claimed,_ = execute(shop,"claim",profile=profile.pk,code=code,amount=7,key=claim_key)
    assert execute(shop,"claim",profile=profile.pk,code=code,amount=7,key=claim_key)[0]==claimed
    with pytest.raises(ValidationError):
        execute(shop,"claim",profile=profile.pk,code=code,amount=4)
    assert store_balance(shop[4])==7
    receipt = pos.post(*context(shop),"sale",sale(shift,a,customer=shop[4].pk,credit=7,cash=3))
    assert receipt.credit==7 and store_balance(shop[4])==0
    assert issue.journal.get().credit.name=="Gift card liability"
    assert claimed.journal.get().debit.name=="Gift card liability"
    reconcile(shop)


@pytest.mark.django_db(transaction=True)
def test_competing_gift_claims(shop):
    profile = enroll(shop)
    _,code = execute(shop,"issue",amount=5,tender="Cash")
    barrier = Barrier(2)
    def redeem():
        close_old_connections()
        try:
            barrier.wait(timeout=10)
            execute(shop,"claim",profile=profile.pk,code=code,amount=5)
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(lambda _:redeem(),range(2)))
    assert sorted(results)==[False,True] and store_balance(shop[4])==5


def test_consent_jobs_and_unsubscribe(shop,client):
    profile = enroll(shop,email="person@example.invalid",email_consent=True)
    template,_ = execute(shop,"template",name="Visit",channel="email",body="Hello {customer}")
    due = timezone.now()-timedelta(minutes=1)
    data = dict(profile=profile.pk,template=template.pk,due=due,key=uuid4())
    job,_ = execute(shop,"schedule",**data)
    assert execute(shop,"schedule",**data)[0]==job
    call_command("run_engagement_jobs",limit=1)
    job.refresh_from_db()
    assert job.state=="simulated"
    pending,_ = execute(shop,"schedule",**{**data,"key":uuid4()})
    url = reverse("crm-unsubscribe",args=[notifications.unsubscribe_token(profile,"email")])
    assert client.get(url).status_code==200 and Profile.objects.get(pk=profile.pk).email_consent
    assert client.post(url).status_code==200
    with pytest.raises(ValidationError,match="consent changed"):
        execute(shop,"profile",contact=shop[4].pk,revision=profile.revision,email=profile.email,email_consent=True,
                evidence="Stale profile tab")
    call_command("run_engagement_jobs")
    pending.refresh_from_db()
    assert pending.state=="suppressed" and ConsentEvent.objects.filter(actor=None).count()==1
    with pytest.raises(ValidationError):
        execute(shop,"schedule",**{**data,"key":uuid4()})


def test_public_projection_and_private_workflows(shop,counter,client):
    _,a,_ = counter
    lead,_ = execute(shop,"lead",name="Private lead",stage="new")
    task,_ = execute(shop,"follow",lead=lead.pk,due=timezone.localdate(),note="Private note")
    assert execute(shop,"done",followup=task.pk)[0].done
    pub,_ = execute(shop,"publish",title="Public footwear",active=True,prices=False)
    execute(shop,"listing",variant=a.pk,title="Red sandals",category="Shoes",visible=True)
    url = reverse("crm-public",args=[pub.token])
    html = client.get(url).content.decode()
    assert "Red sandals" in html and "Private note" not in html and "Private lead" not in html and "BDT" not in html
    assert "Red sandals" not in client.get(url,{"category":"Other"}).content.decode()
    execute(shop,"publish",title="Public footwear",active=True,prices=True)
    assert "10.00 BDT" in client.get(url).content.decode()
    user,business,branch,*_ = shop
    client.force_login(user)
    session=client.session
    session.update({"business":business.pk,"branch":branch.pk})
    session.save()
    assert b"data:image/png;base64" in client.get(reverse("crm",args=[business.pk,branch.pk])).content
    execute(shop,"publish",title="Public footwear",active=False,prices=True)
    assert client.get(url).status_code==404
    execute(shop,"publish",title="Public footwear",active=True,prices=True)
    Account.objects.filter(business=business).update(cancelled=True)
    assert client.get(url).status_code==404


def test_branch_tenant_and_dispatch_authority(shop):
    owner,business,branch,*_ = shop
    profile=enroll(shop,phone="+8801700000000",sms_consent=True)
    template,_=execute(shop,"template",name="Reminder",channel="sms",body="Visit {business}")
    other=open_business(owner,"Second tenant")
    alt=Branch.objects.create(business=other,name="Other")
    with pytest.raises(ValidationError):
        command(owner,{"business":other.pk,"branch":alt.pk},other.pk,alt.pk,"schedule",
                dict(profile=profile.pk,template=template.pk,due=timezone.now(),key=uuid4()))
    sender=User.objects.create_user("sender@example.invalid")
    role=Role.objects.create(business=business,name="Sender",grants=["messaging.send"])
    member=Membership.objects.create(user=sender,business=business,role=role)
    BranchAccess.objects.create(business=business,branch=branch,membership=member)
    session={"business":business.pk,"branch":branch.pk}
    due=timezone.now()-timedelta(minutes=1)
    with pytest.raises(PermissionDenied):
        command(sender,session,business.pk,branch.pk,"issue",dict(tender="Cash",amount=5,key=uuid4()))
    job,_=command(sender,session,business.pk,branch.pk,"schedule",dict(profile=profile.pk,template=template.pk,due=due,key=uuid4()))
    member.active=False
    member.save(update_fields=["active"])
    assert notifications.run_one()=="suppressed"
    assert Delivery.objects.get(pk=job.pk).state=="suppressed"


def test_adapter_retry_idempotency_and_ambiguous_delivery(shop,settings,monkeypatch):
    from unittest.mock import patch
    profile=enroll(shop,phone="+8801700000000",sms_consent=True)
    template,_=execute(shop,"template",name="SMS reminder",channel="sms",body="Hello {customer}")
    settings.ENGAGEMENT_PUBLIC_ORIGIN="https://catalogue.example.invalid"
    settings.ENGAGEMENT_SMS_ADAPTER="deployment.send_sms"
    calls=[]
    def adapter(**kwargs):
        calls.append(kwargs)
        if len(calls)==1:
            raise notifications.RetryLater
        return True
    monkeypatch.setattr(notifications,"import_string",lambda _:adapter)
    data=dict(profile=profile.pk,template=template.pk,due=timezone.now()-timedelta(minutes=1),key=uuid4())
    job,_=execute(shop,"schedule",**data)
    assert notifications.run_one()=="pending" and notifications.run_one() is None
    assert execute(shop,"schedule",**data)[0]==job
    Delivery.objects.filter(pk=job.pk).update(next_attempt=timezone.now()-timedelta(seconds=1))
    with patch("django.core.signing.time.time", return_value=2000000000):
        assert notifications.run_one()=="sent"
    assert calls[0]==calls[1] and calls[0]["recipient"]==profile.phone and "/unsubscribe/" in calls[0]["body"]
    execute(shop,"schedule",**{**data,"key":uuid4()})
    def unknown(**kwargs):
        raise TimeoutError
    monkeypatch.setattr(notifications,"import_string",lambda _:unknown)
    assert notifications.run_one()=="uncertain" and notifications.run_one() is None
    token = calls[0]["body"].split("/unsubscribe/")[1].rstrip("/")
    notifications.unsubscribe(token)
    assert not Profile.objects.get(pk=profile.pk).sms_consent


def test_email_adapter_renders_optout_without_network(shop,settings,monkeypatch):
    from django.core import mail
    from django.core.mail.backends.locmem import EmailBackend
    profile=enroll(shop,email="subscriber@example.invalid",email_consent=True)
    template,_=execute(shop,"template",name="Follow-up",channel="email",body="Hello {customer} from {business}")
    execute(shop,"schedule",profile=profile.pk,template=template.pk,due=timezone.now()-timedelta(seconds=5))
    settings.ENGAGEMENT_EMAIL_ADAPTER="smtp"
    settings.ENGAGEMENT_PUBLIC_ORIGIN="https://shop.example.invalid"
    monkeypatch.setattr(notifications,"get_connection",lambda *args,**kwargs:EmailBackend())
    assert notifications.run_one()=="sent"
    msg=mail.outbox[-1]
    assert msg.to==[profile.email] and profile.contact.name in msg.body and "https://shop.example.invalid/unsubscribe/" in msg.body


@pytest.mark.parametrize("prices", [False, True])
@pytest.mark.parametrize("visible", [False, True])
@pytest.mark.parametrize("active", [False, True])
def test_public_listing_matrix(shop, counter, client, prices, visible, active):
    _, item, other = counter
    category = 'Blue  & "red"'
    pub, _ = execute(shop, "publish", title="Shop", active=True, prices=prices)
    execute(shop, "listing", variant=item.pk, title="Pair", category=category, visible=visible)
    execute(shop, "listing", variant=other.pk, title="Bag", category="Accessories", visible=True)
    item.product.active = active
    item.product.save(update_fields=["active"])
    url = reverse("crm-public", args=[pub.token])
    for selected in ("", category, "Accessories", "Unknown"):
        response = client.get(url, {"category": selected, "prices": int(not prices)})
        assert response.status_code == 200 and "no-store" in response["Cache-Control"]
        html = response.content.decode()
        expected = []
        if selected in ("", "Accessories"):
            expected.append(("Bag", "Accessories"))
        if active and visible and selected in ("", category):
            expected.append(("Pair", category))
        assert list(response.context["page"]) == [
            row + ((Decimal("10"),) if prices else ()) for row in expected
        ]
        assert ('value="Blue  &amp; &quot;red&quot;"' in html) == (active and visible)
        assert html.count("10.00 BDT") == (len(expected) if prices else 0)
        assert ("Pair" in html) == (active and visible and selected in ("", category))


def test_public_filters_bound_to_publication(shop, counter, client):
    _, item, _ = counter
    second = Branch.objects.create(business=shop[1], name="Outlet")
    for target, prices, name in [(shop, False, "Main"), ((*shop[:2], second, *shop[3:]), True, "Outlet")]:
        pub, _ = execute(target, "publish", title=name, active=True, prices=prices)
        execute(target, "listing", variant=item.pk, title=name + " pair", category=name, visible=True)
        if not prices:
            url = reverse("crm-public", args=[pub.token])
    html = client.get(url).content.decode()
    assert "Main pair" in html and "Outlet" not in html and "BDT" not in html
    for value in ("bad\x00category", "a" * 81):
        assert client.get(url, {"category": value}).status_code == 404


def test_public_pages_separate_tenants(shop, client):
    from apps.catalogue.models import Product, Unit, Variant
    from apps.engagement.models import Listing

    business = shop[1]
    foreign = open_business(shop[0], "Second shop")
    outlet = Branch.objects.create(business=foreign, name="Outlet")
    for tenant, branch, count in [(foreign, outlet, 1), (business, shop[2], 25)]:
        unit = Unit.objects.create(business=tenant, name="Pair", dimension="count")
        for index in range(count):
            code = f"P{index:02d}"
            product = Product.objects.create(business=tenant, unit=unit, name=code, kind="simple")
            variant = Variant.objects.create(business=tenant, product=product, sku=code, barcode=code, retail=99)
            Listing.objects.create(business=tenant, branch=branch, variant=variant, category="Shoes",
                                   title=code if tenant == business else "Foreign", visible=True)
    pub, _ = execute(shop, "publish", title="Shop", active=True, prices=False)
    url = reverse("crm-public", args=[pub.token])
    for prices in (False, True):
        execute(shop, "publish", title="Shop", active=True, prices=prices)
        for page, count in [(1, 24), (2, 1)]:
            response = client.get(url, {"category": "Shoes", "page": page, "business": foreign.pk})
            html = response.content.decode()
            assert response.context["page"].paginator.count == 25
            assert "Foreign" not in html and ("P24" in html) == (page == 2)
            assert html.count("99.00 BDT") == (count if prices else 0)
            assert "category=Shoes" in html
