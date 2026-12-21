"""Phase 22.7 cross-workflow PostgreSQL regression checks."""
from concurrent.futures import ThreadPoolExecutor
from decimal import Decimal
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import ValidationError
from django.db import connections
from django.urls import reverse
from django.utils import timezone

from apps.industry.models import Payroll, ProductionRun
from apps.pos.services import post
from apps.trading.models import Balance, Document
from tests.test_accounting import reports
from tests.test_corrections import reconcile
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_staff_production import perform, staff
from tests.test_trading import line, shop


@pytest.mark.django_db
def test_target_month_end_boundary(client, shop):
    login(client, shop)
    url = reverse("operations", args=[shop[1].pk, shop[2].pk, "target"])
    assert client.get(url, {"month": "9999-12"}).status_code == 200
    assert client.get(url, {"month": "2026-13"}).status_code == 400


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("competitor", ["sale", "duplicate", "second_batch"])
def test_last_material_race(shop, counter, competitor):
    shift, raw, finished = counter
    recipe = perform(shop, "recipe", name="Assembly", output=finished.pk,
                     materials=f"{raw.sku} 1.5").target
    run = dict(recipe=recipe, units=2, warehouse=shop[3].pk, confirm=True, key=uuid4())
    order = sale(shift, raw, lines=[line(raw, 3)], cash=30, expected=30)
    start = Barrier(2, timeout=20)

    def attempt(index):
        try:
            with connections["default"].cursor() as cursor:
                cursor.execute("SELECT pg_backend_pid()")
                pid, = cursor.fetchone()
            start.wait()
            if index and competitor == "sale":
                post(*context(shop), "sale", order)
                return pid, "sale"
            args = dict(run, key=uuid4()) if index and competitor == "second_batch" else run
            return pid, perform(shop, "produce", **args).target
        except ValidationError:
            return pid, None
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        results = list(pool.map(attempt, range(2)))
    assert len({pid for pid, _ in results}) == 2
    outcomes = [result for _, result in results]
    if competitor == "duplicate":
        assert outcomes[0] == outcomes[1] and outcomes[0] is not None
    else:
        assert outcomes.count(None) == 1
    assert Balance.objects.get(variant=raw).qty == 0
    assert Balance.objects.get(variant=raw).value == 0
    produced = "sale" not in outcomes
    assert ProductionRun.objects.count() == int(produced)
    doc = Document.objects.exclude(operation="opening").get()
    assert doc.operation == ("manufacture" if produced else "sale")
    result = Balance.objects.get(variant=finished)
    assert (result.qty, result.value) == ((4, 22) if produced else (2, 10))
    if produced:
        assert set(doc.journal.values_list("debit__name", "credit__name", "amount")) == {
            ("Stock", "Production clearing", 12), ("Production clearing", "Stock", 12)}
    assert reports(shop, "profit")[0]["rows"][-1][-1] == (0 if produced else 18)
    reconcile(shop)


@pytest.mark.django_db
def test_payroll_second_leg_failure_is_atomic(shop, monkeypatch):
    from apps.industry import operations

    payee = staff(shop, "worker", [])
    first, second = [staff(shop, name, ["payroll.approve"]).user for name in ("one", "two")]
    employee = perform(shop, "staff", member=payee.pk, title="Assistant").target
    pay = perform(shop, "prepare", employee=employee, month=timezone.localdate().strftime("%Y-%m"),
                  salary="100.50", allowance="10.25", withheld="5.25", tender="Bank").target
    vote = dict(payroll=pay, decision="approve", confirm=True)
    perform(shop, "review", first, **vote)
    key = uuid4()
    original = operations.entry

    def interrupt(doc, debit, credit, value):
        if credit == "Payroll deductions payable":
            assert doc.journal.get().amount == Decimal("105.50")
            raise RuntimeError("Simulated interrupted posting")
        original(doc, debit, credit, value)

    with monkeypatch.context() as patch:
        patch.setattr(operations, "entry", interrupt)
        with pytest.raises(RuntimeError, match="Simulated interrupted posting"):
            perform(shop, "review", second, key=key, **vote)
    pending = Payroll.objects.get()
    assert pending.first_id == first.pk and pending.second_id is None and pending.payment_id is None
    assert not Document.objects.exists()
    perform(shop, "review", second, key=key, **vote)
    perform(shop, "review", second, key=key, **vote)
    doc = Document.objects.get()
    assert doc.total == Decimal("110.75")
    assert dict(doc.journal.values_list("credit__name", "amount")) == {
        "Bank": Decimal("105.50"), "Payroll deductions payable": Decimal("5.25")}
    assert reports(shop, "profit")[0]["rows"][-1][-1] == -Decimal("110.75")
    reconcile(shop)
