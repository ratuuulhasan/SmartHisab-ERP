import hmac
import json
import re
import time

from django.conf import settings
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied, RequestDataTooBig, ValidationError
from django.core.paginator import Paginator
from django.http import Http404, HttpResponse, JsonResponse
from django.shortcuts import redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from . import billing, reconciliation
from .gateways import SSLCommerz, available, digest
from .models import SandboxAttempt


@login_required
@never_cache
@require_POST
def checkout(request, pk, target, provider):
    url = reconciliation.start(request.user, request.session, pk, target, provider)
    return redirect(url) if url else redirect("billing", pk=pk)


@login_required
@never_cache
def queue(request):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    billing.operator(request.user)
    rows = SandboxAttempt.objects.select_related("invoice__business").order_by("-updated")
    return render(request, "subscriptions/sandbox.html", {"page": Paginator(rows, 40).get_page(request.GET.get("page"))})


@login_required
@require_POST
def retry(request, target):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    reconciliation.requeue(request.user, target)
    return redirect("platform:sandbox")


@csrf_exempt
@never_cache
def returned(request):
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        raise Http404
    return HttpResponse("Sandbox only. Return to your subscription page for reconciliation status.",
                        content_type="text/plain")


@never_cache
@require_GET
def bkash_return(request):
    from .bkash import receive
    try:
        receive(request.GET)
    except PermissionDenied:
        response = HttpResponse(status=403)
    else:
        response = redirect(returned)
    response["Referrer-Policy"] = "no-referrer"
    return response


def relay(request, adapter, body):
    stamp = request.headers.get("X-SmartHisab-Time", "")
    signature = request.headers.get("X-SmartHisab-Signature", "")
    if (len(adapter.relay) < 32 or not re.fullmatch(r"\d{10}", stamp, re.ASCII)
            or abs(time.time() - int(stamp)) > 300):
        raise PermissionDenied
    expected = hmac.digest(adapter.relay.encode(), stamp.encode() + b"." + body, "sha256").hex()
    if not hmac.compare_digest(expected.encode(), signature.encode()):
        raise PermissionDenied
    data = json.loads(body)
    if not isinstance(data, dict) or set(data) != {"event", "reference"}:
        raise ValueError
    if not isinstance(data["event"], str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,100}", data["event"]):
        raise ValueError
    return data["reference"], "relay:" + data["event"], digest(body.decode())


@csrf_exempt
@require_POST
def webhook(request, provider):
    adapter = available(settings.SUBSCRIPTION_SANDBOX_BUSINESS).get(provider)
    if not adapter or not settings.SUBSCRIPTION_SANDBOX_BUSINESS:
        raise PermissionDenied
    try:
        if not 0 < int(request.META.get("CONTENT_LENGTH") or 0) <= 32768 or len(request.body) > 32768:
            raise RequestDataTooBig
        if request.content_type == "application/json":
            values = relay(request, adapter, request.body)
        elif request.content_type == "application/x-www-form-urlencoded" and isinstance(adapter, SSLCommerz):
            if any(len(items) != 1 for _, items in request.POST.lists()):
                raise ValueError
            values = adapter.ipn(request.POST)
        else:
            raise ValueError
        if not isinstance(values[0], str) or not re.fullmatch(r"[a-f0-9]{28}", values[0]):
            raise ValueError
        reconciliation.notify(provider, adapter.store, *values)
    except RequestDataTooBig:
        return HttpResponse(status=413)
    except (ValueError, RecursionError, TypeError):
        return HttpResponse(status=400)
    except ValidationError:
        return HttpResponse(status=409)
    return JsonResponse({"queued": True}, status=202)
