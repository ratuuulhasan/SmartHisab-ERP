"""Second-factor state is server-side. No session becomes authenticated on password alone when required."""
import base64
import secrets
import time
from uuid import uuid4

import pyotp
from django.conf import settings
from django.contrib.auth import login, logout
from django.contrib.auth.signals import user_logged_in
from django.dispatch import receiver
from django.core.exceptions import ImproperlyConfigured, PermissionDenied
from django.db import transaction
from django.http import JsonResponse
from django.middleware.csrf import rotate_token
from django.shortcuts import redirect
from django.utils import timezone
from django.utils.crypto import constant_time_compare, salted_hmac
from django.views.decorators.debug import sensitive_variables

from .models import Factor, FactorEvent, FactorPolicy, User

PENDING = "factor_challenge"
PROOF = "factor_proof"
TTL = 300


ROLE = "login_privileges"


@receiver(user_logged_in, sender=User)
def remember_privileges(sender, request, user, **kwargs):
    # An existing password session must never inherit new platform privileges.
    request.session[ROLE] = [user.is_staff, user.is_superuser]
    request.session.pop(PENDING, None)


def mandatory(user):
    return FactorPolicy.objects.filter(
        required=True, business__active=True, business__membership__user=user,
        business__membership__active=True).exists()


def mac(domain, value):
    if len(settings.MFA_MASTER_KEY) < 50:
        raise ImproperlyConfigured("Configure MFA_MASTER_KEY before using MFA.")
    return salted_hmac("smarthisab.mfa." + domain, value, secret=settings.MFA_MASTER_KEY, algorithm="sha256")


def authenticator(user, nonce):
    # Random public nonce per enrollment. The root key lives outside the database.
    key = mac("totp", f"{user.pk}:{nonce}").digest()
    return pyotp.TOTP(base64.b32encode(key).decode().rstrip("="))


def binding(user, factor):
    version = str(factor.nonce) + str(factor.reset_until) + factor.reset_digest if factor else "new"
    return mac("session", user.get_session_auth_hash() + version).hexdigest()


def enforce(get_response):
    def middleware(request):
        user = request.user
        if user.is_authenticated:
            if request.session.get(ROLE, [False, False]) != [user.is_staff, user.is_superuser]:
                logout(request)
                if request.path.startswith("/api/"):
                    return JsonResponse({"code": "login_required"}, status=403)
                return redirect("login")
            factor = Factor.objects.filter(user=user).first()
            if factor or mandatory(user):
                proof = request.session.get(PROOF)
                if not factor or not proof or not constant_time_compare(proof, binding(user, factor)):
                    logout(request)
                    if request.path.startswith("/api/"):
                        return JsonResponse({"code": "mfa_required"}, status=403)
                    return redirect("login")
        return get_response(request)
    return middleware


def begin(request, user, destination, *, replace=False):
    factor = Factor.objects.filter(user=user).first()
    if not replace and factor is None and not mandatory(user):
        return False
    # Flush any existing account and rotate both identifiers before issuing a challenge.
    challenge = {"user": user.pk, "binding": binding(user, factor), "until": time.time() + TTL,
                 "destination": destination, "nonce": str(uuid4()) if not factor else "",
                 "replace": replace}
    logout(request)
    rotate_token(request)
    request.session[PENDING] = challenge
    return True


def valid(challenge, user, factor):
    return (user and user.is_active and time.time() < challenge["until"]
            and constant_time_compare(challenge["binding"], binding(user, factor)))


def digest(user, code):
    return mac("recovery", f"{user.pk}:{code}").hexdigest()


@sensitive_variables()
def match_step(user, nonce, code, previous):
    if len(code) == 6 and code.isascii() and code.isdecimal():
        otp = authenticator(user, nonce)
        current = int(time.time()) // otp.interval
        for step in (current, current - 1, current + 1):
            if step > previous and constant_time_compare(otp.at(step * otp.interval), code):
                return step
    return None


@sensitive_variables()
@transaction.atomic
def complete(request, code):
    challenge = request.session[PENDING]
    user = User.objects.select_for_update().filter(pk=challenge["user"]).first()
    factor = Factor.objects.select_for_update().filter(user_id=challenge["user"]).first()
    if not valid(challenge, user, factor):
        raise PermissionDenied
    nonce = challenge["nonce"]
    recovered = False
    codes = []
    if nonce:
        step = match_step(user, nonce, code, -1)
        if step is None:
            return reject(user)
        codes = [secrets.token_hex(16) for _ in range(8)]
        action = "replaced" if factor else "enrolled"
        factor, _ = Factor.objects.update_or_create(user=user, defaults={
            "nonce": nonce, "last_step": step, "recovery": [digest(user, c) for c in codes],
            "reset_digest": "", "reset_until": None})
    else:
        step = match_step(user, factor.nonce, code, factor.last_step)
        candidate = digest(user, code.lower())
        emergency = (factor.reset_until and factor.reset_until > timezone.now()
                     and constant_time_compare(candidate, factor.reset_digest))
        if emergency:
            factor.reset_digest = ""
            action = "reset_redeemed"
        elif step is not None:
            factor.last_step = step
            action = "verified"
        elif candidate in factor.recovery:
            factor.recovery = [v for v in factor.recovery if v != candidate]
            action = "recovered"
            recovered = True
        else:
            return reject(user)
        factor.save()
        if challenge["replace"] or emergency:
            # No authenticated session until the replacement is confirmed.
            request.session.cycle_key()
            request.session[PENDING] = dict(challenge, binding=binding(user, factor),
                                            nonce=str(uuid4()), until=time.time() + TTL)
            FactorEvent.objects.create(user=user, action=action)
            return "enroll", []
    request.session.pop(PENDING, None)
    login(request, user, backend="django.contrib.auth.backends.ModelBackend")
    request.session[PROOF] = binding(user, factor)
    FactorEvent.objects.create(user=user, action=action)
    return ("recovered" if recovered else "ok"), codes


def reject(user):
    FactorEvent.objects.create(user=user, action="rejected")
    return "invalid", []
