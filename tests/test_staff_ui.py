import pytest
from django.urls import reverse

from apps.tenants.models import Branch, Grant, Role, Warehouse
from apps.tenants.presentation import BN
from tests.test_reporting import login
from tests.test_trading import shop
from tests.test_warehouse_access import staff, save

pytestmark = pytest.mark.django_db


def test_role_name_cannot_expand_access(client, shop, staff):
    member, restricted, worker = staff
    login(client, worker)
    role = member.role
    role.name = "Admin"
    role.grants = ["pos.sell", "warehouse.view"]
    role.save()
    pair = (shop[1].pk, shop[2].pk)
    pos = reverse("pos", args=pair)
    books = reverse("books", args=(*pair, "dashboard"))
    html = client.get("/app/").content.decode()
    assert "My tasks" in html and pos in html and "Store" in html
    assert "Restricted" not in html and books not in html
    assert "/manage/member/" not in html and "/platform/" not in html
    assert client.get(books).status_code == 403
    role.grants = ["books.view", "pos.review"]
    role.save()
    review = reverse("pos-variances", args=pair)
    html = client.get("/app/").content.decode()
    assert review in html and books in html and f'href="{pos}"' not in html
    assert "reports/trial/" not in html and "reports/cash/" not in html
    assert client.get(pos).status_code == 403
    save(shop, member.user, role, [shop[3], restricted])
    html = client.get("/app/").content.decode()
    assert "reports/trial/" in html and "reports/cash/" in html
    role.grants = []
    role.save()
    assert review not in client.get("/app/").content.decode()
    assert client.get(review).status_code == 403


def test_team_choices_and_unchanged_assignments(client, shop, staff):
    member, restricted, worker = staff
    login(client, shop)
    business, branch, warehouse = shop[1:4]
    url = reverse("edit", args=("member", member.pk))
    page = client.get(url)
    assert page.status_code == 200
    assert b'data-confirm' in page.content
    for name, selected in (("branches", branch), ("warehouses", warehouse)):
        field = page.context["form"][name]
        assert [item.data["value"].value for item in field if item.data["selected"]] == [selected.pk]
        assert f'type="checkbox" name="{name}"' in page.content.decode()
    other = Branch.objects.create(name="Other", business=business)
    second = Warehouse.objects.create(name="Side", business=business, branch=other)
    data = dict(business=business.pk, branch=branch.pk, branches=[branch.pk],
                warehouses=[second.pk], role=member.role_id, active="on")
    error = client.post(url, data)
    assert error.status_code == 200 and error.context["form"].non_field_errors()
    assert member.branchaccess_set.get().warehouseaccess_set.get().warehouse_id == warehouse.pk
    assert client.post(url, dict(data, warehouses=[restricted.pk])).status_code == 302
    assert member.branchaccess_set.get().warehouseaccess_set.get().warehouse_id == restricted.pk


def test_grants_render_once_and_round_trip(client, shop, staff):
    member, _, _ = staff
    login(client, shop)
    client.post("/language/setlang/", {"language": "bn", "next": "/app/"})
    url = reverse("edit", args=("role", member.role_id))
    page = client.get(url)
    assert set(BN) == set(Grant.values)
    html = page.content.decode()
    assert "দায়িত্ব বদলান" in html and all(text in html for text in BN.values())
    assert html.count('name="grants"') == len(Grant.values)
    assert client.post(url, dict(business=shop[1].pk, branch=shop[2].pk,
                                 name="Sales", grants=["pos.sell", "pos.print"])).status_code == 302
    assert Role.objects.get(pk=member.role_id).grants == ["pos.print", "pos.sell"]


def test_subscription_limits_hide_team_and_sell(client, shop, staff):
    from apps.subscriptions.models import Edition, Package
    from apps.tenants.models import BranchAccess, Membership
    from apps.tenants.services import open_business

    member, _, _ = staff
    edition = Edition.objects.create(package=Package.objects.create(name="Limited"),
                                     revision=1, features=["branch"], trial_days=7)
    business = open_business(shop[0], "Limited shop", trial_edition=edition)
    branch = Branch.objects.create(business=business, name="Outlet")
    role = Role.objects.create(business=business, name="Seller", grants=["pos.sell"])
    seller = Membership.objects.create(business=business, user=member.user, role=role)
    BranchAccess.objects.create(business=business, membership=seller, branch=branch)
    limited = (shop[0], business, branch)
    login(client, limited)
    owner_page = client.get("/app/").content
    assert b'id="team"' not in owner_page and b'/app/#team' not in owner_page
    assert client.get("/manage/member/").status_code == 403
    login(client, limited, member.user)
    page = client.get("/app/").content
    assert b'/pos/' not in page and b'/manage/role/' not in page
    assert client.get(reverse("pos", args=(business.pk, branch.pk))).status_code == 403
