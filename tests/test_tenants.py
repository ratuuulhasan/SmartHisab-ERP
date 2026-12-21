import pytest
from tests.mfa_fixtures import verified_session
from django.db import IntegrityError, connection, transaction

from apps.authentication.models import User
from apps.tenants.models import Branch, BranchAccess, Membership, Role, Warehouse
from apps.tenants.services import open_business

pytestmark = pytest.mark.django_db


@pytest.fixture
def setup(client, configured_trial):
    owner = User.objects.create_user("owner@example.com")
    worker = User.objects.create_user("worker@example.com")
    shop = open_business(owner, "North Traders")
    other = open_business(worker, "South Goods")
    a = Branch.objects.create(business=shop, name="A")
    b = Branch.objects.create(business=shop, name="B")
    foreign = Branch.objects.create(business=other, name="A")
    role = Role.objects.create(business=shop, name="Supervisor", grants=["warehouse.view", "warehouse.create"])
    member = Membership.objects.create(business=shop, user=worker, role=role)
    BranchAccess.objects.create(business=shop, membership=member, branch=a)
    client.force_login(worker)
    assert client.post("/api/v1/businesses/switch/", {"business_id": shop.pk}).status_code == 204
    assert client.post("/api/v1/branches/switch/", {"business_id": shop.pk, "branch_id": a.pk}).status_code == 204
    return shop, other, a, b, foreign, member


def test_scoped_lists_role_and_documents(client, setup):
    shop, other, a, b, foreign, member = setup
    for branch in (a, b, foreign):
        depot = Warehouse.objects.create(branch=branch, business=branch.business, name=f"Depot {branch.pk}")
        if branch == a:
            from tests.warehouse_fixtures import assign
            assign(member, depot)
    assert client.get("/api/v1/branches/").json()["results"] == [{"id": a.pk, "name": a.name}]
    assert [w["branch_id"] for w in client.get("/api/v1/warehouses/").json()["results"]] == [a.pk]
    assert client.get("/manage/role/").status_code == 403
    assert client.get("/manage/member/").status_code == 403
    assert client.get("/app/").status_code == 200
    assert client.post("/manage/warehouse/", {"name": "New", "business": shop.pk, "branch": a.pk}).status_code == 302
    assert Warehouse.objects.filter(name="New", branch=a, business=shop).exists()
    member.role.grants = []
    member.role.save()
    assert client.get("/api/v1/warehouses/").status_code == 403
    assert client.get("/manage/warehouse/").status_code == 403


def test_business_switch_clears_branch_and_rejects_unowned(client, setup):
    shop, other, a, b, foreign, member = setup
    stranger = open_business(shop.owner, "Unlisted")
    ids = {r["id"] for r in client.get("/api/v1/businesses/").json()["results"]}
    assert ids == {shop.pk, other.pk}
    assert client.post("/api/v1/businesses/switch/", {"business_id": stranger.pk}).status_code == 404
    assert client.session["business"] == shop.pk
    assert client.post("/switch/business/", {"id": other.pk}).status_code == 302
    assert "branch" not in client.session
    assert client.get("/manage/role/").status_code == 200
    assert client.post("/manage/business/", {"business": shop.pk, "branch": "", "name": "Stale"}).status_code == 403


@pytest.mark.parametrize("which", ["same_business_unassigned", "different_business"])
def test_branch_switch_denial_and_unchanged_selection(client, setup, which):
    shop, other, a, b, foreign, member = setup
    target = b if which == "same_business_unassigned" else foreign
    assert client.post("/api/v1/branches/switch/", {"business_id": shop.pk, "branch_id": target.pk}).status_code == 404
    assert client.post("/switch/branch/", {"business": shop.pk, "id": target.pk}).status_code == 404
    assert client.session["branch"] == a.pk


@pytest.mark.parametrize("revoke", ["membership", "business", "branch"])
def test_existing_session_revoked_immediately(client, setup, revoke):
    shop, other, a, b, foreign, member = setup
    if revoke == "branch":
        BranchAccess.objects.filter(membership=member).delete()
    else:
        obj = member if revoke == "membership" else shop
        obj.active = False
        obj.save()
    assert client.get("/api/v1/warehouses/").status_code == 404
    assert client.get("/manage/warehouse/").status_code == 404
    assert client.get("/app/").status_code == 200
    assert "business" not in client.session


def test_platform_superuser_needs_membership(client, setup):
    admin = User.objects.create_superuser("platform@example.com", "test-secret")
    verified_session(client, admin)
    assert client.get("/api/v1/businesses/").json()["count"] == 0
    assert client.post("/switch/business/", {"id": setup[0].pk}).status_code == 404


def test_foreign_warehouse_edit_is_hidden_even_with_edit_grant(client, setup):
    shop, other, a, b, foreign, member = setup
    member.role.grants = ["warehouse.edit"]
    member.role.save()
    for branch in (b, foreign):
        depot = Warehouse.objects.create(business=branch.business, branch=branch, name=f"Depot {branch.pk}")
        url = f"/manage/warehouse/{depot.pk}/"
        assert client.get(url).status_code == 404
        assert client.post(url, {"business": shop.pk, "branch": a.pk, "name": "Changed"}).status_code == 404
        depot.refresh_from_db()
        assert depot.name != "Changed"


def test_owner_workflow_and_member_validation(client, setup):
    shop, other, a, b, foreign, member = setup
    client.force_login(shop.owner)
    assert client.post("/business/new/", {"name": "New company"}).status_code == 302
    assert client.post("/switch/business/", {"id": shop.pk}).status_code == 302
    fields = {"business": shop.pk, "branch": ""}
    assert client.post("/manage/branch/", {**fields, "name": "Central"}).status_code == 302
    assert client.post("/manage/role/", {**fields, "name": "Clerk", "grants": ["warehouse.view"]}).status_code == 302
    role = Role.objects.get(business=shop, name="Clerk")
    payload = {**fields, "role": role.pk, "email": member.user.email, "branches": [foreign.pk], "active": "on"}
    assert client.post("/manage/member/", payload).status_code == 200
    member.refresh_from_db()
    assert member.role_id != role.pk
    assert client.post("/manage/member/", {**payload, "branches": [b.pk]}).status_code == 302
    member.refresh_from_db()
    assert member.role == role
    assert list(member.branchaccess_set.values_list("branch_id", flat=True)) == [b.pk]
    assert client.post("/manage/member/", {**fields, "role": role.pk, "email": member.user.email}).status_code == 302
    member.refresh_from_db()
    assert not member.active
    assert client.get(f"/manage/branch/{foreign.pk}/").status_code == 404


@pytest.mark.parametrize("relation", ["warehouse", "role", "branch_access", "member_access"])
def test_postgres_scope_foreign_keys(setup, relation):
    if connection.vendor != "postgresql":
        pytest.skip("PostgreSQL composite foreign key")
    shop, other, a, b, foreign, member = setup
    with pytest.raises(IntegrityError), transaction.atomic():
        if relation == "warehouse":
            Warehouse.objects.create(business=shop, branch=foreign, name="wrong")
        elif relation == "role":
            Membership.objects.filter(pk=member.pk).update(role=Role.objects.create(business=other, name="wrong"))
        elif relation == "branch_access":
            BranchAccess.objects.create(business=shop, membership=member, branch=foreign)
        else:
            BranchAccess.objects.create(business=other, membership=member, branch=foreign)


def test_warehouse_editor_language_validation_and_context(client, setup):
    shop, other, branch, *_ = setup
    url = "/manage/warehouse/"
    assert "Add a warehouse" in client.get(url).content.decode()
    client.post("/language/setlang/", {"language": "bn", "next": "/app/"})
    html = client.get(url).content.decode()
    assert 'for="id_name">গুদামের নাম' in html
    assert "গুদাম যোগ করুন" in html and other.name not in html
    assert f'name="business" value="{shop.pk}"' in html
    assert f'name="branch" value="{branch.pk}"' in html
    invalid = client.post(url, {"business": shop.pk, "branch": branch.pk, "name": " "})
    assert 'role="alert">নামটি দেখে আবার চেষ্টা করুন।' in invalid.content.decode()
    assert client.post(url, {"business": other.pk, "branch": branch.pk, "name": "Wrong"}).status_code == 403
    assert not Warehouse.objects.filter(name="Wrong").exists()
