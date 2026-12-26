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


def test_provider_status_private_absent_and_simulated(client, shop, settings):
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = ""
    settings.SUBSCRIPTION_SANDBOX_ORIGIN = ""
    settings.SUBSCRIPTION_SANDBOX_SECRETS = {}
    settings.BKASH_SANDBOX_SECRETS = ("",) * 4
    settings.SIGNUP_VERIFY_PHONE = False
    settings.ENGAGEMENT_SMS_ADAPTER = settings.ENGAGEMENT_EMAIL_ADAPTER = "mock"
    settings.EMAIL_BACKEND = "django.core.mail.backends.filebased.EmailBackend"
    settings.ENABLE_PROVIDER_SIMULATIONS = True
    path = "/platform/health/"
    with patch("apps.subscriptions.provider_status.configuration") as read:
        assert client.get(path).status_code == 302
        client.force_login(shop[0])
        assert client.get(path).status_code == 403
        assert b"provider-status" not in client.get("/app/").content
        read.assert_not_called()
    operator(client)
    response = client.get(path)
    assert "no-store" in response["Cache-Control"]
    assert b"Provider settings" in response.content and b"No native adapter" in response.content
    groups = response.context["provider_groups"]
    assert [s for _, _, s in groups[0][2]] == ["absent"] * 6 + ["unsupported"]
    assert [s for _, _, s in groups[1][2]] == ["local", "off", "mock", "mock", "mock"]
    assert not HealthSample.objects.exists()


def test_provider_configuration_redacts_all_values(client, settings):
    operator(client)
    settings.DEBUG = False
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = "987632109874"
    settings.SUBSCRIPTION_SANDBOX_ORIGIN = "https://opaque-test.invalid"
    settings.BKASH_SANDBOX_SECRETS = tuple(f"opaque-bk-{i}" for i in range(4))
    settings.SUBSCRIPTION_SANDBOX_SECRETS = {
        name: ("opaque-shop", "opaque-password", "opaque-relay" * 4)
        for name in ("sslcommerz", "aamarpay")}
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    settings.EMAIL_HOST = "opaque-mail.invalid"
    settings.EMAIL_HOST_USER = "opaque-user"
    settings.EMAIL_HOST_PASSWORD = "opaque-password"
    settings.EMAIL_PORT = 587
    settings.ENGAGEMENT_PUBLIC_ORIGIN = "https://opaque-public.invalid"
    settings.SIGNUP_VERIFY_PHONE = True
    settings.SIGNUP_SMS_ADAPTER = settings.ENGAGEMENT_SMS_ADAPTER = "opaque_adapter.send"
    settings.ENGAGEMENT_EMAIL_ADAPTER = "smtp"
    settings.ENABLE_PROVIDER_SIMULATIONS = False
    with patch("apps.subscriptions.gateways.available") as adapters:
        for language, label in [("en", "Settings present"), ("bn", "সেটিংস আছে")]:
            client.cookies["django_language"] = language
            response = client.get("/platform/health/")
            assert response.status_code == 200 and label in response.content.decode()
            groups = response.context["provider_groups"]
            assert [s for _, _, s in groups[0][2]] == ["present"] * 6 + ["unsupported"]
            assert [s for _, _, s in groups[1][2]] == ["present"] * 4 + ["off"]
            output = response.content.decode() + repr(groups) + str(response.headers)
            assert "opaque" not in output and "987632109874" not in output
        adapters.assert_not_called()
    assert not HealthSample.objects.exists()


def test_incomplete_provider_settings_do_not_claim_readiness(settings, django_assert_num_queries):
    from apps.subscriptions.provider_status import configuration
    settings.DEBUG = True
    settings.SUBSCRIPTION_SANDBOX_BUSINESS = "1"
    settings.SUBSCRIPTION_SANDBOX_ORIGIN = "http://invalid.example"
    settings.SUBSCRIPTION_SANDBOX_SECRETS = {"sslcommerz": ("merchant", " ", "short"),
                                             "aamarpay": ("", "password", "")}
    settings.BKASH_SANDBOX_SECRETS = ("test",) * 4
    settings.SIGNUP_VERIFY_PHONE = True
    settings.SIGNUP_SMS_ADAPTER = "missing_path"
    settings.ENGAGEMENT_SMS_ADAPTER = "provider.send"
    settings.ENGAGEMENT_PUBLIC_ORIGIN = "https://["
    settings.EMAIL_BACKEND = "django.core.mail.backends.smtp.EmailBackend"
    settings.EMAIL_HOST = "smtp.invalid"
    settings.EMAIL_HOST_USER, settings.EMAIL_HOST_PASSWORD = "user", ""
    settings.ENGAGEMENT_EMAIL_ADAPTER = "smtp"
    settings.ENABLE_PROVIDER_SIMULATIONS = False
    with django_assert_num_queries(0):
        sandbox, messaging = configuration()
    assert [s for _, _, s in sandbox[2]] == [
        "partial", "debug", "partial", "partial", "partial", "absent", "unsupported"]
    assert [s for _, _, s in messaging[2]] == ["partial"] * 4 + ["off"]
    settings.BKASH_SANDBOX_SECRETS = ("test", "bad key", "test", "test")
    assert configuration()[0][2][1][2] == "partial"
