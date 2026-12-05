"""Migrate and test a fresh, loopback-only PostgreSQL cluster with local PostgreSQL tools."""
import os
from pathlib import Path
import secrets
import socket
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]


def main():
    with tempfile.TemporaryDirectory(prefix="smarthisab-pg-") as temp:
        data = Path(temp) / "data"
        with socket.socket() as sock:
            sock.bind(("127.0.0.1", 0))
            port = str(sock.getsockname()[1])
        env = dict(os.environ, PGHOST="127.0.0.1", PGPORT=port, PGUSER="cluster_owner",
                   PGDATABASE="postgres", PGPASSWORD=secrets.token_urlsafe(36),
                   DJANGO_SETTINGS_MODULE="config.settings.development")

        def run(*args, **kwargs):
            subprocess.run(args, check=True, cwd=ROOT, env=env, **kwargs)

        pwfile = Path(temp) / "initial-password"
        pwfile.write_text(env["PGPASSWORD"], encoding="ascii")
        run("initdb", "-D", data, "-U", env["PGUSER"], "--auth=scram-sha-256",
            "--encoding=UTF8", "--locale=C", f"--pwfile={pwfile}")
        pwfile.unlink()
        run("pg_ctl", "-D", data, "-l", Path(temp) / "postgres.log", "-w", "-o",
            f"-h 127.0.0.1 -p {port}", "start")
        try:
            password = secrets.token_hex(32)
            run("psql", "-X", "-v", "ON_ERROR_STOP=1", input=
                f"CREATE ROLE phase_one LOGIN CREATEDB PASSWORD '{password}';", text=True)
            run("createdb", "-O", "phase_one", "phase_one")
            env.update(PGDATABASE="phase_one", PGUSER="phase_one", PGPASSWORD=password)
            if "--browser" in sys.argv:
                run(sys.executable, "-c", "from scripts.check_browser import main; main()")
                return
            run("psql", "-X", "-c", "SELECT current_user, current_database(), version()")
            # Exercise the upgrade path on the disposable database before creating the fresh pytest DB.
            run(sys.executable, "manage.py", "migrate", "tenants", "0003", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.authentication.models import User\n"
                "from apps.tenants.models import Business, Branch, Membership\n"
                "u = User.objects.create_user('upgrade@example.invalid')\n"
                "for active in (True, False):\n"
                "    b = Business.objects.create(name='Phase 01 fixture', owner=u, active=active)\n"
                "    Membership.objects.create(business=b, user=u)\n"
                "    Branch.objects.create(business=b, name='Existing outlet')")
            run(sys.executable, "manage.py", "migrate", "catalogue", "0002", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.catalogue.models import Product, Unit, Variant\n"
                "from apps.tenants.models import Business\n"
                "b = Business.objects.get(active=True)\n"
                "u = Unit.objects.create(business=b, name='Each', dimension='count')\n"
                "p = Product.objects.create(business=b, name='Existing goods', kind='simple', unit=u)\n"
                "Variant.objects.create(business=b, product=p, sku='UPGRADE', barcode='001234', retail=25)")
            run(sys.executable, "manage.py", "migrate", "trading", "0002", "--noinput")
            run(sys.executable, "manage.py", "migrate", "subscriptions", "0006", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.subscriptions.models import Account, Coverage, Price\n"
                "from apps.tenants.models import Branch, Membership\n"
                "from apps.catalogue.models import Variant\n"
                "from apps.trading.models import Balance, Document\n"
                "assert Variant.objects.get(sku='UPGRADE').barcode == '001234'\n"
                "assert not Balance.objects.exists() and not Document.objects.exists()\n"
                "assert set(Account.objects.values_list('state', flat=True)) == {'legacy','suspended'}\n"
                "assert Coverage.objects.filter(kind='legacy',edition__sellable=False).count() == 2\n"
                "assert Branch.objects.count() == Membership.objects.count() == 2 and not Price.objects.exists()\n"
                "print('PASS Phase 01 upgrade: both workspaces, memberships, branches and suspension preserved')")
            run(sys.executable, "manage.py", "shell", "-c",
                "from uuid import uuid4\n"
                "from decimal import Decimal\n"
                "from django.utils import timezone\n"
                "from django.db import transaction\n"
                "from apps.catalogue.models import Variant\n"
                "from apps.tenants.models import Branch, Warehouse\n"
                "from apps.trading.models import Document, PostingEvent\n"
                "from apps.trading.services import move, entry\n"
                "v=Variant.objects.get(sku='UPGRADE'); b=v.business; branch=Branch.objects.get(business=b)\n"
                "with transaction.atomic():\n"
                "    w=Warehouse.objects.create(business=b, branch=branch, name='Prior stockroom')\n"
                "    d=Document.objects.create(business=b, branch=branch, warehouse=w, actor=b.owner, "
                "key=uuid4(), digest='a'*64, operation='opening', date=timezone.localdate(), total=12)\n"
                "    move(d,v,3,Decimal('12.00'),4,0); entry(d,'Stock','Opening equity',12)\n"
                "    PostingEvent.objects.create(business=b, document=d)")
            run(sys.executable, "manage.py", "migrate", "--noinput")
            run(sys.executable, "manage.py", "shell", "-c",
                "from apps.trading.models import Balance, Document, PostingEvent\n"
                "from apps.pos.models import Receipt, Shift\n"
                "d=Document.objects.get(operation='opening'); balance=Balance.objects.get(variant__sku='UPGRADE')\n"
                "assert balance.qty==d.movements.get().qty==3 and balance.value==d.journal.get().amount==12\n"
                "assert PostingEvent.objects.filter(document=d).exists() and not Receipt.objects.exists() and not Shift.objects.exists()\n"
                "print('PASS Phase 04 upgrade: opening stock, ledger, journal and event preserved')")
            run(sys.executable, "manage.py", "migrate", "--check")
            run(sys.executable, "manage.py", "check")
            run(sys.executable, "manage.py", "makemigrations", "--check", "--dry-run")
            run(sys.executable, "-m", "pytest", "-q")
        finally:
            run("pg_ctl", "-D", data, "-m", "fast", "-w", "stop")


if __name__ == "__main__":
    main()
