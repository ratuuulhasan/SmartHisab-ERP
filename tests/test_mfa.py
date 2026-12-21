from datetime import timedelta
from io import StringIO
from unittest.mock import patch

import pyotp
import pytest
from django.core.management import call_command
from django.test import Client
from django.utils import timezone

from apps.authentication import mfa
from apps.authentication.models import Factor, FactorEvent, FactorPolicy, User
from apps.tenants.models import AccessEvent, Membership
from apps.tenants.services import open_business

pytestmark = pytest.mark.django_db
LOGIN = "/accounts/login/"
SECURITY = "/accounts/mfa/"
VERIFY = SECURITY + "verify/"
API = "/api/v1/auth/"
PASSWORD = "Synthetic-test-only-MFA-822!"


@pytest.fixture
def admin(configured_trial):
    # Exercise mandatory enrollment through a real tenant policy.
    user = User.objects.create_superuser("root@example.invalid", PASSWORD)
    FactorPolicy.objects.create(business=open_business(user, "Protected"), required=True)
    return user


def start(client, user):
    return client.post(LOGIN, {"username": user.email, "password": PASSWORD})


def enroll(client, user):
    assert start(client, user).url == VERIFY
    assert "_auth_user_id" not in client.session
    page = client.get(VERIFY)
    assert page["Referrer-Policy"] == "same-origin"
    assert b"data:image/png;base64," in page.content
    assert "no-store" in page["Cache-Control"]
    secret = page.context["secret"]
    otp = pyotp.TOTP(secret)
    code = otp.now()
    result = client.post(VERIFY, {"code": code})
    codes = result.context["codes"]
    assert len(set(codes)) == 8
    factor = Factor.objects.get(user=user)
    assert not any(v in str(vars(factor)) for v in [secret, *codes])
    assert "no-store" in result["Cache-Control"]
    assert client.get(VERIFY).status_code == 302
    return otp, code, codes


def test_privileged_session_enrollment_and_totp_replay(client, admin):
    client.force_login(admin)
    assert client.get("/platform/").url == LOGIN
    assert client.get(API+"me/").status_code == 403
    otp, code, codes = enroll(client, admin)
    assert client.get("/platform/").status_code == 200
    client.logout()
    start(client, admin)
    assert client.post(VERIFY, {"code": code}).context["invalid"]
    assert client.get(API+"me/").status_code == 403
    step = Factor.objects.get(user=admin).last_step + 1
    with patch("apps.authentication.mfa.time.time", return_value=step * 30 + 1):
        assert client.post(VERIFY, {"code": otp.at(step * 30)}).status_code == 302
    assert client.get(API+"me/").json()["id"] == admin.pk


def test_api_password_alone_and_recovery_replay(client, admin):
    payload = {"email": admin.email, "password": PASSWORD}
    assert client.post(API+"login/", payload, content_type="application/json").status_code == 202
    assert client.get(API+"me/").status_code == 403
    assert client.post(API+"mfa/", {"code": "123456"}).status_code == 409
    _, _, codes = enroll(client, admin)
    client.logout()
    sessions = [Client(), Client()]
    for session in sessions:
        assert session.post(API+"login/", payload, content_type="application/json").status_code == 202
        assert session.get(API+"me/").status_code == 403
    def redeem(c):
        return c.post(API+"mfa/", {"code": codes[0]}, content_type="application/json")
    assert redeem(sessions[0]).json() == {"id": admin.pk, "recovered": True}
    assert redeem(sessions[1]).status_code == 403
    assert sessions[1].get(API+"me/").status_code == 403
    assert len(Factor.objects.get(user=admin).recovery) == 7
    assert FactorEvent.objects.filter(action="recovered").count() == 1


def test_expiration_reset_and_rate_limits(client, admin):
    start(client, admin)
    session = client.session
    session[mfa.PENDING]["until"] = 0
    session.save()
    assert client.get(VERIFY).url == LOGIN
    start(client, admin)
    admin.set_password("Replacement-passphrase-123")
    admin.save()
    assert client.get(VERIFY).url == LOGIN
    client.post(LOGIN, dict(username=admin.email, password="Replacement-passphrase-123"))
    for _ in range(6):
        assert client.post(VERIFY, {"code": "wrong"}).context["invalid"]
    assert client.post(VERIFY, {"code": "wrong"}).status_code == 429
    assert not Factor.objects.exists()


def test_optional_setup_policy_scope_and_unrelated_staff(client, configured_trial):
    owner = User.objects.create_user("owner@example.invalid", PASSWORD)
    member = User.objects.create_user("member@example.invalid", PASSWORD)
    business = open_business(owner, "One")
    Membership.objects.create(user=member, business=business)
    active = Client()
    assert start(active, member).url == "/app/"
    assert start(client, owner).url == "/app/"
    assert client.post(SECURITY, {"password": "wrong"}).context["invalid"]
    assert client.post(SECURITY, {"password": PASSWORD}).url == VERIFY
    key = client.get(VERIFY).context["secret"]
    client.post(VERIFY, {"code": pyotp.TOTP(key).now()})
    client.post("/switch/business/", {"id": business.pk})
    data = dict(password=PASSWORD, action="policy", required="yes", business=business.pk)
    assert client.post(SECURITY, dict(data, business=business.pk+1)).status_code == 403
    assert client.post(SECURITY, data).status_code == 302
    assert FactorPolicy.objects.get(business=business).required
    assert AccessEvent.objects.filter(action="mfa.require", actor=owner).exists()
    assert active.get(API+"me/").status_code == 403
    enroll(active, member)
    active.post("/switch/business/", {"id": business.pk})
    assert active.post(SECURITY, data).status_code == 403
    staff = User.objects.create_user("operator@example.invalid", PASSWORD, is_staff=True)
    assert start(Client(), staff).url == "/app/"


def test_replace_factor_invalidates_other_sessions_and_codes(client, admin):
    _, _, codes = enroll(client, admin)
    second = Client()
    start(second, admin)
    assert second.post(VERIFY, dict(code=codes[0], replace="yes")).url == VERIFY
    assert second.get(API+"me/").status_code == 403
    new = second.get(VERIFY).context["secret"]
    assert second.post(VERIFY, dict(code=pyotp.TOTP(new).now())).context["codes"]
    assert client.get(API+"me/").status_code == 403
    start(client, admin)
    assert client.post(VERIFY, dict(code=codes[1])).context["invalid"]
    assert FactorEvent.objects.filter(action="replaced").exists()


def test_emergency_reset_audit_and_reenrollment(client, admin):
    enroll(client, admin)
    with patch("django.core.management.base.OutputWrapper.isatty", return_value=True):
        output = StringIO()
        call_command("reset_mfa", admin.pk, ticket="CASE-509", stdout=output)
    token = output.getvalue().strip()
    assert FactorEvent.objects.get(action="reset_issued").ticket == "CASE-509"
    assert client.get(API+"me/").status_code == 403
    start(client, admin)
    assert client.post(VERIFY, dict(code=token)).url == VERIFY
    assert not Factor.objects.get(user=admin).reset_digest
    assert client.get(API+"me/").status_code == 403
    assert client.get(VERIFY).context["setup"]
    assert FactorEvent.objects.filter(action="reset_redeemed").exists()


def test_expired_reset_csrf_and_password_change(client, admin):
    _, _, codes = enroll(client, admin)
    factor = Factor.objects.get(user=admin)
    factor.reset_digest = mfa.digest(admin, "expired")
    factor.reset_until = timezone.now() - timedelta(seconds=1)
    factor.save()
    strict = Client(enforce_csrf_checks=True)
    strict.get(LOGIN)
    strict.post(LOGIN, dict(username=admin.email, password=PASSWORD),
                HTTP_X_CSRFTOKEN=strict.cookies["csrftoken"].value)
    assert strict.post(VERIFY, dict(code=codes[0])).status_code == 403
    assert strict.post(API+"mfa/", dict(code=codes[0])).status_code == 403
    assert strict.post(API+"mfa/", dict(code="expired"),
                       HTTP_X_CSRFTOKEN=strict.cookies["csrftoken"].value).status_code == 403
    admin.set_password("Fresh-password-42!")
    admin.save()
    assert strict.get(VERIFY).url == LOGIN
    assert Factor.objects.get(user=admin).nonce == factor.nonce


@pytest.mark.django_db(transaction=True)
def test_racing_recovery_code_has_only_one_winner(client, admin):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Barrier
    from django.db import connections

    _, _, codes = enroll(client, admin)
    sessions = [Client(enforce_csrf_checks=True), Client(enforce_csrf_checks=True)]
    for session in sessions:
        session.get(LOGIN)
        result = session.post(API+"login/", dict(email=admin.email, password=PASSWORD),
                              content_type="application/json", HTTP_X_CSRFTOKEN=session.cookies["csrftoken"].value)
        assert result.status_code == 202
    barrier = Barrier(2)

    def redeem(session):
        try:
            barrier.wait(timeout=10)
            return session.post(API+"mfa/", {"code": codes[2]}, content_type="application/json",
                                HTTP_X_CSRFTOKEN=session.cookies["csrftoken"].value).status_code
        finally:
            connections.close_all()

    with ThreadPoolExecutor(2) as workers:
        assert sorted(workers.map(redeem, sessions)) == [200, 403]
    assert FactorEvent.objects.filter(action="recovered").count() == 1


def test_new_privilege_invalidates_password_only_session(client):
    user = User.objects.create_user("promoted@example.invalid", PASSWORD)
    assert start(client, user).url == "/app/"
    User.objects.filter(pk=user.pk).update(is_staff=True, is_superuser=True)
    assert client.get("/platform/").url == LOGIN
    assert client.get(API+"me/").status_code == 403
    assert start(client, user).url == "/app/"
    assert client.get("/platform/").status_code == 200


@pytest.mark.parametrize("superuser", [True, False])
def test_privileged_password_login_and_voluntary_enrollment(client, superuser):
    user = User.objects.create_user("operator@example.invalid", PASSWORD, is_staff=True, is_superuser=superuser)
    assert start(client, user).url == "/app/"
    assert client.get("/platform/").status_code == (200 if superuser else 403)
    api = Client()
    payload = {"email": user.email, "password": PASSWORD}
    assert api.post(API+"login/", payload, content_type="application/json").status_code == 200
    assert api.get(API+"me/").json()["id"] == user.pk
    assert client.post(SECURITY, {"password": PASSWORD}).url == VERIFY
    secret = client.get(VERIFY).context["secret"]
    assert client.post(VERIFY, {"code": pyotp.TOTP(secret).now()}).context["codes"]
    assert api.get(API+"me/").status_code == 403
    assert start(Client(), user).url == VERIFY
    assert api.post(API+"login/", payload, content_type="application/json").status_code == 202
