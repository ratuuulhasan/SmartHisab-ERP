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
    submit(client, url, currency="USD", timezone="Asia/Dhaka", status=400)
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
