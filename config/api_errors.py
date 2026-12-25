from uuid import uuid4
from .trace import request_id as current_request_id
from rest_framework.exceptions import ValidationError
from rest_framework.response import Response
from rest_framework.views import exception_handler


def error_response(code, detail, status, fields=None):
    request_id = current_request_id.get() or uuid4().hex
    return Response({"code": code, "detail": detail, "fields": fields or {}, "request_id": request_id},
                    status=status, headers={"X-Request-ID": request_id})


def handle_exception(exc, context):
    response = exception_handler(exc, context)
    if response is None:
        return None
    if isinstance(exc, ValidationError):
        result = error_response("invalid_input", "Check the submitted fields.", response.status_code, response.data)
    else:
        detail = response.data.get("detail", "Request failed.")
        result = error_response(getattr(detail, "code", "request_failed"), str(detail), response.status_code)
    for header in ("WWW-Authenticate", "Retry-After"):
        if header in response:
            result[header] = response[header]
    return result
