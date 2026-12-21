"""Production log output is an allowlist. Never format an exception or request payload."""
import json
import logging
import re


class EventFormatter(logging.Formatter):
    def format(self, record):
        request = getattr(record, "request", None)
        match = getattr(request, "resolver_match", None)
        event = {"level": record.levelname, "source": record.name,
                 "time": self.formatTime(record)}
        view = getattr(match, "view_name", None)
        if view and re.fullmatch(r"[\w.:_-]{1,128}", view):
            event["view"] = view
        identifier = getattr(request, "audit_id", "")
        if re.fullmatch(r"[0-9a-f]{32}", identifier):
            event["request_id"] = identifier
            actor = getattr(request, "_cached_user", None)
            if actor is not None and actor.is_authenticated:
                event["actor_id"] = actor.pk
            route = getattr(match, "kwargs", {})
            for key in ("business","branch","pk","target"):
                if isinstance(route.get(key), int):
                    event[key] = route[key]
            event["method"] = request.method if request.method in {"POST","PUT","PATCH","DELETE","GET"} else "other"
        code = getattr(record, "status_code", None)
        if isinstance(code, int):
            event["status"] = code
        if record.exc_info and record.exc_info[0]:
            event["exception"] = record.exc_info[0].__name__
        return json.dumps(event)
