import base64
from io import BytesIO

import qrcode
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db import transaction
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.urls import reverse
from django.utils.translation import get_language
from django.views.decorators.csrf import csrf_protect
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import AllowAny
from django.views.decorators.debug import sensitive_post_parameters, sensitive_variables
from django.views.decorators.http import require_http_methods

from apps.subscriptions.policy import require_access
from apps.tenants.context import resolve
from apps.tenants.models import AccessEvent
from . import mfa
from .models import Factor, FactorPolicy, User
from .views import limited


def response(request, **data):
    result = render(request, "registration/mfa.html", {"bn": get_language() == "bn", **data})
    result["Referrer-Policy"] = "same-origin"
    return result


@sensitive_variables()
def setup_page(request, user, challenge, invalid=False):
    otp = mfa.authenticator(user, challenge["nonce"])
    buffer = BytesIO()
    qrcode.make(otp.provisioning_uri(user.email, issuer_name="SmartHisab ERP")).save(buffer, format="PNG")
    return response(request, setup=True, invalid=invalid, secret=otp.secret,
                    qr=base64.b64encode(buffer.getvalue()).decode("ascii"))


@sensitive_post_parameters()
@sensitive_variables()
@require_http_methods(["GET", "POST"])
def verify(request, api=False, payload=None):
    challenge = request.session.get(mfa.PENDING)
    user = User.objects.filter(pk=challenge["user"]).first() if challenge else None
    device = Factor.objects.filter(user=user).first() if user else None
    if request.user.is_authenticated or not challenge or not mfa.valid(challenge, user, device):
        request.session.pop(mfa.PENDING, None)
        return JsonResponse({"code": "login_required"}, status=403) if api else redirect("login")
    if api and (request.method != "POST" or challenge["nonce"]):
        return JsonResponse({"code": "browser_required", "url": reverse("mfa-verify")}, status=409)
    invalid = False
    if request.method == "POST":
        if limited(request, f"factor:{user.pk}", maximum=6):
            return JsonResponse({"code": "rate_limited"}, status=429) if api else HttpResponse(
                "Too many attempts. Try again later.", status=429)
        fields = payload if api else request.POST
        code = fields.get("code") if isinstance(fields, dict) else None
        if not isinstance(code, str) or len(code) > 64:
            code = ""
        if not api and fields.get("replace") and not challenge["nonce"]:
            challenge["replace"] = True
        state, codes = mfa.complete(request, code.strip())
        if state == "enroll":
            return (JsonResponse({"code": "browser_required", "url": reverse("mfa-verify")}, status=409)
                    if api else redirect("mfa-verify"))
        if state != "invalid":
            if api:
                return JsonResponse({"id": user.pk, "recovered": state == "recovered"})
            if codes:
                return response(request, codes=codes, destination=challenge["destination"])
            return redirect(challenge["destination"])
        if api:
            return JsonResponse({"code": "invalid_factor"}, status=403)
        invalid = True
    if challenge["nonce"]:
        return setup_page(request, user, challenge, invalid)
    return response(request, verify=True, invalid=invalid)


@api_view(["POST"])
@permission_classes([AllowAny])
@csrf_protect
def verify_api(request):
    return verify(request._request, api=True, payload=request.data)


@login_required
@sensitive_post_parameters()
@require_http_methods(["GET", "POST"])
def security(request):
    device = Factor.objects.filter(user=request.user).first()
    ctx = None
    if request.session.get("business"):
        try:
            ctx = resolve(request.user, request.session)
        except Http404:
            pass
    invalid = False
    if request.method == "POST":
        if limited(request, f"reauth:{request.user.pk}", maximum=6):
            return HttpResponse("Too many attempts. Try again later.", status=429)
        if not request.user.check_password(request.POST.get("password", "")):
            invalid = True
        elif request.POST.get("action") == "policy":
            with transaction.atomic():
                ctx = resolve(request.user, request.session, lock=True)
                if not ctx.owner or not device or str(ctx.business.pk) != request.POST.get("business"):
                    raise PermissionDenied
                require_access(ctx.business, "team", "write")
                required = request.POST.get("required") == "yes"
                FactorPolicy.objects.update_or_create(business=ctx.business, defaults={"required": required})
                AccessEvent.objects.create(actor=request.user, business=ctx.business,
                                           action="mfa.require" if required else "mfa.optional", target_id=ctx.business.pk)
            return redirect("security")
        else:
            mfa.begin(request, request.user, reverse("security"), replace=True)
            return redirect("mfa-verify")
    owner = ctx and ctx.owner and device
    return response(request, manage=True, enabled=bool(device), count=len(device.recovery) if device else 0,
                    invalid=invalid, business=ctx.business if owner else None,
                    required=owner and FactorPolicy.objects.filter(business=ctx.business, required=True).exists())
