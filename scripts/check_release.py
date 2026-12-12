"""Offline production startup and collected asset checks for the audit runner."""
import os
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
    for asset in ("pos.js", "pos.css", "vendor/chartjs/chart.umd.min.js"):
        assert (Path(settings.STATIC_ROOT) / asset).stat().st_size
    client = Client(HTTP_HOST="audit.invalid")
    response = client.get("/accounts/login/", HTTP_X_FORWARDED_PROTO="https")
    assert response.status_code == 301 and response.url == "https://audit.invalid/accounts/login/"
    for override, expected in [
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
