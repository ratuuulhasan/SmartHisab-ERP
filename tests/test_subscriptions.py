from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from tests.mfa_fixtures import verified_session
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import close_old_connections, connection, connections
from django.utils import timezone

from apps.authentication.models import User
from apps.subscriptions import billing
from apps.subscriptions.models import (Account, Coverage, Coupon, Edition, Event, Feature, Invoice, Payment,
                                      PlatformSettings, Price, SupportGrant)
from apps.subscriptions.policy import meter, policy
from apps.tenants.models import Branch, Membership, Role
from apps.tenants.services import manage, open_business

pytestmark = pytest.mark.django_db


def terms(**changes):
    values = dict(name="Merchants", currency="BDT", features=list(Feature.values),
                  prices={1: Decimal("99.95"), 3: Decimal("250"), 12: Decimal("900")},
                  limits={"users": 2, "branches": 1, "warehouses": 1, "storage_bytes": 10, "usage_units": 2},
                  trial_days=7, grace_days=2, expired_read=True, expired_export=False)
    return {**values, **changes}


def make_shop(**changes):
    admin = User.objects.create_superuser("operator@example.org", "fixture-only")
    user = User.objects.create_user("owner@example.org")
    edition = billing.publish(admin, terms(**changes))
    PlatformSettings.objects.create(pk=1, trial=edition)
    return admin, user, open_business(user, "Merchant"), edition


def select(client, user, shop):
    client.force_login(user)
    assert client.post("/switch/business/", {"id": shop.pk}).status_code == 302


def write(user, shop, action, data, branch=None, target=None):
    return manage(user, {"business": shop.pk, "branch": branch}, action, data, expected_business=shop.pk,
                  expected_branch=branch, target=target)


def set_end(shop, end):
    span = Coverage.objects.get(business=shop)
    span.starts, span.ends = end-timedelta(days=7), end
    span.save()
    Account.objects.filter(business=shop).update(next_check=end)
    return span


def test_pending_access_and_owner_recovery(client):
    user = User.objects.create_user("owner@example.org")
    shop = open_business(user, "Tenant")
    select(client, user, shop)
    assert client.get("/api/v1/subscriptions/current/").json()["state"] == "pending"
    assert client.get("/api/v1/branches/").status_code == 403
    assert client.get(f"/billing/{shop.pk}/").status_code == 200
    assert client.get("/platform/").status_code == 403


@pytest.mark.parametrize("read,exports", [(False, False), (True, False), (False, True), (True, True)])
def test_expiry_without_cron_and_independent_export(client, read, exports):
    admin, user, shop, _ = make_shop(expired_read=read, expired_export=exports)
    branch = Branch.objects.create(business=shop, name="Keep this branch")
    set_end(shop, timezone.now()-timedelta(days=3))
    select(client, user, shop)
    assert Account.objects.get(business=shop).state == "trial"
    assert client.get("/api/v1/branches/").status_code == (200 if read else 403)
    response = client.get(f"/billing/{shop.pk}/export/")
    assert response.status_code == (200 if exports else 403)
    if exports:
        assert response.json()["branches"] == [{"id": branch.pk, "name": branch.name}]
    assert client.post("/manage/branch/", {"name": "Blocked", "business": shop.pk, "branch": ""}).status_code == 403
    assert Branch.objects.filter(business=shop).count() == 1
    call_command("schedule_subscription_expiry")
    call_command("schedule_subscription_expiry")
    assert Account.objects.get(business=shop).state == "expired"
    assert Event.objects.filter(action="subscription.transition", detail="trial -> expired").count() == 1


def test_cutoff_and_grace_job():
    admin, user, shop, _ = make_shop()
    end = timezone.now()-timedelta(seconds=10)
    set_end(shop, end)
    assert policy(shop, end-timedelta(microseconds=1)).state == "trial"
    assert policy(shop, end).state == "grace"
    assert policy(shop, end+timedelta(days=2)).state == "expired"
    call_command("schedule_subscription_expiry")
    assert Account.objects.get(business=shop).next_check == end+timedelta(days=2)
    assert write(user, shop, "branch", {"name": "Grace branch"})


def test_feature_and_quota_services(client):
    admin, user, shop, _ = make_shop(features=["branch", "team"])
    select(client, user, shop)
    a = write(user, shop, "branch", {"name": "First"})
    assert write(user, shop, "branch", {"name": "Renamed"}, target=a.pk)
    with pytest.raises(ValidationError):
        write(user, shop, "branch", {"name": "Second"})
    with pytest.raises(PermissionDenied):
        write(user, shop, "warehouse", {"name": "Depot"}, branch=a.pk)
    assert client.get("/manage/warehouse/").status_code == 403
    assert client.get("/api/v1/warehouses/").status_code == 403
    role = Role.objects.create(business=shop, name="Staff")
    data = {"role": role, "branches": [a], "active": True}
    for email in ["one@example.org", "two@example.org"]:
        User.objects.create_user(email)
    write(user, shop, "member", {**data, "email": "one@example.org"})
    with pytest.raises(ValidationError):
        write(user, shop, "member", {**data, "email": "two@example.org"})
    write(user, shop, "member", {**data, "email": "one@example.org", "active": False})
    write(user, shop, "member", {**data, "email": "two@example.org"})


def test_warehouse_storage_and_usage_limits():
    admin, user, shop, _ = make_shop()
    a = write(user, shop, "branch", {"name": "Branch"})
    write(user, shop, "warehouse", {"name": "One"}, branch=a.pk)
    with pytest.raises(ValidationError):
        write(user, shop, "warehouse", {"name": "Two"}, branch=a.pk)
    key = uuid4()
    assert meter(shop, "storage_bytes", 10, key).pk == meter(shop, "storage_bytes", 10, key).pk
    with pytest.raises(ValidationError):
        meter(shop, "storage_bytes", 9, key)
    with pytest.raises(ValidationError):
        meter(shop, "storage_bytes", 1, uuid4())
    meter(shop, "storage_bytes", -1, uuid4())
    meter(shop, "usage_units", 2, uuid4())
    with pytest.raises(ValidationError):
        meter(shop, "usage_units", 1, uuid4())


def test_invoice_coupon_replay_and_scheduled_change(client):
    admin, user, shop, first = make_shop()
    second = billing.publish(admin, terms(features=["branch"], prices={3: Decimal("90")}))
    assert policy(shop).term.edition_id == first.pk
    price = Price.objects.get(edition=second)
    Coupon.objects.create(code="SAVE", percent=10, ends=timezone.now()+timedelta(days=1))
    key = uuid4()
    select(client, user, shop)
    url = "/api/v1/subscriptions/renew/"
    data = {"key": str(key), "price_id": price.pk, "business_id": shop.pk, "coupon": "save"}
    result = client.post(url, data).json()
    assert result["total"] == "81.00"
    assert client.post(url, data).json() == result
    assert client.post(url, {**data, "coupon": ""}).status_code == 400
    invoice = Invoice.objects.get(pk=result["invoice_id"])
    with pytest.raises(ValidationError):
        billing.submit(user, shop.pk, invoice.pk, "A", Decimal("1"), "BDT")
    receipt = billing.submit(user, shop.pk, invoice.pk, "A", invoice.total, "BDT")
    assert policy(shop).state == "trial"
    with pytest.raises(PermissionDenied):
        billing.review(user, receipt.pk, True, "Matched")
    billing.review(admin, receipt.pk, True, "Matched statement")
    billing.review(admin, receipt.pk, True, "Retry")
    assert billing.submit(user, shop.pk, invoice.pk, "a", invoice.total, "BDT").pk == receipt.pk
    invoice.refresh_from_db()
    assert invoice.status == "paid" and invoice.coverage.starts == Coverage.objects.get(kind="trial").ends
    assert Coverage.objects.filter(business=shop, kind="paid").count() == 1
    assert policy(shop, invoice.coverage.starts).term.edition_id == second.pk
    assert not policy(shop, invoice.coverage.starts).permits("warehouse")
    assert billing.add_months(invoice.coverage.starts, 3) == invoice.coverage.ends


def test_rejected_and_duplicate_proof_do_not_extend():
    admin, user, shop, edition = make_shop()
    price = edition.price_set.get(months=1)
    def payment(ref):
        inv = billing.issue(user, shop.pk, price.pk, uuid4())
        return billing.submit(user, shop.pk, inv.pk, ref, inv.total, inv.currency)
    first = payment("receipt-1")
    billing.review(admin, first.pk, False, "Unmatched")
    invoice = first.invoice
    approved = billing.submit(user, shop.pk, invoice.pk, "receipt-2", invoice.total, invoice.currency)
    billing.review(admin, approved.pk, True, "Statement checked")
    duplicate = payment("RECEIPT-2")
    with pytest.raises(ValidationError):
        billing.review(admin, duplicate.pk, True, "Already used")
    assert Invoice.objects.get(pk=duplicate.invoice_id).status == "open"
    assert Coverage.objects.filter(kind="paid").count() == 1


def test_scheduled_renewal_no_charge_and_recovery():
    admin, user, shop, edition = make_shop()
    billing.recurring(user, shop.pk, edition.price_set.get(months=1), 10)
    call_command("schedule_subscription_renewals")
    call_command("schedule_subscription_renewals")
    assert Invoice.objects.filter(business=shop, status="open").count() == 1
    assert not Payment.objects.exists()
    set_end(shop, timezone.now()-timedelta(days=3))
    inv = Invoice.objects.get()
    proof = billing.submit(user, shop.pk, inv.pk, "renew", inv.total, inv.currency)
    billing.review(admin, proof.pk, True, "Checked")
    assert policy(shop).state == "paid"
    assert Account.objects.get(business=shop).invoice_due > timezone.now()


def test_platform_access_business_status_and_trial(client):
    admin, user, shop, edition = make_shop()
    select(client, user, shop)
    assert client.post(f"/platform/business/{shop.pk}/suspend/").status_code == 403
    verified_session(client, admin)
    assert client.get("/platform/").status_code == 200
    detail = client.get(f"/platform/business/{shop.pk}/")
    assert detail.status_code == 200
    assert b"data-confirm" in detail.content and b"Cancel subscription" in detail.content
    for action, state in [("suspend", "suspended"), ("activate", "trial"), ("cancel", "cancelled")]:
        assert client.post(f"/platform/business/{shop.pk}/{action}/").status_code == 302
        shop.refresh_from_db()
        assert policy(shop).state == state
    assert Coverage.objects.filter(business=shop).exists()
    billing.business_status(admin, shop.pk, "activate")
    with pytest.raises(ValidationError):
        billing.start_trial(admin, shop.pk, edition)


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("race", ["last_branch", "same_payment"])
def test_postgres_concurrent_commands(race):
    if connection.vendor != "postgresql":
        pytest.skip("Requires PostgreSQL row locks")
    admin, user, shop, edition = make_shop()
    invoice = billing.issue(user, shop.pk, edition.price_set.first().pk, uuid4())
    payment = billing.submit(user, shop.pk, invoice.pk, "RACE", invoice.total, invoice.currency)
    gate = Barrier(2)
    def run(i):
        close_old_connections()
        try:
            gate.wait(timeout=10)
            if race == "last_branch":
                write(user, shop, "branch", {"name": f"Branch {i}"})
            else:
                billing.review(admin, payment.pk, True, "Statement matched")
            return True
        except ValidationError:
            return False
        finally:
            connections.close_all()
    with ThreadPoolExecutor(max_workers=2) as executor:
        result = list(executor.map(run, range(2)))
    if race == "last_branch":
        assert sum(result) == 1 and Branch.objects.filter(business=shop).count() == 1
    else:
        assert all(result) and Coverage.objects.filter(kind="paid").count() == 1


def test_operator_directory_and_limits(client):
    from apps.subscriptions.models import Ticket

    admin, user, shop, edition = make_shop()
    select(client, user, shop)
    assert client.get("/platform/?q=Merchant").status_code == 403
    verified_session(client, admin)
    Ticket.objects.bulk_create([Ticket(business=shop, subject=f"Request {n}") for n in range(51)])
    response = client.get("/platform/", {"q": "  merCH  "})
    assert response.status_code == 200
    assert response.context["ticket_count"] == 51 and len(response.context["tickets"]) == 50
    assert response.context["pending_count"] == 0
    assert response.context["businesses"][0].latest_terms[0].edition == edition
    assert user.email.encode() in response.content and b"First 50 open" in response.content
    assert client.get("/platform/?q=unmatched").context["businesses"].paginator.count == 0
    client.cookies["django_language"] = "bn"
    for path, label in [("", "প্ল্যাটফর্ম পরিচালনা"), ("support/", "সহায়তার অনুরোধ"),
                        ("analytics/", "সাবস্ক্রিপশনের হিসাব"), (f"business/{shop.pk}/", "বিলের ইতিহাস")]:
        assert label in client.get("/platform/" + path).content.decode()
