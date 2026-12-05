"""Optional Chrome smoke test. Set CHROME_BIN and put Node 22+ on PATH."""
import os
from pathlib import Path
import secrets
import subprocess
import sys
import tempfile
from threading import Thread
from wsgiref.simple_server import make_server

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ["DJANGO_SETTINGS_MODULE"] = "config.settings.development"


def main():
    import django
    from django.conf import settings
    from django.core.management import call_command
    from django.core.wsgi import get_wsgi_application
    from django.contrib.staticfiles.handlers import StaticFilesHandler
    from django.db import connections

    with tempfile.TemporaryDirectory(prefix="smarthisab-browser-") as work:
        settings.DATABASES = {"default": {"ENGINE": "django.db.backends.sqlite3", "NAME": Path(work) / "smoke.sqlite3"}}
        django.setup()
        from apps.authentication.models import User
        from apps.tenants.models import Branch
        from apps.catalogue.models import Unit
        from apps.tenants.services import open_business

        call_command("migrate", verbosity=0)
        from apps.subscriptions.models import Edition, Feature, Package, PlatformSettings
        edition = Edition.objects.create(package=Package.objects.create(name="Browser trial"), revision=1,
                                         trial_days=7, features=Feature.values)
        PlatformSettings.objects.create(pk=1, trial=edition)
        edition.price_set.create(months=1, amount="99.00", currency="BDT")
        password = secrets.token_urlsafe(30)
        actor = User.objects.create_user("browser@example.invalid", password)
        first = open_business(actor, "Browser test shop")
        Unit.objects.create(business=first, name="Each", dimension="count")
        Branch.objects.create(business=first, name="Main outlet")
        other = open_business(User.objects.create_user("other@example.invalid"), "Private shop")
        with make_server("127.0.0.1", 0, StaticFilesHandler(get_wsgi_application())) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                subprocess.run(["node", ROOT / "scripts/browser_smoke.mjs"], check=True, timeout=90,
                               env=dict(os.environ, BASE_URL=f"http://127.0.0.1:{server.server_port}",
                                        PROFILE=str(Path(work) / "chrome"), TEST_PASSWORD=password,
                                        OWN_BUSINESS=str(first.pk), FOREIGN_BUSINESS=str(other.pk)))
            finally:
                server.shutdown()
                worker.join()
                connections.close_all()


if __name__ == "__main__":
    main()
