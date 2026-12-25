from concurrent.futures import ThreadPoolExecutor
from datetime import date, timedelta
from decimal import Decimal
from threading import Barrier

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.core.management import call_command
from django.db import connections
from django.http import Http404
from django.utils import timezone

from apps.accounting import recurring
from apps.accounting.models import ExpenseSchedule, ExpenseDraft
from apps.subscriptions.models import Coverage
from apps.tenants.models import AccessEvent, Branch
from apps.trading.models import Document
from tests.test_accounting import book, reports
from tests.test_pos import context
from tests.test_reporting import login
from tests.test_trading import shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def make(shop, **overrides):
    detail = book(shop, "account", name="Utilities", code="5470", kind="expense", flow="operating")
    data = dict(label="Electricity", category=detail.account_id, estimate="700.00", first_due=timezone.localdate())
    data.update(overrides)
    return recurring.change(*context(shop), "create", data)


def payment(item):
    return dict(target=item.pk, paid="on", amount="649.25", credit="Bank", date=timezone.localdate())


def test_owner_approval_and_reversal(shop):
    make(shop)
    item = ExpenseDraft.objects.get()
    assert not Document.objects.exists()
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "approve", dict(payment(item), paid=""))
    result = recurring.change(*context(shop), "approve", payment(item))
    assert result.document.total == Decimal("649.25")
    assert reports(shop, "profit")[0]["rows"][-1][-1] == Decimal("-649.25")
    pair = result.document.journal.get()
    assert (pair.debit.name, pair.credit.name) == ("Utilities", "Bank")
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "approve", payment(item))
    assert Document.objects.filter(operation="expense").count() == 1
    assert AccessEvent.objects.filter(action="monthly.approve", actor=shop[0]).count() == 1
    book(shop, "reverse", source=result.document_id)
    assert reports(shop, "profit")[0]["rows"][-1][-1] == 0
    assert not ExpenseDraft.objects.filter(decided_at=None).exists()


def test_calendar_and_stopping(shop):
    feb = recurring.following(date(2024, 1, 31), 31)
    assert feb == date(2024, 2, 29)
    assert recurring.following(feb, 31) == date(2024, 3, 31)
    today = timezone.localdate()
    schedule = make(shop, first_due=today + timedelta(days=1))
    assert not ExpenseDraft.objects.exists()
    previous = today.replace(day=1) - timedelta(days=1)
    ExpenseSchedule.objects.filter(pk=schedule.pk).update(first_due=previous.replace(day=1), next_due=previous.replace(day=1))
    call_command("schedule_expenses")
    call_command("schedule_expenses")
    assert ExpenseDraft.objects.count() == 2
    recurring.change(*context(shop), "stop", dict(target=schedule.pk))
    assert not ExpenseSchedule.objects.get().active
    item = ExpenseDraft.objects.first()
    recurring.change(*context(shop), "reject", dict(target=item.pk))
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "approve", payment(item))
    assert not Document.objects.exists()


def test_approval_denied_and_locked(shop, staff):
    schedule = make(shop)
    item = ExpenseDraft.objects.get()
    worker = staff[-1]
    with pytest.raises(PermissionDenied):
        recurring.change(*context(worker), "approve", payment(item))
    branch = Branch.objects.create(business=shop[1], name="Elsewhere")
    with pytest.raises(Http404):
        recurring.change(*context((shop[0], shop[1], branch)), "approve", payment(item))
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "create", dict(label="ELECTRICITY", category=schedule.category_id,
                         estimate=45, first_due=timezone.localdate()))
    today = timezone.localdate()
    year = book(shop, "year", start=today, end=today)
    book(shop, "lock", target=year.periods.get().pk)
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "approve", payment(item))
    assert ExpenseDraft.objects.get().decided_at is None
    assert not Document.objects.exists()


def test_expired_no_generation_or_approval(shop):
    schedule = make(shop)
    item = ExpenseDraft.objects.get()
    now = timezone.now()
    Coverage.objects.filter(business=shop[1]).update(starts=now-timedelta(days=30), ends=now-timedelta(days=20))
    with pytest.raises(PermissionDenied):
        recurring.generate_due(shop[1].pk, schedule.pk)
    with pytest.raises(PermissionDenied):
        recurring.change(*context(shop), "approve", payment(item))
    assert not Document.objects.exists()


@pytest.mark.django_db(transaction=True)
def test_competing_approvals(shop):
    make(shop)
    item = ExpenseDraft.objects.get()
    gate = Barrier(2)

    def worker():
        try:
            gate.wait(timeout=15)
            recurring.change(*context(shop), "approve", payment(item))
            return "posted"
        except ValidationError:
            return "reviewed"
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(worker) for _ in range(2)]
        assert sorted(task.result(timeout=30) for task in tasks) == ["posted", "reviewed"]
    assert Document.objects.filter(operation="expense").count() == 1


def test_monthly_owner_browser_and_duplicate_post(shop, client):
    login(client, shop)
    url = f"/books/{shop[1].pk}/{shop[2].pk}/monthly-expenses/"
    assert url.encode() in client.get(url.replace("monthly-expenses/", "reports/cash/?money=1")).content
    assert b"Create an expense category" in client.get(url).content
    detail = book(shop, "account", name="Rent", code="5491", kind="expense", flow="operating")
    create = dict(action="create", label="Rent", category=detail.account_id,
                  estimate="100.00", first_due=timezone.localdate().isoformat())
    assert client.post(url, create).status_code == 302
    page = client.get(url)
    assert b"Review bill" in page.content and b"Monthly schedule saved" in page.content
    item = ExpenseDraft.objects.get()
    payload = dict(payment(item), action="approve", credit="Cash", date=timezone.localdate().isoformat())
    assert client.post(url, payload).status_code == 302
    assert b"Expense recorded" in client.get(url).content
    assert b"Already reviewed" in client.post(url, payload).content
    assert Document.objects.get().journal.get().credit.name == "Cash"
    client.cookies["django_language"] = "bn"
    assert "মাসিক বিল" in client.get(url).content.decode()


def test_staff_foreign_tenant_and_archived_category(shop, staff, client):
    from apps.authentication.models import User
    from apps.tenants.services import open_business
    schedule = make(shop)
    item = ExpenseDraft.objects.get()
    login(client, staff[-1])
    url = f"/books/{shop[1].pk}/{shop[2].pk}/monthly-expenses/"
    assert client.get(url).status_code == 403
    other = User.objects.create_user("other-bills@example.invalid")
    tenant = open_business(other, "Second tenant")
    branch = Branch.objects.create(business=tenant, name="Main")
    args = context((other, tenant, branch))
    with pytest.raises(Http404):
        recurring.change(*args, "approve", payment(item))
    with pytest.raises(Http404):
        recurring.change(*args, "stop", {"target": schedule.pk})
    with pytest.raises(ValidationError):
        recurring.change(*args, "create", dict(label="Wrong category", category=schedule.category_id,
                         estimate=40, first_due=timezone.localdate()))
    book(shop, "archive", account=schedule.category.name)
    with pytest.raises(ValidationError):
        recurring.change(*context(shop), "approve", payment(item))
    assert not Document.objects.exists()


def test_rollback_after_journal_error(shop, monkeypatch):
    make(shop)
    item = ExpenseDraft.objects.get()
    def fail(*args, **kwargs):
        raise RuntimeError("Decision write interrupted")
    monkeypatch.setattr(ExpenseDraft, "save", fail)
    with pytest.raises(RuntimeError):
        recurring.change(*context(shop), "approve", payment(item))
    assert not Document.objects.exists()
    assert ExpenseDraft.objects.get().decided_at is None


def test_database_scope_and_final_decision(shop):
    from django.db import IntegrityError, transaction
    from apps.authentication.models import User
    from apps.tenants.services import open_business

    schedule = make(shop)
    item = ExpenseDraft.objects.get()
    other = open_business(User.objects.create_user("scope-bill@example.invalid"), "Other")
    with pytest.raises(IntegrityError), transaction.atomic():
        ExpenseDraft.objects.create(business=other, schedule=schedule, due=item.due + timedelta(days=45))
    with pytest.raises(IntegrityError), transaction.atomic():
        ExpenseDraft.objects.create(business=shop[1], schedule=schedule, due=item.due)
    recurring.change(*context(shop), "reject", dict(target=item.pk))
    with pytest.raises(IntegrityError), transaction.atomic():
        ExpenseDraft.objects.filter(pk=item.pk).update(rejected=False, decided_at=None)
    assert ExpenseDraft.objects.get().rejected


@pytest.mark.django_db(transaction=True)
def test_overlapping_cron_generates_once(shop):
    today = timezone.localdate()
    schedule = make(shop, first_due=today + timedelta(days=1))
    ExpenseSchedule.objects.filter(pk=schedule.pk).update(first_due=today, next_due=today)
    gate = Barrier(2)

    def run():
        try:
            gate.wait(timeout=15)
            return recurring.generate_due(shop[1].pk, schedule.pk)
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        tasks = [pool.submit(run) for _ in range(2)]
        assert sorted(task.result(timeout=30) for task in tasks) == [0, 1]
    assert ExpenseDraft.objects.count() == 1
    assert not Document.objects.exists()
