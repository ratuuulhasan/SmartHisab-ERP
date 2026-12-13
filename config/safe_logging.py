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
        code = getattr(record, "status_code", None)
        if isinstance(code, int):
            event["status"] = code
        if record.exc_info and record.exc_info[0]:
            event["exception"] = record.exc_info[0].__name__
        return json.dumps(event)
