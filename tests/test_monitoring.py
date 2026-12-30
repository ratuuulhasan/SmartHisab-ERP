from datetime import timedelta
from io import StringIO
import json
import logging
from unittest.mock import patch

import pytest
from django.core.management import call_command
from django.core.management.base import CommandError
from django.db import transaction
from django.http import HttpResponse
from django.utils import timezone

from apps.engagement import notifications
from apps.integrations import services
from apps.integrations.models import Job
from apps.subscriptions import health
from apps.subscriptions.models import HealthSample
from apps.subscriptions.policy import audit
from config.api_errors import error_response
from config.operations import boundary
from config.safe_logging import EventFormatter
from config.trace import logger, record, request_id
from tests.test_engagement import enroll, execute
from tests.test_integrations import setup, webhook, work
from tests.test_trading import shop

database = pytest.mark.django_db(transaction=True)


def traces(caplog, stream):
    rows = [json.loads(EventFormatter().format(r)) for r in caplog.records if r.name == logger.name]
    assert "do-not-log" not in str(rows) and "example.invalid" not in str(rows)
    return [row for row in rows if row.get("stream") == stream]


@database
def test_request_job_review_alert_and_clear(shop, client, monkeypatch, caplog):
    _, conn = setup(shop, "woo")
    caplog.set_level(logging.INFO, logger="smarthisab.operations")
    # Unmapped product requires review. The hook never needs to identify a customer in logs.
    data = {"id": 12, "customer_id": 34, "date_modified_gmt": "2026-01-01T00:00:00", "currency": "BDT",
            "status": "processing", "total": "10.00", "billing": {"email": "do-not-log@example.invalid"},
            "line_items": [{"product_id": 400, "quantity": 1}]}
    response = webhook(client, monkeypatch, conn, data)
    assert response.status_code == 202
    job = Job.objects.get(pk=response.json()["job"])
    work(job, "review")
    rows = traces(caplog, "integrations")
    assert [r["outcome"] for r in rows] == ["pending", "running", "review"]
    assert all(r["row_id"] == job.pk and r["actor_id"] == shop[0].pk for r in rows)
    assert rows[0]["request_id"] == response["X-Request-ID"]
    assert "request_id" not in rows[-1] and rows[-1]["level"] == "WARNING"
    with pytest.raises(CommandError):
        call_command("job_health", "--record", stdout=StringIO())
    alert = traces(caplog, "integrations")[-1]
    assert (alert["outcome"], alert["count"], alert["level"]) == ("attention", 1, "WARNING")
    assert health.details()["pending"] == 1
    Job.objects.filter(pk=job.pk).update(state="done")
    call_command("job_health", "--record", stdout=StringIO())
    assert traces(caplog, "integrations")[-1]["outcome"] == "clear"
    assert health.details()["pending"] == 0


@database
def test_committed_rows_only_and_context_cleanup(shop, rf, caplog):
    caplog.set_level(logging.INFO, logger="smarthisab.operations")

    def write(request):
        with transaction.atomic():
            audit(shop[0], shop[1], "fixture", "do-not-log")
            assert not traces(caplog, "platform")
        return HttpResponse()

    request = rf.post("/do-not-log", HTTP_X_REQUEST_ID="a" * 32)
    response = boundary(write)(request)
    row, = traces(caplog, "platform")
    assert row["request_id"] == response["X-Request-ID"] != "a" * 32
    assert row["actor_id"] == shop[0].pk and row["business"] == shop[1].pk

    def rollback(request):
        with transaction.atomic():
            audit(shop[0], shop[1], "fixture", "do-not-log")
            raise ValueError("do-not-log")

    with pytest.raises(ValueError):
        boundary(rollback)(request)
    assert request_id.get() is None and len(traces(caplog, "platform")) == 1
    failed = boundary(lambda req: error_response("invalid", "do-not-log", 400))(rf.post("/"))
    assert failed.data["request_id"] == failed["X-Request-ID"] != response["X-Request-ID"]
    assert request_id.get() is None
    with patch.object(logger, "log", side_effect=OSError("offline")):
        with transaction.atomic():
            audit(shop[0], shop[1], "fixture", "do-not-log")


@database
def test_message_success_and_ambiguous_delivery(shop, caplog, monkeypatch):
    from uuid import uuid4

    profile = enroll(shop, email="private@example.invalid", email_consent=True)
    template, _ = execute(shop, "template", name="Fixture", channel="email", body="do-not-log")
    caplog.set_level(logging.INFO, logger=logger.name)
    for outcome in ("simulated", "uncertain"):
        job, _ = execute(shop, "schedule", profile=profile.pk, template=template.pk,
                         due=timezone.now() - timedelta(minutes=1), key=uuid4())
        if outcome == "uncertain":
            def fail(job):
                raise RuntimeError("do-not-log")
            monkeypatch.setattr(notifications, "dispatch", fail)
        assert notifications.run_one() == outcome
        rows = [r for r in traces(caplog, "messages") if r["row_id"] == job.pk]
        assert [r["outcome"] for r in rows] == ["pending", "sending", outcome]
        assert rows[-1]["business"] == shop[1].pk


@database
def test_health_slot_rollover_and_formatter_limits(caplog):
    now = timezone.now().replace(minute=0, second=0, microsecond=0)
    for hours in (0, 1, 168):
        health.record_monitor(dict.fromkeys(health.QUEUES, 1), now + timedelta(hours=hours))
    assert HealthSample.objects.filter(kind="messages").count() == 2
    assert not HealthSample.objects.filter(started=now).exists()
    caplog.set_level(logging.INFO, logger=logger.name)
    record("messages", "done", "do-not-log", actor="do-not-log", business=-1)
    row, = traces(caplog, "messages")
    assert not {"actor_id", "business", "row_id"} & row.keys()


def test_production_stderr_route_and_redaction(tmp_path):
    import os
    import secrets
    import subprocess
    import sys

    # Configure the real production handler in a child without changing pytest's root logger.
    env = dict(os.environ, DJANGO_SECRET_KEY=secrets.token_urlsafe(64), MFA_MASTER_KEY=secrets.token_urlsafe(64),
               DJANGO_ALLOWED_HOSTS="monitor.invalid", DJANGO_TRUST_PROXY_HTTPS="0",
               DJANGO_STATIC_ROOT=str(tmp_path / "static"), DJANGO_PRIVATE_MEDIA_ROOT=str(tmp_path / "media"),
               PGHOST="127.0.0.1", PGUSER="monitor", PGDATABASE="monitor", PGPASSWORD=secrets.token_hex(20),
               EMAIL_HOST="smtp.invalid", DEFAULT_FROM_EMAIL="monitor@example.invalid")
    script = """
import logging.config
from config.settings.production import LOGGING
from config.trace import logger
logging.config.dictConfig(LOGGING)
logger.warning("do-not-log", extra=dict(stream="messages", outcome="attention", count=3,
                                       payload="do-not-log", trace_id="do-not-log"))
logger.info("do-not-log", extra=dict(stream="messages", outcome="clear", count=0))
"""
    result = subprocess.run([sys.executable, "-c", script], env=env, text=True, capture_output=True, check=True)
    assert not result.stdout and "do-not-log" not in result.stderr
    lines = [json.loads(line) for line in result.stderr.splitlines()]
    assert [(r["level"], r["outcome"], r["count"]) for r in lines] == [
        ("WARNING", "attention", 3), ("INFO", "clear", 0)]


@database
def test_recovery_watchdog_is_read_only_and_reports_recovery():
    def poll(failing=True):
        output = StringIO()
        if failing:
            with pytest.raises(CommandError, match="Operations attention"):
                call_command("recovery_status", stdout=output)
        else:
            call_command("recovery_status", stdout=output)
        return json.loads(output.getvalue())

    assert poll()["backup"] == "unknown"
    assert not HealthSample.objects.exists()
    call_command("job_health", "--record")
    call_command("record_recovery", "restore", "success")
    call_command("record_recovery", "backup", "failure")
    assert poll()["backup"] == "failed"
    call_command("record_recovery", "backup", "success")
    assert poll(False)["backup"] == "reported"
    before = list(HealthSample.objects.order_by("pk").values())
    now = timezone.now()
    with patch("django.utils.timezone.now", return_value=now + timedelta(hours=27)):
        late = poll()
        assert late["backup"] == late["monitor"] == "stale"
        assert late["restore"] == "reported"
    assert list(HealthSample.objects.order_by("pk").values()) == before
    health.record_http(500)
    assert poll()["http_errors"] == 1


def test_recovery_watchdog_redacts_database_failure():
    from django.db import OperationalError

    with patch("apps.subscriptions.management.commands.recovery_status.summary",
               side_effect=OperationalError("private-connection-marker")):
        with pytest.raises(CommandError, match="Health data unavailable") as error:
            call_command("recovery_status")
    assert "private-connection-marker" not in str(error.value)
