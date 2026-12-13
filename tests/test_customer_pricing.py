from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.catalogue.models import PriceGroup, PriceRule
from apps.engagement.models import Promotion
from apps.pos.models import Receipt
from apps.tenants.models import AccessEvent, Business, Role
from apps.trading.models import Contact
from tests.test_corrections import approved, manager, reconcile, step
from tests.test_pos import counter, sale
from tests.test_reporting import login
from tests.test_trading import line, shop

pytestmark = pytest.mark.django_db


def test_assignment_scope(client, shop, manager):
    user, b, br, _, c, _ = shop
    group = PriceGroup.objects.create(business=b, name="Trade")
    other = Business.objects.create(owner=user, name="Other")
    foreign = PriceGroup.objects.create(business=other, name="Secret")
    url = f"/trade/{b.pk}/{br.pk}/contacts/{c.pk}/edit/"
    data = dict(name=c.name, customer="on", supplier="on", credit_limit="100")
    login(client, shop)
    assert b"Secret" not in client.get(url).content
    assert client.post(url, dict(data, price_group=foreign.pk)).status_code == 200
    with pytest.raises(IntegrityError), transaction.atomic():
        Contact.objects.filter(pk=c.pk).update(price_group=foreign)
    assert client.post(url, dict(data, price_group=group.pk)).status_code == 302
    assert AccessEvent.objects.filter(actor=user, action="contact.pricing", target_id=c.pk).exists()
    Role.objects.filter(business=b, name="Stock supervisor").update(grants=["contact.edit","trade.view"])
    login(client, shop, manager)
    assert client.post(url, dict(data, price_group="")).status_code == 403
    assert client.post(url, data).status_code == 302
    c.refresh_from_db()
    assert c.price_group == group


def test_group_sale_and_original_return(client, shop, counter, manager):
    user, b, br, _, c, _ = shop
    shift, a, _ = counter
    group = PriceGroup.objects.create(business=b, name="Dealer")
    c.price_group = group
    c.save()
    today = timezone.localdate()
    for branch, qty, amount in [(None, 1, 9), (br, 1, 8), (br, 2, 7)]:
        PriceRule.objects.create(business=b, branch=branch, variant=a, group=group,
                                 min_quantity=qty, amount=amount, starts=today)
    Promotion.objects.create(business=b, branch=br, code="TEN", percent=10, starts=today, ends=today)
    login(client, shop)
    api = f"/api/v1/pos/{b.pk}/{br.pk}/"
    assert client.get(api+"items/?barcode=A").json()[0]["price"] == "10.00"
    assert client.get(api+"items/", {"customer":c.pk,"barcode":"A"}).json()[0]["price"] == "8.00"
    assert client.get(api+"items/?customer=999999").status_code == 404
    cart = dict(customer=c.pk, lines=[line(a,2)], promotion="TEN")
    def submit(action, payload):
        return client.post(api+action+"/", payload, content_type="application/json")

    assert submit("preview", dict(cart, group=group.pk)).status_code == 400
    assert submit("preview", dict(cart, lines=[dict(line(a,2), price="1")])).status_code == 400
    assert Decimal(submit("preview", cart).json()["total"]) == Decimal("12.60")
    a.minimum = 7
    a.save(update_fields=["minimum"])
    assert submit("preview", cart).status_code == 400
    a.minimum = 0
    a.save(update_fields=["minimum"])
    data = sale(shift, a, cash="12.60", expected="12.60", **cart)
    assert submit("checkout", dict(data, expected="18")).status_code == 400
    response = submit("checkout", data)
    assert response.status_code == 200, response.content
    receipt = Receipt.objects.get(document_id=response.json()["id"])
    assert receipt.snapshot["lines"][0]["price"] == "7.00"
    assert b"7.00" in client.get(response.json()["url"]).content
    c.price_group = None
    c.save()
    req = approved(shop, manager, "sale_return", [line(a,1)], source=receipt.document_id, payout="bank")
    assert step(shop,"post",req).document.total == Decimal("6.30")
    reconcile(shop)
