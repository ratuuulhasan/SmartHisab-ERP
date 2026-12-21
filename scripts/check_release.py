"""Offline production startup and collected asset checks for the audit runner."""
import os
import io
import json
import logging
import subprocess
import sys
from pathlib import Path

from passenger_wsgi import application
from django.conf import settings
from django.test import Client


def main():
    assert callable(application) and not settings.DEBUG
    assert settings.DATABASES["default"]["OPTIONS"]["sslmode"] == "verify-full"
    assert settings.SESSION_COOKIE_SECURE and settings.CSRF_COOKIE_SECURE
    assert settings.REQUIRE_VERIFIED_TRIAL and settings.EMAIL_USE_TLS
    assert settings.REQUIRE_ENROLLMENT_APPROVAL and not settings.ENABLE_PROVIDER_SIMULATIONS
    assert settings.SESSION_COOKIE_HTTPONLY and settings.SESSION_COOKIE_SAMESITE == "Lax"
    for name in ("django.request", "django.security.csrf", "django.server"):
        logger = logging.getLogger(name)
        parent = logger
        while not parent.handlers:
            parent = parent.parent
        assert len(parent.handlers) == 1 and not parent.propagate
        handler = parent.handlers[0]
        capture = io.StringIO()
        original = handler.setStream(capture)
        try:
            raise ValueError("fixture-private-value")
        except ValueError:
            logger.exception("Synthetic /reset/fixture-private-value/", extra={"status_code": 500})
        finally:
            handler.setStream(original)
        assert "fixture-private-value" not in capture.getvalue()
        event = json.loads(capture.getvalue())
        assert event["status"] == 500 and event["exception"] == "ValueError"
    print("PASS production Django error and CSRF log redaction")
    for asset in ("pos.js", "pos.css", "vendor/chartjs/chart.umd.min.js", "website.css", "website.js"):
        assert (Path(settings.STATIC_ROOT) / asset).stat().st_size
    client = Client(HTTP_HOST="audit.invalid")
    response = client.get("/accounts/login/", HTTP_X_FORWARDED_PROTO="https")
    assert response.status_code == 301 and response.url == "https://audit.invalid/accounts/login/"
    assert "noindex" in response["X-Robots-Tag"]
    assert b"https://audit.invalid/sitemap.xml" in client.get("/robots.txt", secure=True).content
    for override, expected in [
        ({"DJANGO_TRUST_PROXY_HTTPS":"1","DJANGO_TRUSTED_PROXY_IPS":""}, "List trusted proxy IP"),
        ({"MFA_MASTER_KEY":""}, "Configure a strong independent MFA_MASTER_KEY"),
        ({"DJANGO_SETTINGS_MODULE":"config.settings.development"}, "Passenger requires production settings"),
        ({"DJANGO_ALLOWED_HOSTS":"*"}, "explicit host names"),
        ({"DJANGO_PRIVATE_MEDIA_ROOT":str(settings.STATIC_ROOT)}, "must be separate"),
        ({"DJANGO_PRIVATE_MEDIA_ROOT":str(settings.BASE_DIR / "static" / "uploads")}, "dedicated storage"),
    ]:
        result = subprocess.run([sys.executable, "-c", "import passenger_wsgi"], env={**os.environ, **override},
                                capture_output=True, text=True)
        assert result.returncode and expected in result.stderr
    print("PASS Passenger import, HTTPS redirect, static assets and invalid configuration rejection")


if __name__ == "__main__":
    main()
