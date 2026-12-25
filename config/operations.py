"""Record route identifiers only. Never record submitted values or full URLs."""
import logging
from uuid import uuid4

from django.conf import settings

from .trace import request_id

events = logging.getLogger("smarthisab.operations")


def boundary(get_response):
    def middleware(request):
        if settings.SECURE_PROXY_SSL_HEADER and request.META.get("REMOTE_ADDR") not in settings.TRUSTED_PROXY_IPS:
            request.META.pop("HTTP_X_FORWARDED_PROTO", None)
        request.audit_id = uuid4().hex
        token = request_id.set(request.audit_id)
        try:
            response = get_response(request)
        finally:
            request_id.reset(token)
        response["X-Request-ID"] = request.audit_id
        if request.method not in {"GET", "HEAD", "OPTIONS"} or response.status_code >= 400:
            events.info("request", extra={"request": request, "status_code": response.status_code})
        if 500 <= response.status_code <= 599:
            # Only a status class crosses this boundary. Keep the original response
            # and sanitized stderr channel available even during a database outage.
            try:
                from apps.subscriptions.health import record_http
                record_http(response.status_code)
            except Exception:
                events.warning("health counter unavailable")
        return response
    return middleware
