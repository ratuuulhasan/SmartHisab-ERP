from decimal import Decimal
from uuid import uuid4
import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import IntegrityError, transaction
from django.urls import reverse
from django.utils import timezone
from apps.authentication.models import User
from apps.industry.models import Payroll, Workday, ProductionRun
from apps.industry.operations import command
from apps.pos.services import post
from apps.tenants.models import BranchAccess, Membership, Role, WarehouseAccess
from apps.trading.models import Balance, Document
from tests.test_accounting import reports, book
from tests.test_engagement import enroll
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import shop, line
from tests.warehouse_fixtures import assign_existing

pytestmark = pytest.mark.django_db


def staff(shop, name, grants):
    person = User.objects.create_user(name+"@example.invalid")
    role = Role.objects.create(business=shop[1], name=name, grants=grants)
    member = Membership.objects.create(user=person, business=shop[1], role=role)
    assign_existing(BranchAccess.objects.create(membership=member, branch=shop[2], business=shop[1]))
    return member


def perform(shop, op, actor=None, **data):
    data.setdefault("key", uuid4())
    return command(actor or shop[0], *context(shop)[1:], op, data)


@pytest.mark.parametrize("tender", ["Cash","Bank"])
def test_dual_payroll_and_scope(client, shop, tender):
    today = timezone.localdate()
    employee = staff(shop, "worker", ["payroll.approve"])
    r1 = staff(shop, "first", ["payroll.approve"])
    r2 = staff(shop, "second", ["payroll.approve"])
    profile = perform(shop, "staff", member=employee.pk, title="Sales").target
    perform(shop, "attendance", employee=profile, day=today, status="present")
    assert Workday.objects.get().employee_id == profile
    month = today.strftime("%Y-%m")
    perform(shop, "target", employee=profile, month=month, target=123)
    data = dict(employee=profile, month=month, salary=100, allowance=15, withheld=7, tender=tender)
    pay = perform(shop, "prepare", **data).target
    with pytest.raises(ValidationError):
        perform(shop, "prepare", **data)
    vote = dict(payroll=pay, decision="approve", confirm=True)
    for user in (shop[0], employee.user):
        with pytest.raises(PermissionDenied):
            perform(shop, "review", user, **vote)
    perform(shop, "review", r1.user, **vote)
    with pytest.raises(PermissionDenied):
        perform(shop, "review", r1.user, **vote)
    assert not Document.objects.exists()
    key = uuid4()
    perform(shop, "review", r2.user, key=key, **vote)
    perform(shop, "review", r2.user, key=key, **vote)
    doc = Payroll.objects.get().payment
    with pytest.raises(IntegrityError), transaction.atomic():
        Payroll.objects.filter(pk=pay).update(salary=999)
    assert doc.total == 115 and Document.objects.count() == 1
    assert doc.journal.get(credit__name=tender).amount == 108
    assert doc.journal.get(credit__name="Payroll deductions payable").amount == 7
    assert reports(shop,"profit")[0]["rows"][-1][-1] == -115
    login(client, shop)
    for op in ("staff","attendance","target","prepare","review"):
        assert client.get(reverse("operations", args=[shop[1].pk,shop[2].pk,op])).status_code == 200


def test_material_cost_and_rollback(shop, client, counter):
    _, a, b = counter
    maker = staff(shop, "factory", ["manufacturing.post"])
    bill = perform(shop, "recipe", name="First", output=b.pk, materials=f"{a.sku} 1.25").target
    data = dict(recipe=bill, units=2, warehouse=shop[3].pk, confirm=True, key=uuid4())
    run = perform(shop, "produce", maker.user, **data)
    assert perform(shop, "produce", maker.user, **data) == run
    with pytest.raises(IntegrityError), transaction.atomic():
        ProductionRun.objects.all().update(units=99)
    assert ProductionRun.objects.get().document.total == 10
    assert Balance.objects.get(variant=a).qty == Decimal(".5")
    assert Balance.objects.get(variant=b).value == 20
    assert Balance.objects.get(variant=b).qty == 4
    assert reports(shop,"stock")[1]["rows"] == [(22,22,0)]
    with pytest.raises(ValidationError):
        perform(shop, "produce", maker.user, **dict(data,key=uuid4()))
    assert ProductionRun.objects.count() == 1
    login(client, shop, maker.user)
    url = reverse("operations", args=[shop[1].pk,shop[2].pk,"produce"])
    assert client.get(url).status_code == 200
    WarehouseAccess.objects.filter(assignment__membership=maker).delete()
    with pytest.raises(ValidationError):
        perform(shop,"produce",maker.user,**data)
    assert b"First" not in client.get(url).content.split(b"<tbody>")[-1]


@pytest.mark.django_db(transaction=True)
def test_simultaneous_final_reviews_post_only_once(shop):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections

    worker = staff(shop, "payee", [])
    reviewers = [staff(shop, f"approver{i}", ["payroll.approve"]).user for i in range(3)]
    employee = perform(shop, "staff", member=worker.pk, title="Assistant").target
    pay = perform(shop, "prepare", employee=employee, month=timezone.localdate().strftime("%Y-%m"),
                  salary=50, allowance=0, withheld=0, tender="Bank").target
    data = dict(payroll=pay, decision="approve", confirm=True)
    perform(shop, "review", reviewers[0], **data)
    start = Barrier(2, timeout=15)

    def approve(user):
        try:
            start.wait()
            perform(shop, "review", user, **data)
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(approve, reviewers[1:])) == [False, True]
    assert Document.objects.get().total == 50
    assert Payroll.objects.get().payment_id is not None


def test_payroll_rejection_and_period_lock(shop):
    worker = staff(shop, "payee", [])
    reviewers = [staff(shop, f"approver{i}", ["payroll.approve"]).user for i in range(2)]
    employee = perform(shop, "staff", member=worker.pk, title="Worker").target
    today = timezone.localdate()
    data = dict(employee=employee, month=today.strftime("%Y-%m"), salary=25,
                allowance=0, withheld=0, tender="Cash")
    initial = perform(shop, "prepare", **data).target
    perform(shop, "review", reviewers[0], payroll=initial, decision="reject", confirm=True)
    pay = perform(shop, "prepare", **data).target
    vote = dict(payroll=pay, decision="approve", confirm=True)
    perform(shop, "review", reviewers[0], **vote)
    year = book(shop, "year", start=today, end=today)
    book(shop, "lock", target=year.periods.get().pk)
    with pytest.raises(ValidationError):
        perform(shop, "review", reviewers[1], **vote)
    assert not Document.objects.exists()
    assert Payroll.objects.get(pk=pay).second_id is None


def test_segment_and_monthly_progress(client, shop, counter):
    shift,a,_ = counter
    login(client, shop)
    today = timezone.localdate()
    employee = perform(shop,"staff", member=Membership.objects.get(user=shop[0]).pk,title="Sales").target
    perform(shop,"target",employee=employee,month=today.strftime("%Y-%m"),target="42")
    enroll(shop)
    receipt = post(*context(shop),"sale",sale(shift,a,customer=shop[4].pk))
    def page(op, **filters):
        return client.get(reverse("operations",args=[shop[1].pk,shop[2].pk,op]), filters)
    assert page("target").context["page"][0][-2:] == (10,32)
    assert page("segments",minimum=10).context["page"][0][-1] == 10
    assert not page("segments",minimum=11).context["page"]
    assert not page("segments",consent="sms").context["page"]
    reader = staff(shop, "crm", ["crm.manage"])
    login(client, shop, reader.user)
    assert page("segments").status_code == 403
    login(client, shop)
    client.post("/language/setlang/", {"language":"bn","next":"/app/"})
    assert "বিক্রয় কেন্দ্র" in client.get(reverse("pos",args=[shop[1].pk,shop[2].pk])).content.decode()
    for size in ("58mm","80mm","a4"):
        result = client.get(reverse("pos-receipt",args=[shop[1].pk,shop[2].pk,receipt.document_id,size]))
        assert "বিক্রয় চালান" in result.content.decode()


def test_commission_held_separately_from_approved_payroll(shop, counter):
    from apps.pos.operations import operate
    from tests.test_engagement import execute
    from tests.test_finance_review import ledger

    worker = staff(shop, "seller", ["pos.sell"])
    first, second = [staff(shop, name, ["payroll.approve"]) for name in ("one", "two")]
    employee = perform(shop, "staff", member=worker.pk, title="Sales").target
    execute(shop, "commission", member=worker.pk, percent=10)
    register = operate(*context(shop), "register", {"name": "Sales", "warehouse": shop[3].pk, "prefix": "SELL"})
    seller = (worker.user, *context(shop)[1:])
    shift = operate(*seller, "open", {"register": register.pk, "opening": "0"})
    receipt = post(*seller, "sale", sale(shift, counter[1]))
    assert receipt.document.benefits.get(member=worker, kind="commission").value == 1
    book(shop, "journal", debit="Bank", credit="Opening equity", amount=200)
    before = ledger(shop)
    assert before["Commission payable"] == -1
    pay = perform(shop, "prepare", employee=employee, month=timezone.localdate().strftime("%Y-%m"),
                  salary=100, allowance=15, withheld=7, tender="Bank").target
    vote = dict(payroll=pay, decision="approve", confirm=True)
    perform(shop, "review", first.user, **vote)
    assert ledger(shop) == before
    perform(shop, "review", second.user, **vote)
    assert ledger(shop) == {**before, "Bank": 92, "Payroll expense": 115, "Payroll deductions payable": -7}
    assert reports(shop, "profit")[0]["rows"][-1][-1] == -110


def test_first_approval_permission_lost_before_final_payment(shop):
    worker = staff(shop, "worker", [])
    first, second = [staff(shop, name, ["payroll.approve"]) for name in ("first", "second")]
    employee = perform(shop, "staff", member=worker.pk, title="Worker").target
    pay = perform(shop, "prepare", employee=employee, month=timezone.localdate().strftime("%Y-%m"),
                  salary=50, allowance=0, withheld=0, tender="Cash").target
    vote = dict(payroll=pay, decision="approve", confirm=True)
    perform(shop, "review", first.user, **vote)
    Role.objects.filter(pk=first.role_id).update(grants=[])
    with pytest.raises(PermissionDenied):
        perform(shop, "review", second.user, **vote)
    row = Payroll.objects.get(pk=pay)
    assert row.first_id == first.user_id and row.second_id is None and row.payment_id is None
    assert not Document.objects.exists()


def test_weighted_materials_to_finished_sale(shop, counter):
    from apps.catalogue.models import Product, Variant
    from tests.test_finance_review import ledger
    from tests.test_trading import command as trade

    shift, a, b = counter
    business, warehouse = shop[1], shop[3]
    product = Product.objects.create(business=business, unit=a.product.unit, name="Kit", kind="simple")
    kit = Variant.objects.create(business=business, product=product, sku="KIT", barcode="KIT", retail=20)
    order = trade(shop, "order", warehouse=warehouse.pk, contact=shop[4].pk, lines=[line(a, 2, 9)])
    trade(shop, "receive", source=order.pk, lines=[line(a, 2)])
    # A average = (3 x 4 + 2 x 9) / 5 = 6. B average = 5.
    recipe = perform(shop, "recipe", output=kit.pk, name="Pair", materials="A 1.25\nB 0.5").target
    request = dict(recipe=recipe, warehouse=warehouse.pk, units=2, confirm=True, key=uuid4())
    before = ledger(shop)
    run = perform(shop, "produce", **request)
    assert perform(shop, "produce", **request) == run
    doc = ProductionRun.objects.get().document
    assert doc.total == 20 and ledger(shop) == before
    assert set(doc.movements.values_list("variant_id", "qty", "value")) == {
        (a.pk, Decimal("-2.5"), -15), (b.pk, -1, -5), (kit.pk, 2, 20)
    }
    assert reports(shop, "stock")[1]["rows"] == [(40, 40, 0)]
    post(*context(shop), "sale", sale(shift, kit, cash=20, expected=20))
    assert set(Balance.objects.filter(warehouse=warehouse).values_list("variant_id", "qty", "value")) == {
        (a.pk, Decimal("2.5"), 15), (b.pk, 1, 5), (kit.pk, 1, 10)
    }
    assert reports(shop, "stock")[1]["rows"] == [(30, 30, 0)]
    assert reports(shop, "profit")[0]["rows"][-1][-1] == 10
