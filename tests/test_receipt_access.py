import pytest
from django.urls import reverse

from apps.pos import services
from apps.pos.models import Receipt

from apps.authentication.models import User
from apps.pos.operations import operate
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import BranchAccess, Membership, Role
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import shop


@pytest.mark.django_db
def test_sale_without_print_and_immediate_revocation(client, shop, counter):
    _, business, branch, warehouse, _, _ = shop
    _, variant, _ = counter
    ctx = context(shop)
    user = User.objects.create_user("staff@example.invalid")
    role = Role.objects.create(business=business, name="Staff", grants=["pos.sell"])
    member = Membership.objects.create(business=business, user=user, role=role)
    assign_existing(BranchAccess.objects.create(business=business, membership=member, branch=branch))
    register = operate(*ctx, "register", {"name":"Second","warehouse":warehouse.pk,"prefix":"NEW"})
    shift = operate(user,*ctx[1:], "open", {"register":register.pk,"opening":"0"})
    draft = operate(user,*ctx[1:], "save", {"kind":"order","label":"Pickup",
                    "cart":{"lines":[{"variant":variant.pk,"qty":"1"}]}})
    login(client,shop,user)
    station = f"/pos/{business.pk}/{branch.pk}/"
    result = client.post("/api/v1"+station+"checkout/",
                         sale(shift,variant,draft=draft.pk,revision=draft.revision),
                         content_type="application/json").json()
    assert not result["can_print"] and result["url"] == station
    page = client.get(station).content
    assert b"Invoiced" in page and b"Delivered" not in page
    assert result["number"].encode() in page and b"/invoice/" not in page
    for grants, status in [(["pos.sell"],403), (["pos.sell","pos.print"],200), (["pos.sell"],403)]:
        role.grants = grants
        role.save()
        for paper in ("58mm","80mm","a4"):
            url = station + f"invoice/{result['id']}/{paper}/"
            response = client.get(url)
            assert response.status_code == status
            assert "no-store" in response["Cache-Control"]


@pytest.mark.django_db
@pytest.mark.parametrize("language,label", [("bn", "কাগজের মাপ"), ("en", "Paper size")])
def test_receipt_size_switch_keeps_one_sale(client, shop, counter, language, label):
    shift, item, _ = counter
    receipt = services.post(*context(shop), "sale", sale(shift, item))
    client.cookies["django_language"] = language
    login(client, shop)
    sizes = ("58mm", "80mm", "a4")
    urls = {paper: reverse("pos-receipt", args=[shop[1].pk, shop[2].pk, receipt.document_id, paper])
            for paper in sizes}
    for paper in (*sizes, "58mm"):
        response = client.get(urls[paper])
        assert response.status_code == 200 and "no-store" in response["Cache-Control"]
        html = response.content.decode()
        assert label in html and receipt.number in html and item.sku in html
        assert html.count('aria-current="page"') == 1
        assert f'aria-current="page" href="{urls[paper]}"' in html
        assert all(f'href="{url}"' in html for url in urls.values())
    assert Receipt.objects.get(business=shop[1]) == receipt
    assert services.shift_cash(shift) == 35
