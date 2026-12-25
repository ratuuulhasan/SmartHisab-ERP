import json
from datetime import timedelta
from io import StringIO
from unittest.mock import patch

import pytest
from django.core.management import call_command, CommandError
from django.db import OperationalError
from django.http import HttpResponse
from django.utils import timezone

from apps.authentication.models import User
from apps.integrations.models import Job
from apps.subscriptions import health
from apps.subscriptions.models import HealthSample
from config.operations import boundary
from tests.mfa_fixtures import verified_session
from tests.test_integrations import setup
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


def operator(client):
    admin = User.objects.create_superuser("monitor@example.invalid", "test-only")
    verified_session(client, admin)


def test_operator_guard_and_unknown_checks(client, shop):
    path = "/platform/health/"
    assert client.get(path).status_code == 302
    client.force_login(shop[0])
    assert client.get(path).status_code == 403
    assert path.encode() not in client.get("/app/").content
    staff = User.objects.create_user("staff@example.invalid", is_staff=True)
    verified_session(client, staff)
    assert client.get(path).status_code == 403
    operator(client)
    assert b"System checks need attention" in client.get("/platform/").content
    response = client.get(path)
    assert response.status_code == 200 and "no-store" in response["Cache-Control"]
    assert response.context["database_ok"] and response.content.count(b"No report") == 3
    assert client.post(path).status_code == 405
    client.cookies["django_language"] = "bn"
    assert "সিস্টেমের অবস্থা" in client.get(path).content.decode()
    assert not HealthSample.objects.exists()


def test_queue_diagnostics_redact_and_preserve_cli(client, shop):
    _, channel = setup(shop, "woo")
    secret = "private-value-not-for-monitoring"
    job = Job.objects.create(connection=channel, actor=shop[0], key="blocked-test",
                             operation="customer", payload={"customer": secret},
                             state="blocked", detail=secret)
    out = StringIO()
    with pytest.raises(CommandError):
        call_command("job_health", stdout=out)
    assert json.loads(out.getvalue()) == dict(integrations=1, messages=0, reminders=0, sandbox=0)
    assert not HealthSample.objects.exists()
    for _ in range(2):
        with pytest.raises(CommandError):
            call_command("job_health", "--record", stdout=StringIO())
    assert HealthSample.objects.get(kind="integrations").count == 1
    operator(client)
    response = client.get("/platform/health/")
    assert response.context["pending"] == 1
    assert secret not in response.content.decode() and shop[0].email not in response.content.decode()
    assert secret not in str(list(HealthSample.objects.values()))
    Job.objects.filter(pk=job.pk).update(state="done")
    call_command("job_health", "--record")
    assert health.details()["pending"] == 0
    assert HealthSample.objects.get(kind="monitor").count == 0


def test_recovery_reports_and_staleness(client):
    operator(client)
    call_command("job_health", "--record")
    call_command("record_recovery", "backup", "failure")
    call_command("record_recovery", "restore", "success")
    assert b"Failed" in client.get("/platform/health/").content
    call_command("record_recovery", "backup", "success")
    now = timezone.now()
    assert not health.summary(now)["attention"]
    assert b"System checks need attention" not in client.get("/platform/").content
    def statuses(delta):
        return [r["status"] for r in health.summary(now + delta)["checkpoints"]]
    assert statuses(timedelta(minutes=31)) == ["stale", "reported", "reported"]
    assert statuses(timedelta(hours=27)) == ["stale", "stale", "reported"]
    assert statuses(timedelta(days=91)) == ["stale"] * 3


def test_request_errors_bounded_redacted_and_fail_safe(rf):
    request = rf.post("/private/?token=do-not-store", data={"secret": "do-not-store"})
    respond = boundary(lambda req: HttpResponse("do-not-store", status=503))
    now = timezone.now().replace(minute=15)
    with patch.object(health.timezone, "now", return_value=now):
        for _ in range(2):
            assert respond(request).status_code == 503
    assert health.summary(now)["errors"] == 2
    assert "do-not-store" not in str(list(HealthSample.objects.values()))
    assert health.summary(now + timedelta(hours=24))["errors"] == 0
    with patch.object(health.timezone, "now", return_value=now + timedelta(days=7)):
        respond(request)
    assert HealthSample.objects.get().count == 1
    with patch.object(health, "record_http", side_effect=OperationalError("offline")):
        assert respond(request).status_code == 503
