from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connections, transaction, IntegrityError
from django.test import Client
from django.urls import reverse

from apps.authentication.models import User
from apps.catalogue.models import Unit
from apps.industry.models import Settings
from apps.industry.templates import defaults
from apps.onboarding.models import Progress
from apps.onboarding.services import advance
from apps.pos.models import ProductTax, Register
from apps.pos.operations import operate
from apps.pos.services import post
from apps.subscriptions.models import Account, Edition, Feature, Package, PlatformSettings
from apps.tenants.models import Branch, Membership, Warehouse
from apps.tenants.services import open_business
from apps.trading.models import ControlAccount, Document
from tests.test_pos import context, counter, sale
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


def enter(client, user, business):
    client.force_login(user)
    client.post("/switch/business/", {"id": business.pk})
    return reverse("workspace:setup", args=[business.pk])


def submit(client, url, action="save", status=302, **values):
    response = client.get(url)
    assert response.status_code == 200
    record = response.context["progress"]
    result = client.post(url, {"version": record.version, "step": record.step, "action": action,
                               "branch": client.session.get("branch", ""), **values})
    assert result.status_code == status, result.content[:800]
    return result


def reuse(client, shop):
    owner, business, branch, warehouse, *_ = shop
    url = enter(client, owner, business)
    submit(client, url, name=business.name)
    submit(client, url, industry="grocery")
    submit(client, url, location=branch.pk)
    submit(client, url, location=warehouse.pk)
    submit(client, url, currency="BDT", timezone="Asia/Dhaka")
    return url


def test_complete_resume_and_revisit(client, configured_trial):
    owner = User.objects.create_user("start@example.invalid")
    shop = open_business(owner, "First")
    url = enter(client, owner, shop)
    assert url.encode() in client.get("/app/").content
    assert not Progress.objects.exists()
    submit(client, url, name="Updated")
    submit(client, url, industry="clothing")
    submit(client, url, name="Main")
    assert client.session["branch"] == Branch.objects.get().pk
    client.logout()
    enter(client, owner, shop)
    assert client.get(url).context["switch"]
    submit(client, url, name="A", status=403)
    submit(client, url, action="resume")
    submit(client, url, name="Central")
    assert "midnight in Dhaka" in client.get(url).content.decode()
    submit(client, url, currency="USD", timezone="Asia/Dhaka", status=400)
    submit(client, url, currency="BDT", timezone="UTC", status=400)
    assert client.get(url).context["progress"].step == 5
    submit(client, url, currency="BDT", timezone="Asia/Dhaka")
    submit(client, url, name="Front", prefix="TEST")
    invalid = submit(client, url, rate="101", status=400)
    assert invalid.context["form"]["rate"].value() == "101"
    assert invalid.context["form"].errors.get("rate")
    assert Progress.objects.get().step == 7
    submit(client, url, rate="7.5", inclusive="on")
    submit(client, url, confirm="on")
    for _ in range(3):
        submit(client, url, status=400)
        submit(client, url, action="skip")
    submit(client, url)
    progress = Progress.objects.get()
    assert progress.step == 13 and progress.skipped == [9, 10, 11]
    assert progress.inclusive and progress.rate == Decimal("7.500")
    assert Register.objects.get().prefix == "TEST"
    assert set(Unit.objects.values_list("name", flat=True)) == {"Each", "Metre"}
    assert ControlAccount.objects.count() == 2 and not Document.objects.exists()
    submit(client, url, action="revisit", target=9)
    assert Progress.objects.get().step == 9
    home = client.get("/app/")
    assert home.context["setup_reviewed"] == 11 and home.context["setup_skipped"] == 2
    assert b'id="home-progress" max="12" value="11"' in home.content
    step = client.get(url)
    assert b"shirts by piece" in step.content and b"For shoes" not in step.content
    assert not step.context["next_title"]
    submit(client, url, action="skip")
    assert Progress.objects.get().step == 13


def test_existing_records_and_tax_precedence(client, shop, counter):
    shift, first, second = counter
    url = reuse(client, shop)
    register = shift.register
    submit(client, url, register=register.pk, prefix="NEW", status=400)
    submit(client, url, register=register.pk)
    submit(client, url, rate="10")
    submit(client, url, confirm="on")
    submit(client, url)
    submit(client, url)
    assert Progress.objects.get().step == 11
    assert Branch.objects.count() == Warehouse.objects.count() == Register.objects.count() == 1
    assert Unit.objects.filter(name="Each").count() == 1
    assert Settings.objects.get().modules == ["trace_stock"]
    assert post(*context(shop), "sale", sale(shift, first, expected="11", cash="11")).document.total == 11
    operate(*context(shop), "tax", {"product": second.product_id, "rate": "0"})
    assert ProductTax.objects.get().rate == 0
    assert post(*context(shop), "sale", sale(shift, second)).document.total == 10


def test_scope_stale_and_revocation(client, shop):
    user, business, branch, *_ = shop
    foreign = open_business(User.objects.create_user("outside@example.invalid"), "Foreign")
    other = Branch.objects.create(business=foreign, name="Other")
    url = enter(client, user, business)
    assert client.get(reverse("workspace:setup", args=[foreign.pk])).status_code == 404
    assert Client(enforce_csrf_checks=True).post(url, {}).status_code == 403
    submit(client, url, action="skip", status=403)
    submit(client, url, name="First")
    stale = submit(client, url, name="Overwrite", step=1, version=0, status=400)
    assert not stale.context["form"].is_bound and b"Overwrite" not in stale.content
    submit(client, url, industry="mobile")
    submit(client, url, location=other.pk, status=400)
    assert Progress.objects.get().branch_id is None
    progress = Progress.objects.get()
    with pytest.raises(IntegrityError), transaction.atomic():
        progress.branch = other
        progress.save()
    submit(client, url, location=branch.pk)
    alternate = Branch.objects.create(business=business, name="Second")
    warehouse = Warehouse.objects.create(business=business, branch=alternate, name="Elsewhere")
    submit(client, url, location=warehouse.pk, status=400)
    client.post("/switch/branch/", {"id": alternate.pk})
    submit(client, url, action="save", branch=branch.pk, status=400)
    member = User.objects.create_user("employee@example.invalid")
    Membership.objects.create(business=business, user=member)
    enter(client, member, business)
    assert client.get(url).status_code == 403
    enter(client, user, business)
    Account.objects.filter(business=business).update(cancelled=True)
    assert client.get(url).status_code == 403
    assert client.post(url, {}).status_code == 403


def test_restricted_plan_and_limits(client):
    features = ["business", "branch", "warehouse"]
    edition = Edition.objects.create(package=Package.objects.create(name="Basic"), revision=1,
                                     trial_days=2, features=features, limits={"branches": 1, "warehouses": 0})
    PlatformSettings.objects.create(pk=1, trial=edition)
    owner = User.objects.create_user("limited@example.invalid")
    business = open_business(owner, "Basic")
    url = enter(client, owner, business)
    submit(client, url, name="Shop")
    submit(client, url, industry="electronics")
    assert not Unit.objects.exists() and not Settings.objects.get().modules
    submit(client, url, name="Main")
    submit(client, url, name="Store", status=400)
    assert not Warehouse.objects.exists() and Progress.objects.get().step == 4
    assert defaults("electronics", ["service_desk"])["modules"] == []


@pytest.mark.django_db(transaction=True)
def test_concurrent_step(configured_trial):
    owner = User.objects.create_user("race@example.invalid")
    business = open_business(owner, "Concurrent")
    Progress.objects.create(business=business, completed=[1, 2])
    barrier = Barrier(2)

    def write():
        try:
            barrier.wait(timeout=10)
            return advance(owner, {"business": business.pk}, business.pk,
                           {"step": "3", "version": "0", "branch": "", "action": "save", "name": "Main"})
        except ValidationError:
            return None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(lambda _: write(), range(2)))
    assert outcomes.count(None) == 1 and Branch.objects.count() == 1
    assert Progress.objects.get().step == 4


def test_bilingual_setup_previews_and_restricted_tools(client, configured_trial):
    from apps.industry.templates import TYPES
    from apps.onboarding.guidance import GUIDES

    assert set(GUIDES) == set(TYPES)
    edition = Edition.objects.create(package=Package.objects.create(name="Basic shops"), revision=1,
                                     features=["business", "branch", "warehouse"], trial_days=5)
    owner = User.objects.create_user("setup-preview@example.invalid")
    business = open_business(owner, "Basic", trial_edition=edition)
    url = enter(client, owner, business)
    submit(client, url, name="Basic")
    client.post("/language/setlang/", {"language": "bn", "next": url})
    response = client.get(url)
    assert all(not card["tools"] for card in response.context["examples"])
    assert "জুতার দোকান" in response.content.decode()
    assert not Unit.objects.exists() and not Settings.objects.exists()
    submit(client, url, industry="electronics")
    submit(client, url, name="Main")
    submit(client, url, name="Store")
    page = client.get(url).content.decode()
    assert "ঢাকা সময় রাত ১২টা" in page and "বাংলাদেশি টাকা" in page
    submit(client, url, currency="BDT", timezone="Asia/Dhaka")
    for _ in range(6):
        page = client.get(url)
        assert not page.context["allowed"] and b'value="save"' not in page.content
        submit(client, url, action="skip")
    assert b'href="/pos/' not in client.get(url).content
    submit(client, url)
    summary = client.get(url)
    assert b'value="revisit"' not in summary.content and b'href="/pos/' not in summary.content
    assert not Document.objects.exists() and not Unit.objects.exists()


def test_guided_product_opening_and_first_sale(client, configured_trial):
    from uuid import uuid4
    from django.utils import timezone
    from apps.catalogue.models import Variant
    from apps.trading.models import Balance, Movement

    owner = User.objects.create_user("first-owner@example.invalid")
    business = open_business(owner, "First shoes")
    url = enter(client, owner, business)
    submit(client, url, name=business.name)
    submit(client, url, industry="shoe")
    submit(client, url, name="Shop")
    branch = Branch.objects.get(business=business)
    other = Warehouse.objects.create(business=business, branch=branch, name="Other")
    selected = Warehouse.objects.create(business=business, branch=branch, name="Selected")
    submit(client, url, location=selected.pk)
    submit(client, url, currency="BDT", timezone="Asia/Dhaka")
    submit(client, url, name="Till", prefix="SH")
    submit(client, url, rate="0")
    submit(client, url, confirm="on")
    step = client.get(url)
    assert not step.context["ready"]
    marker = "?setup=" + str(step.context["progress"].version)
    create = reverse("catalogue-new", args=[business.pk, "create"])
    assert (create + marker).encode() in step.content
    assert b"setup-return" not in client.get(create).content
    assert b"setup-return" in client.get(reverse("catalogue-import", args=[business.pk])+marker).content
    unit = Unit.objects.filter(business=business).first()
    data = dict(branch_id=branch.pk, kind="simple", name="Blue shoe", unit=unit.pk, retail="1200", sku="SH-42")
    result = client.post(create+marker, data)
    assert result.status_code == 302 and result.url.endswith(marker)
    page = client.get(result.url)
    assert b"Return to setup" in page.content and url.encode() in page.content
    assert not Movement.objects.filter(business=business).exists()
    assert client.get(url).context["ready"] and Progress.objects.get().step == 9
    submit(client, url)
    assert b"setup-return" not in client.get(result.url).content
    step = client.get(url)
    assert not step.context["ready"]
    marker = "?setup=" + str(step.context["progress"].version)
    opening = reverse("trade-post", args=[business.pk, branch.pk, "opening"])
    assert (opening + marker).encode() in step.content
    assert list(client.get(opening+marker).context["warehouses"]) == [selected]
    assert set(client.get(opening).context["warehouses"]) == {other, selected}
    data = dict(key=str(uuid4()), date=timezone.localdate().isoformat(), warehouse=other.pk,
                variant=Variant.objects.get(business=business).pk, qty="3", unit_cost="800")
    assert client.post(opening+marker, data).status_code == 403
    assert not Document.objects.filter(business=business).exists()
    data["warehouse"] = selected.pk
    posted = client.post(opening+marker, data)
    assert posted.status_code == 302 and posted.url.endswith(marker)
    assert client.post(opening+marker, data).url == posted.url
    assert b"Return to setup" in client.get(posted.url).content
    balance = Balance.objects.get(business=business)
    assert balance.warehouse == selected and balance.qty == 3 and balance.value == 2400
    assert Movement.objects.filter(business=business).count() == 1
    assert client.get(url).context["ready"] and Progress.objects.get().step == 10
    submit(client, url)
    assert client.post(opening+marker, {**data, "key": str(uuid4())}).status_code == 403
    assert b"setup-return" not in client.get(posted.url).content
    submit(client, url, action="skip")
    guide = client.get(url)
    assert b"practice sale" in guide.content
    pos = reverse("pos", args=[business.pk, branch.pk]) + "?setup=" + str(guide.context["progress"].version)
    assert pos.encode() in guide.content and b"Return to setup" in client.get(pos).content
    submit(client, url)
    assert not Document.objects.filter(business=business, operation="sale").exists()
    assert Progress.objects.get().step == 13

    # Completing the guide never posts. Follow the real POS path in the test shop only.
    from apps.pos.models import Receipt
    from apps.pos.services import shift_cash
    from apps.trading.models import JournalTransfer
    from tests.test_accounting import reports

    def action(operation, payload):
        route = reverse("pos-command", args=[business.pk, branch.pk, operation])
        return client.post(route, payload, content_type="application/json")

    register = Register.objects.get(warehouse=selected)
    shift = action("open", {"register": register.pk, "opening": "0"}).json()["id"]
    payload = dict(key=str(uuid4()), shift=shift, lines=[{"variant": balance.variant_id, "qty": "1"}],
                   cash="1200", expected="1200")
    assert action("checkout", {**payload, "expected": "999"}).status_code == 400
    balance.refresh_from_db()
    assert balance.qty == 3 and not Receipt.objects.filter(business=business).exists()
    response = action("checkout", payload)
    assert response.status_code == 200
    assert action("checkout", payload).json() == response.json()
    invoice = Receipt.objects.get(business=business)
    assert invoice.document_id == response.json()["id"] and invoice.due == 0
    assert shift_cash(invoice.shift) == 1200
    assert client.get(response.json()["url"]).status_code == 200
    balance.refresh_from_db()
    assert (balance.qty, balance.value) == (2, 1600)
    assert Movement.objects.filter(business=business).count() == 2
    assert JournalTransfer.objects.filter(business=business, document=invoice.document).count() == 3
    assert reports((owner, business, branch), "profit")[0]["rows"][-1][-1] == 400


def test_setup_links_require_active_owner_branch_and_plan(client, shop):
    owner, business, branch, warehouse, *_ = shop
    url = reuse(client, shop)
    for _ in range(3):
        submit(client, url, action="skip")
    progress = Progress.objects.get(business=business)
    path = reverse("catalogue-new", args=[business.pk, "create"])
    marker = "?setup=" + str(progress.version)
    assert b"setup-return" in client.get(path + marker).content
    assert b"setup-return" not in client.get(path + "?setup=https://invalid.example").content
    other = Branch.objects.create(business=business, name="Another")
    client.post("/switch/branch/", {"business": business.pk, "id": other.pk})
    assert client.get(url).context["switch"]
    assert b"setup-return" not in client.get(path + marker).content
    submit(client, url, action="resume")
    Account.objects.filter(business=business).update(cancelled=True)
    assert client.get(path + marker).status_code == 403


def test_guided_empty_stock_and_team_navigation(client, configured_trial):
    owner = User.objects.create_user("solo-shop@example.invalid")
    business = open_business(owner, "Starter")
    url = enter(client, owner, business)
    submit(client, url, name=business.name)
    submit(client, url, industry="clothing")
    submit(client, url, name="Main")
    submit(client, url, name="Floor")
    submit(client, url, currency="BDT", timezone="Asia/Dhaka")
    for _ in range(4):
        submit(client, url, action="skip")
    stock = client.get(url)
    assert stock.context["step"] == 10 and b"Add a stocked product first" in stock.content
    assert b"Open stock entry" not in stock.content
    marker = "?setup=" + str(stock.context["progress"].version)
    assert b"setup-return" in client.get(reverse("catalogue-new", args=[business.pk, "create"])+marker).content
    submit(client, url, action="skip")
    stage = client.get(url)
    marker = "?setup=" + str(stage.context["progress"].version)
    role = reverse("manage", args=["role"]) + marker
    assert role.encode() in stage.content and b"Return to setup" in client.get(role).content
    response = client.post(role, {"business": business.pk, "branch": client.session["branch"],
                                  "name": "Counter", "grants": ["pos.sell"]})
    assert response.status_code == 302 and response.url == url
    assert not client.get(url).context["ready"]
    assert Progress.objects.get(business=business).step == 11
    assert not Document.objects.filter(business=business).exists()
