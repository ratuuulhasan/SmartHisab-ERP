from datetime import timedelta
from decimal import Decimal

import pytest
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.accounting.overview import change
from apps.catalogue.models import Variant
from apps.pos import services as pos
from apps.tenants.models import Branch, Business, Warehouse
from apps.trading.models import StockThreshold
from tests.test_corrections import approved, manager, step
from tests.test_industry import config, rule
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def urls(client, shop, user=None):
    base = login(client, shop, user)
    return "/api/v1" + base + "overview/", base.replace("reports/", "stock-alerts/")


def today():
    return dict(start=timezone.localdate(), end=timezone.localdate())


def test_net_sales_profit_and_returns(client, shop, counter, manager):
    shift, variant, _ = counter
    api, _ = urls(client, shop)
    invoice = pos.post(*context(shop), "sale", sale(shift, variant))
    step(shop, "post", approved(shop, manager, "sale_return", [line(variant, ".5")],
                               source=invoice.document_id, payout="bank"))
    response = client.get(api, today())
    assert response.status_code == 200
    data = response.json()
    assert Decimal(data["values"]["Net sales"]) == 5
    assert Decimal(data["values"]["Gross margin"]) == 3
    assert Decimal(data["values"]["Net profit"]) == Decimal(data["days"][-1][3]) == 3
    assert Decimal(data["best"][0][2]) == Decimal(".5")
    assert data["invoices"][0][0] == invoice.number
    assert data["recent"][0][2] == "sale_return"
    assert data["comparison"]["Net sales"][1] is None
    assert client.get(api, dict(today(), all_branches=1)).status_code == 400
    assert client.get(api, dict(today(), start="2026-02-30")).status_code == 400
    before = timezone.localdate() - timedelta(days=1)
    historical = client.get(api, dict(start=before, end=before)).json()
    assert historical["best"] == historical["invoices"] == historical["recent"] == []
    assert change(Decimal("11"), Decimal("10")) == "10.0"
    assert change(Decimal("2"), Decimal("-1")) is None


def test_product_threshold_scope_and_totals(client, shop):
    owner, business, branch, warehouse, _, (a, b) = shop
    api, settings = urls(client, shop)
    url = settings + f"?warehouse={warehouse.pk}"
    assert client.get(url + "&q=A").status_code == 200
    post = dict(product=a.product_id, minimum="3.5", previous="")
    assert client.post(url, post).status_code == 302
    assert client.post(url, post).status_code == 302
    assert client.post(url, dict(post, minimum="4")).status_code == 409
    assert client.post(url, dict(post, minimum="-1")).status_code == 400
    assert StockThreshold.objects.get().minimum == Decimal("3.5")
    assert client.get(api, today()).json()["stock"]["count"] == 1
    v = Variant.objects.create(business=business, product=a.product, sku="A2", combination="size-42", barcode="A2", retail=10)
    command(shop, "opening", warehouse=warehouse.pk, lines=[line(a, 2, 1), line(v, "1.5", 2)])
    row = client.get(api, today()).json()["stock"]["rows"][0]
    assert Decimal(row[3]) == Decimal(row[4]) == Decimal("3.5")
    assert client.post(url, dict(post, previous="3.5", minimum="3")).status_code == 302
    assert client.get(api, today()).json()["stock"]["count"] == 0
    second = Branch.objects.create(business=business, name="Other")
    other = Warehouse.objects.create(business=business, branch=second, name="Remote")
    assert client.post(settings + f"?warehouse={other.pk}", post).status_code == 404
    foreign = Business.objects.create(owner=owner, name="Foreign")
    distant = Branch.objects.create(business=foreign, name="Foreign")
    outside = Warehouse.objects.create(business=foreign, branch=distant, name="Foreign")
    assert client.post(settings + f"?warehouse={outside.pk}", post).status_code == 404
    with pytest.raises(IntegrityError), transaction.atomic():
        StockThreshold.objects.create(business=business, warehouse=outside, product=b.product)
    assert client.post(url, dict(post, previous="3", clear="yes")).status_code == 302
    assert not StockThreshold.objects.exists()


def test_restricted_warehouse_and_owner_only_limits(client, shop, staff):
    member, second, worker = staff
    api, limits = urls(client, shop, member.user)
    assert client.get(api, today()).status_code == 403
    assert client.get(limits).status_code == 403
    assert client.post(limits + f"?warehouse={shop[3].pk}", {"minimum": 1, "product": shop[5][0].product_id}).status_code == 403
    assert not StockThreshold.objects.exists()


def test_expiry_window_and_feature(client, shop):
    api, _ = urls(client, shop)
    assert "expiry" not in client.get(api, today()).json()
    config(shop, "grocery", ["trace_stock"])
    v = shop[5][0]
    rule(shop, v, "batch")
    po = command(shop, "order", warehouse=shop[3].pk, contact=shop[4].pk, lines=[line(v, 3, 2)])
    tracking = "\n".join(f"A | {code} | 1 | {timezone.localdate()+timedelta(days=days)}"
                         for code, days in [("OLD", -1), ("SOON", 30), ("LATER", 31)])
    command(shop, "receive", source=po.pk, lines=[line(v, 3)], tracking=tracking)
    assert [row[2] for row in client.get(api, today()).json()["expiry"]] == ["OLD", "SOON"]



def test_customer_and_supplier_alerts_match_settlements(client, shop, counter):
    api, _ = urls(client, shop)
    shift, variant, _ = counter
    supplier = shop[4]
    invoice = pos.post(*context(shop), "sale", sale(shift, variant, customer=supplier.pk, cash="4"))
    order = command(shop, "order", warehouse=shop[3].pk, contact=supplier.pk, lines=[line(variant, 2, 5)])
    receipt = command(shop, "receive", source=order.pk, lines=[line(variant, 2)])
    command(shop, "payment", source=receipt.pk, account="Bank", amount=2)
    data = client.get(api, today()).json()
    assert Decimal(data["customers"][0][1]) == invoice.due == 6
    assert Decimal(data["suppliers"][0][1]) == Decimal(data["values"]["Supplier due"]) == 8
    assert client.get(data["suppliers"][0][2]).status_code == 200


def test_limits_and_overview_denied_after_cancellation(client, shop, counter):
    from apps.subscriptions.models import Account
    api, settings = urls(client, shop)
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(api, today()).status_code == 403
    assert client.post(settings + f"?warehouse={shop[3].pk}",
                       {"product": shop[5][0].product_id, "minimum": "9"}).status_code == 403
    assert not StockThreshold.objects.exists()



def test_overview_hides_foreign_balances_and_denies_foreign_product(client, shop, counter):
    from apps.catalogue.models import Product, Unit
    api, settings = urls(client, shop)
    owner, business, branch, warehouse, _, (a, b) = shop
    foreign = Business.objects.create(owner=owner, name="Other tenant")
    unit = Unit.objects.create(business=foreign, name="Piece", dimension="count")
    product = Product.objects.create(business=foreign, name="Private", unit=unit, kind="simple")
    target = settings + f"?warehouse={warehouse.pk}"
    assert client.post(target, {"product": product.pk, "minimum": "11"}).status_code == 404
    with pytest.raises(IntegrityError), transaction.atomic():
        StockThreshold.objects.create(business=business, warehouse=warehouse, product=product)
    other = Branch.objects.create(business=business, name="Other branch")
    remote = Warehouse.objects.create(business=business, branch=other, name="Remote")
    StockThreshold.objects.create(business=business, warehouse=remote, product=a.product, minimum=8)
    assert client.get(api, today()).json()["stock"]["count"] == 0
    assert client.get(api.replace(f"/{branch.pk}/reports/", f"/{other.pk}/reports/"), today()).status_code == 403
    assert client.get(api.replace(f"/books/{business.pk}/", f"/books/{foreign.pk}/"), today()).status_code == 403


def test_positive_baseline_and_empty_stock(client, shop):
    api, _ = urls(client, shop)
    from tests.test_accounting import book
    book(shop, "account", name="Rent", code="5400", kind="expense", flow="operating")
    yesterday = timezone.localdate() - timedelta(days=1)
    book(shop, "expense", debit="Rent", credit="Cash", amount=10, date=yesterday)
    book(shop, "expense", debit="Rent", credit="Cash", amount=12)
    a = shop[5][0]
    StockThreshold.objects.create(business=shop[1], warehouse=shop[3], product=a.product, minimum=0)
    data = client.get(api, today()).json()
    assert Decimal(data["comparison"]["Expenses excluding cost of goods"][1]) == 20
    assert Decimal(data["stock"]["rows"][0][3]) == 0
    assert Decimal(data["days"][-1][3]) == -12


def test_books_only_margin_and_expense_scope(client, shop, counter):
    from apps.authentication.models import User
    from apps.tenants.models import Role
    from tests.test_accounting import book
    from tests.test_warehouse_access import save

    shift, item, _ = counter
    pos.post(*context(shop), "sale", sale(shift, item))
    book(shop, "account", name="Rent", code="5400", kind="expense", flow="operating")
    book(shop, "expense", debit="Rent", credit="Cash", amount=2)
    user = User.objects.create_user("reader@example.invalid")
    role = Role.objects.create(business=shop[1], name="Reader", grants=["books.view"])
    save(shop, user, role, [shop[3]])
    api, _ = urls(client, shop, user)
    response = client.get(api, today())
    assert response.status_code == 200
    data = response.json()
    assert not {"customers", "suppliers", "invoices", "best"}.intersection(data)
    assert Decimal(data["values"]["Gross margin"]) == 6
    assert Decimal(data["values"]["Expenses excluding cost of goods"]) == 2
    assert Decimal(data["values"]["Net profit"]) == 4
    assert Decimal(data["comparison"]["Gross margin"][0]) == 0
    for extra in (["trade.view"], ["pos.sell"], ["trade.view", "pos.sell"]):
        role.grants = ["books.view", *extra]
        role.save(update_fields=["grants"])
        data = client.get(api, today()).json()
        assert Decimal(data["values"]["Gross margin"]) == 6
        assert ("customers" in data) == ("suppliers" in data) == ("trade.view" in extra)
        assert ("invoices" in data) == ("pos.sell" in extra)
        assert "best" not in data
    role.grants = ["trade.view"]
    role.save(update_fields=["grants"])
    assert client.get(api, today()).status_code == 403
