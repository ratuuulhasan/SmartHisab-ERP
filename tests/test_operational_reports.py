from datetime import timedelta
from io import StringIO
import json
import logging
from time import perf_counter

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import reverse
from django.utils import timezone

from apps.authentication.models import User
from apps.integrations import services
from apps.integrations.models import Job
from apps.pos.services import post
from apps.subscriptions.analytics import report
from apps.tenants.models import Business, Membership
from config.safe_logging import EventFormatter
from tests.test_accounting import book, reports
from tests.test_corrections import approved, manager, step
from tests.test_engagement import execute
from tests.test_integrations import setup
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def test_reporting_cutoffs_and_supplier_group(client, shop, counter, manager):
    shift, a, b = counter
    actor, business, branch, _, party, _ = shop
    base = login(client, shop)
    edit = reverse("trade-contact-edit", args=[business.pk, branch.pk, party.pk])
    data = dict(name=party.name, customer="on", credit_limit=100, supplier_group="Factory")
    assert client.post(edit, data).status_code == 200
    assert client.post(edit, dict(data, supplier="on")).status_code == 302
    party.refresh_from_db()
    assert party.supplier_group == "Factory"
    today = timezone.localdate()
    yesterday = today-timedelta(days=1)
    payable = command(shop, "opening_ap", contact=party.pk, amount=15, date=yesterday)
    book(shop, "book_pay", debit="Payables", credit="Bank", source=payable.pk, amount=6)
    book(shop, "account", name="Rent", code="5440", kind="expense", flow="operating")
    book(shop, "expense", debit="Rent", credit="Cash", amount=2)
    command(shop, "opening_ar", contact=party.pk, amount=8)
    assert reports(shop, "suppliers")[0]["rows"] == [("Factory",15,0,6,9)]
    member = Membership.objects.get(business=business, user=actor)
    execute(shop, "commission", member=member.pk, percent=10)
    receipt = post(*context(shop), "sale", sale(shift, a, lines=[line(a,2)], cash=20, expected=20))
    step(shop,"post",approved(shop,manager,"sale_return",[line(a,1)],source=receipt.document_id,payout="bank"))
    summary = dict(reports(shop,"dashboard")[0]["rows"])
    assert (summary["Gross margin"],summary["Expenses excluding cost of goods"],summary["Net profit"]) == (6,3,3)
    assert (summary["Customer due"],summary["Supplier due"]) == (8,9)
    sales, commissions = reports(shop,"employees")
    assert sales["rows"] == [(actor.pk,10)] and commissions["rows"] == [(member.pk,10,1)]
    assert not reports(shop,"employees",start=yesterday,end=yesterday)[0]["rows"]
    assert not reports(shop,"inactive")[0]["rows"]
    tomorrow = today+timedelta(days=1)
    assert len(reports(shop,"inactive",start=tomorrow,end=tomorrow)[0]["rows"]) == 2
    assert reports(shop,"aging")[0]["rows"][0][2:6] == (2,8,today,0)
    req = approved(shop,manager,"adjust",[line(b,-1)])
    step(shop,"post",req)
    assert reports(shop,"losses")[0]["rows"][0][-3:] == (-1,-5,req.reason)
    assert not reports(shop,"losses",start=yesterday,end=yesterday)[0]["rows"]
    for kind in ("suppliers","employees","aging","inactive","losses"):
        assert client.get(base+kind+"/").status_code == 200
        assert client.get("/api/v1"+base+kind+"/").status_code == 200
        assert client.get(base+kind+"/export/csv/").status_code == 200


def test_audit_records_safe_scope_and_correlation(client, shop, caplog):
    login(client, shop)
    url = reverse("trade-contact-edit", args=[shop[1].pk, shop[2].pk, shop[4].pk])
    with caplog.at_level(logging.INFO, logger="smarthisab.operations"):
        ok = client.post(url, dict(name="Hidden Name", supplier="on", customer="on", credit_limit=100))
        denied = client.get("/billing/999999/export/?private=secret")
    records = [json.loads(EventFormatter().format(r)) for r in caplog.records if r.name=="smarthisab.operations"]
    assert [r["status"] for r in records] == [302,403]
    assert [r["request_id"] for r in records] == [ok["X-Request-ID"],denied["X-Request-ID"]]
    assert records[0]["actor_id"] == shop[0].pk and records[0]["branch"] == shop[2].pk
    assert records[0]["pk"] == shop[4].pk and records[0]["business"] == shop[1].pk
    assert "Hidden Name" not in str(records) and "secret" not in str(records)


def test_proxy_source_gate(settings, client):
    settings.SECURE_PROXY_SSL_HEADER = ("HTTP_X_FORWARDED_PROTO","https")
    settings.SECURE_SSL_REDIRECT = True
    settings.TRUSTED_PROXY_IPS = {"127.0.0.2"}
    assert client.get("/robots.txt", HTTP_X_FORWARDED_PROTO="https").status_code == 301
    assert client.get("/robots.txt", HTTP_X_FORWARDED_PROTO="https", REMOTE_ADDR="127.0.0.2").status_code == 200


def test_job_health_and_recovered_backlog(shop):
    _, c = setup(shop, "woo")
    now = timezone.now()
    jobs = [Job.objects.create(connection=c, actor=shop[0], key=str(i), operation="customer",
            payload={"id":shop[4].pk,"remote":"known-customer"}, ready=now-timedelta(hours=1)) for i in range(3)]
    out = StringIO()
    with pytest.raises(CommandError):
        call_command("job_health", stdout=out)
    assert json.loads(out.getvalue())["integrations"] == 3
    for job in jobs:
        assert services.run_one()
        job.refresh_from_db()
        assert job.state == "done"
    call_command("job_health", stdout=StringIO())


def test_analytics_query_budget(shop):
    actor = User.objects.create_superuser("operations@example.invalid", "temporary-secret")
    with CaptureQueriesContext(connection) as small:
        report(actor)
    Business.objects.bulk_create([Business(name=f"Team {i}", owner=actor) for i in range(500)])
    start = perf_counter()
    with CaptureQueriesContext(connection) as large:
        result = report(actor)
    elapsed = (perf_counter()-start)*1000
    print(f"SUMMARY 501 businesses, {len(large)} queries, {elapsed:.1f} ms")
    assert result["registered"] == 501 and len(large) == len(small)
