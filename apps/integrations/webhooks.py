import base64
import hashlib
import hmac
import json
import os
import re
import time
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from django.core.exceptions import PermissionDenied, RequestDataTooBig
from django.db import transaction
from django.http import Http404, JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST
from .adapters import Conflict
from .models import Connection
from apps.subscriptions.policy import MaintenancePaused, policy
from .services import enqueue, branch_scope


def verify(provider, headers, body, secret):
    if provider == "woo":
        digest = base64.b64encode(hmac.digest(secret, body, "sha256")).decode()
        return hmac.compare_digest(digest.encode(), headers.get("X-WC-Webhook-Signature", "").encode())
    parts = [item.partition("=") for item in headers.get("Stripe-Signature", "").split(",")]
    times = [value for name, _, value in parts if name == "t"]
    if len(times) != 1 or not times[0].isascii() or not times[0].isdigit() or len(times[0]) > 12:
        return False
    if abs(time.time() - int(times[0])) > 300:
        return False
    digest = hmac.new(secret, times[0].encode()+b"."+body, hashlib.sha256).hexdigest()
    return any(hmac.compare_digest(digest.encode(), value.encode()) for name, _, value in parts if name == "v1")


def integer(value, minimum=1):
    if type(value) is not int or not minimum <= value < 2**63:
        raise ValueError
    return value


def order(data):
    modified = datetime.fromisoformat(data["date_modified_gmt"])
    if modified.tzinfo is None:
        modified = modified.replace(tzinfo=timezone.utc)
    status, currency = data["status"], data["currency"]
    if not isinstance(status, str) or not re.fullmatch(r"[A-Za-z0-9_-]{1,32}", status):
        raise ValueError
    if not isinstance(currency, str) or not re.fullmatch(r"[A-Z]{3}", currency):
        raise ValueError
    if not isinstance(data["total"], str) or len(data["total"]) > 32:
        raise ValueError
    total = Decimal(data["total"])
    if not total.is_finite() or total < 0 or total > Decimal("999999999999.99") or total.as_tuple().exponent < -2:
        raise ValueError
    items = data["line_items"]
    if not isinstance(items, list) or not 0 < len(items) <= 250:
        raise ValueError
    lines = [{"product_id": integer(i["product_id"]), "variation_id": integer(i.get("variation_id", 0), 0),
              "quantity": integer(i["quantity"])} for i in items]
    return {"id": integer(data["id"]), "status": status, "currency": currency, "total": str(total),
            "customer_id": integer(data.get("customer_id", 0), 0), "line_items": lines,
            "date_modified_gmt": modified.astimezone(timezone.utc).isoformat(timespec="microseconds")}


@csrf_exempt
@require_POST
def receive(request, provider, ident):
    from django.conf import settings
    if not settings.ENABLE_PROVIDER_SIMULATIONS:
        return JsonResponse({"error": "disabled"}, status=404)
    c = get_object_or_404(Connection.objects.select_related("branch", "operator"), public_id=ident,
                          provider=provider, enabled=True, provider__in=["woo", "payment"])
    secret = os.environ.get("INTEGRATION_WEBHOOK_" + c.public_id.hex.upper())
    if not secret:
        return JsonResponse({"error": "unconfigured"}, status=503)
    try:
        if int(request.META.get("CONTENT_LENGTH") or 0) > 262144:
            raise RequestDataTooBig
        body = request.body
        if len(body) > 262144:
            raise RequestDataTooBig
        if not verify(provider, request.headers, body, secret.encode()):
            raise PermissionDenied
        session = {"business": c.branch.business_id, "branch": c.branch_id}
        if provider == "payment":
            # Accept signed evidence only. Tenant posting remains paused in the worker.
            ctx = branch_scope(c.operator, session, c.branch.business_id, c.branch_id, "read")
            if not policy(ctx.business).permits("integrations", "write"):
                raise PermissionDenied
        else:
            branch_scope(c.operator, session, c.branch.business_id, c.branch_id)
        data = json.loads(body)
        if provider == "woo":
            payload = order(data)
            op, key = "order", hashlib.sha256(body).hexdigest()
        else:
            if data["livemode"] is not False or data["type"] != "payment_intent.succeeded":
                raise ValueError
            obj = data["data"]["object"]
            if obj["status"] != "succeeded" or obj["object"] != "payment_intent":
                raise ValueError
            event, reference = data["id"], obj["id"]
            if not all(isinstance(v, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,99}", v) for v in (event, reference)):
                raise ValueError
            if not isinstance(obj["currency"], str) or not re.fullmatch(r"[a-z]{3}", obj["currency"]):
                raise ValueError
            payload = {"reference": reference, "amount": integer(obj["amount_received"]), "currency": obj["currency"]}
            op, key = "settlement", event
        with transaction.atomic():
            job = enqueue(c, c.operator, "webhook:"+key, op, payload)
    except RequestDataTooBig:
        return JsonResponse({"error": "payload too large"}, status=413)
    except MaintenancePaused:
        return JsonResponse({"error": "maintenance"}, status=503, headers={"Retry-After": "300"})
    except (PermissionDenied, Http404):
        return JsonResponse({"error": "forbidden"}, status=403)
    except Conflict:
        return JsonResponse({"error": "event conflict"}, status=409)
    except (ValueError, TypeError, KeyError, InvalidOperation, OverflowError, RecursionError):
        return JsonResponse({"error": "invalid event"}, status=400)
    return JsonResponse({"job": job.pk}, status=202)
