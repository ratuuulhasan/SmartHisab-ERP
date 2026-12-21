from decimal import Decimal
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.http import Http404

from apps.authentication.models import User
from apps.corrections.services import command as correct
from apps.integrations import services as sync
from apps.integrations.models import Mapping
from apps.pos.operations import operate
from apps.pos.services import post
from apps.tenants.models import Branch, BranchAccess, Grant, Membership, Role, Warehouse, WarehouseAccess
from apps.tenants.services import manage, open_business
from apps.trading.models import Balance, Document, JournalTransfer, Movement
from tests.test_integrations import setup, work
from tests.test_pos import context, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def save(shop, employee, role, warehouses):
    owner, session, business, branch = context(shop)
    return manage(owner, session, "member",
                  dict(email=employee.email, role=role, active=True, branches=[shop[2]], warehouses=warehouses),
                  expected_business=business, expected_branch=branch)


@pytest.fixture
def staff(shop):
    _, business, branch, warehouse, *_ = shop
    user = User.objects.create_user("staff@example.invalid")
    role = Role.objects.create(business=business, name="Operator", grants=list(Grant.values))
    member = save(shop, user, role, [warehouse])
    second = Warehouse.objects.create(business=business, branch=branch, name="Restricted")
    return member, second, (user, *shop[1:])


def test_member_form_and_session_revocation(client, shop, staff):
    member, second, worker = staff
    _, business, branch, first, *_ = shop
    url = f"/manage/member/{member.pk}/"
    login(client, shop)
    fields = dict(business=business.pk, branch=branch.pk, role=member.role_id, active="on", branches=[branch.pk])
    assert client.get(url).status_code == 200
    assert client.post(url, fields).status_code == 302
    login(client, worker)
    def ids():
        return [r["id"] for r in client.get("/api/v1/warehouses/").json()["results"]]
    assert ids() == []
    assert client.get(url).status_code == 403
    save(shop, member.user, member.role, [first])
    assert ids() == [first.pk]
    assert client.post(f"/manage/warehouse/{second.pk}/", dict(fields, name="Leak")).status_code == 404
    save(shop, member.user, member.role, [second])
    assert ids() == [second.pk]
    login(client, shop)
    assert set(ids()) == {first.pk, second.pk}
    exported = client.get(f"/billing/{business.pk}/export/").json()
    assert exported["warehouse_access"] == [dict(assignment__membership_id=member.pk,
                                                 branch_id=branch.pk, warehouse_id=second.pk)]
    assert client.post(url, dict(fields, warehouses=[first.pk])).status_code == 302
    login(client, worker)
    assert ids() == [first.pk]


def test_cross_tenant_branch_and_database_constraints(shop, staff):
    member, _, worker = staff
    other = open_business(User.objects.create_user("foreign@example.invalid"), "Foreign")
    grant = WarehouseAccess.objects.get(assignment__membership=member)
    for business in (other, shop[1]):
        branch = Branch.objects.create(business=business, name="Outside")
        depot = Warehouse.objects.create(business=business, branch=branch, name="Outside")
        with pytest.raises(ValidationError):
            save(shop, member.user, member.role, [depot])
        with pytest.raises(IntegrityError), transaction.atomic():
            WarehouseAccess.objects.create(business=shop[1], branch=shop[2],
                                           assignment=grant.assignment, warehouse=depot)
        with pytest.raises(Http404):
            command(worker, "opening", warehouse=depot.pk, lines=[line(shop[-1][0], 1, 1)])
    assert WarehouseAccess.objects.filter(pk=grant.pk).exists()
    assert not Movement.objects.exists()
    BranchAccess.objects.filter(membership=member).delete()
    assert not WarehouseAccess.objects.filter(pk=grant.pk).exists()


def test_reports_purchasing_counts_and_replay(client, shop, staff):
    member, second, worker = staff
    _, b, br, first, customer, (v, _) = shop
    key = str(uuid4())
    data = dict(warehouse=first.pk, lines=[line(v, 2, 5)], key=key)
    command(worker, "opening", **data)
    hidden = command(shop, "opening", warehouse=second.pk, lines=[line(v, 7, 9)])
    order = command(shop, "order", warehouse=second.pk, contact=customer.pk, lines=[line(v, 1, 4)])
    receipt = command(shop, "receive", source=order.pk, lines=[line(v, 1)])
    base = login(client, worker)
    trade = f"/trade/{b.pk}/{br.pk}/"
    assert client.get(trade + f"documents/{hidden.pk}/").status_code == 404
    for url in (trade, base+"inventory/", base+"inventory/export/csv/", "/api/v1"+base+"inventory/?page=1"):
        response = client.get(url)
        assert response.status_code == 200
        assert b"Store" in response.content and b"Restricted" not in response.content
    assert client.get(base+"ledger/export/csv/").status_code == 403
    screen = client.get(base + "dashboard/").content
    assert b"Assigned warehouses only" in screen and b"Restricted" not in screen
    assert b'id="advanced"' not in screen and b'/reports/profit/' not in screen
    dashboard = client.get("/api/v1"+base+"dashboard/").json()
    assert Decimal(dashboard["tables"][0]["rows"][-1][-1]) == 10
    api = f"/api/v1/corrections/{b.pk}/{br.pk}/"
    assert client.get(api+f"eligible/{receipt.pk}/").status_code == 404
    assert client.get(api+f"count-sheet/{first.pk}/").status_code == 200
    assert client.get(api+f"count-sheet/{second.pk}/").status_code == 404
    before = [m.objects.count() for m in (Document, Movement, JournalTransfer)]
    with pytest.raises(Http404):
        command(worker, "payment", source=receipt.pk, amount=1, account="Cash")
    with pytest.raises(Http404):
        command(worker, "opening", warehouse=second.pk, lines=[line(v, 2, 2)])
    save(shop, member.user, member.role, [])
    with pytest.raises(Http404):
        command(worker, "opening", **data)
    assert before == [m.objects.count() for m in (Document, Movement, JournalTransfer)]


def test_register_sale_print_and_replay_after_revocation(client, shop, staff):
    member, second, worker = staff
    _, b, br, first, _, (v, _) = shop
    command(shop, "opening", warehouse=first.pk, lines=[line(v, 3, 1)])
    def register(w):
        return operate(*context(shop), "register", dict(warehouse=w.pk, name=w.name, prefix="TILL"))
    hidden = register(second)
    with pytest.raises(Http404):
        operate(*context(worker), "open", dict(register=hidden.pk, opening="0"))
    shift = operate(*context(worker), "open", dict(register=register(first).pk, opening="0"))
    draft = operate(*context(worker), "save", {"kind": "order", "label": "PrivateOrder",
                    "cart": {"lines": [{"variant": v.pk, "qty": "1"}]}})
    payload = sale(shift, v, expected="1", cash="1", draft=draft.pk, revision=draft.revision)
    receipt = post(*context(worker), "sale", payload)
    login(client, worker)
    url = f"/pos/{b.pk}/{br.pk}/invoice/{receipt.document_id}/80mm/"
    assert client.get(url).status_code == 200
    save(shop, member.user, member.role, [second])
    assert client.get(url).status_code == 404
    station = client.get(f"/pos/{b.pk}/{br.pk}/")
    assert station.status_code == 200 and b"PrivateOrder" not in station.content
    for key in (payload["key"], str(uuid4())):
        with pytest.raises(Http404):
            post(*context(worker), "sale", dict(payload, key=key))
    assert Balance.objects.get(warehouse=first).qty == 2


def test_transfer_requires_both_ends_even_on_retry(shop, staff):
    member, second, worker = staff
    first = shop[3]
    raw = dict(key=str(uuid4()), kind="transfer", warehouse=first.pk, destination=second.pk,
               reason="Stock transfer", lines=[line(shop[-1][0], 1)])
    def create():
        return correct(*context(worker), "create", raw)
    with pytest.raises(Http404):
        create()
    save(shop, member.user, member.role, [first, second])
    action = create()
    correct(*context(shop), "approve", {"key": str(uuid4())}, action.request_id)
    for allowed in ([first], [second]):
        save(shop, member.user, member.role, allowed)
        with pytest.raises(Http404):
            create()
        with pytest.raises(Http404):
            correct(*context(worker), "dispatch", {"key": str(uuid4())}, action.request_id)
    assert not Movement.objects.exists()


def test_queued_branch_publish_rechecks_warehouse_access(shop, staff):
    member, second, worker = staff
    setup(shop, "woo")
    save(shop, member.user, member.role, [shop[3], second])
    job = sync.submit(sync.scope(*context(worker)), "publish", shop[-1][0].product_id, uuid4())
    save(shop, member.user, member.role, [shop[3]])
    work(job, "blocked")
    assert not Mapping.objects.exists()


def test_warranty_trace_and_replay_lose_access_together(client, shop, staff):
    from django.urls import reverse
    from tests.test_industry import act, config, rule, sell, till

    member, second, worker = staff
    variant = shop[5][0]
    config(shop, "mobile", ["trace_stock", "service_desk"])
    rule(shop, variant, "imei", 365)
    code = "490154203237518"
    tracking = f"A|{code}|1"
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(variant, 1, 2)], tracking=tracking)
    sale_doc = sell(shop, till(shop), variant, tracking=tracking).document_id
    case = dict(key=uuid4(), identifier=code, sale=sale_doc, kind="warranty", note="Screen")
    saved = act(worker, "case", **case)
    login(client, worker)
    path = reverse("industry", args=[shop[1].pk, shop[2].pk])
    assert code.encode() in client.get(path).content
    save(shop, member.user, member.role, [second])
    page = client.get(path)
    assert page.status_code == 200 and code.encode() not in page.content
    with pytest.raises(Http404):
        act(worker, "case", **case)
    with pytest.raises(Http404):
        act(worker, "progress", case=saved.target, state="assessed", note="Review")


def test_adjust_and_count_authority_after_grant_removal(client, shop, staff):
    member, second, worker = staff
    first = shop[3]
    for kind in ("adjust", "count"):
        raw = dict(key=str(uuid4()), warehouse=second.pk, kind=kind, reason="Count correction",
                   lines=[line(shop[5][0], 1)])
        if kind == "count":
            from apps.corrections.services import count_sheet, scope
            raw["cutoff_token"] = count_sheet(scope(*context(shop)), shop[0], second.pk)
        with pytest.raises(Http404):
            correct(*context(worker), "create", raw)
    member.role.grants = ["warehouse.view"]
    member.role.save()
    login(client, worker)
    assert client.get(f"/trade/{shop[1].pk}/{shop[2].pk}/").status_code == 403
    assert client.get("/api/v1/warehouses/").json()["results"][0]["id"] == first.pk
    assert not Document.objects.exists()
