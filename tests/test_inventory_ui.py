from datetime import timedelta

import pytest
from django.utils import timezone

from apps.catalogue.models import Variant
from apps.trading.models import Balance, StockThreshold
from tests.test_industry import config, rule
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def test_stock_limits_search_whole_product_and_location(client, shop, staff):
    _, business, branch, warehouse, _, (a, b) = shop
    member, hidden, worker = staff
    login(client, shop, worker[0])
    url = f"/trade/{business.pk}/{branch.pk}/"
    v = Variant.objects.create(business=business, product=a.product, sku="SH42", combination="size42", barcode="0042", retail=5)
    limit = StockThreshold.objects.create(business=business, warehouse=warehouse, product=a.product, minimum=3)
    StockThreshold.objects.create(business=business, warehouse=hidden, product=b.product, minimum=15)
    assert client.get(url + "?stock=low").context["page"][0]["available"] == 0
    command(shop, "opening", warehouse=warehouse.pk, lines=[line(a, 2, 1), line(v, 2, 2)])
    command(shop, "opening", warehouse=hidden.pk, lines=[line(b, 1, 1)])
    assert not list(client.get(url + "?stock=low&q=SH42").context["page"])
    limit.minimum = 4
    limit.save()
    assert client.get(url + "?stock=low&q=0042").context["page"][0]["available"] == 4
    assert client.get(url + "?stock=low").context["page"].paginator.count == 1
    assert client.get(url + "?stock=items").context["page"].paginator.count == 2
    assert client.get(url + f"?stock=items&warehouse={hidden.pk}").status_code == 403
    assert client.get(url + "?stock=expiry").status_code == 403
    assert client.get(f"/trade/{business.pk+1}/{branch.pk}/?stock=items").status_code == 403
    assert client.get(f"/trade/{business.pk}/{branch.pk+1}/?stock=items").status_code == 403
    assert client.get(url + f"stock/{Balance.objects.get(warehouse=hidden).pk}/").status_code == 404
    assert list(client.get(f"/catalogue/{business.pk}/labels/?sku=SH42").context["form"].initial["variants"]) == [v.pk]


def test_stock_expiry_window(client, shop):
    login(client, shop)
    config(shop, "grocery", ["trace_stock"])
    variant = shop[5][0]
    rule(shop, variant, "batch")
    order = command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk, lines=[line(variant, 3, 2)])
    tracking = "\n".join(f"A | {code} | 1 | {timezone.localdate()+timedelta(days=days)}"
                         for code, days in [("OLD", -1), ("SOON", 30), ("LATER", 31)])
    command(shop, "receive", source=order.pk, lines=[line(variant, 3)], tracking=tracking)
    page = client.get(f"/trade/{shop[1].pk}/{shop[2].pk}/?stock=expiry").context["page"]
    assert [row["identity__code"] for row in page] == ["OLD", "SOON"]


def test_unconfigured_empty_stock_and_filter_validation(client, shop):
    login(client, shop)
    url = f"/trade/{shop[1].pk}/{shop[2].pk}/"
    a = shop[5][0]
    opening = command(shop, "opening", warehouse=shop[3].pk, lines=[line(a, 2, 3)])
    command(shop, "reverse", source=opening.pk)
    page = client.get(url + "?stock=low").context["page"]
    assert len(page) == 1 and page[0]["available"] == 0 and page[0]["minimum"] is None
    assert client.get(url + "?stock=items&warehouse=bad").context.get("page") is None
    assert client.get(url + "?stock=items&q=missing").context["page"].paginator.count == 0
