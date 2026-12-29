"""Chrome acceptance on a disposable PostgreSQL cluster. Set CHROME_BIN and use Node 24+."""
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


def verify_first_sale():
    """Independent expected values for the isolated new owner's shoe sale."""
    from apps.onboarding.models import Progress
    from apps.pos.models import Receipt
    from apps.pos.services import shift_cash
    from apps.trading.models import Balance, Document, Movement, PostingEvent

    setup = Progress.objects.get(business__owner__email="trial@example.invalid")
    shop = setup.business
    assert setup.step == 13 and 9 in setup.completed and 10 in setup.completed
    assert setup.warehouse.branch_id == setup.branch_id
    docs = Document.objects.filter(business=shop)
    opening = docs.get(operation="opening")
    sale = docs.get(operation="sale")
    assert sale.actor_id == shop.owner_id and sale.currency == "BDT"
    assert sale.branch_id == opening.branch_id == setup.branch_id
    assert sale.warehouse_id == opening.warehouse_id == setup.warehouse_id
    assert sale.total == 1200 and opening.total == 2400
    receipt = Receipt.objects.get(business=shop)
    assert receipt.document_id == sale.pk and receipt.cash == 1200 and receipt.due == 0
    assert receipt.shift.opening == 0 and shift_cash(receipt.shift) == 1200
    stock = Balance.objects.get(business=shop, warehouse=setup.warehouse, variant__sku="FIRST-42")
    assert (stock.qty, stock.value) == (2, 1600)
    changes = Movement.objects.filter(business=shop, warehouse=setup.warehouse, variant=stock.variant)
    assert list(changes.order_by("pk").values_list("qty", "value")) == [(3, 2400), (-1, -800)]
    assert PostingEvent.objects.filter(business=shop, document__in=[sale, opening]).count() == 2
    assert sorted(sale.journal.values_list("debit__name", "credit__name", "amount")) == [
        ("Cash", "Receivables", 1200), ("Cost of goods sold", "Stock", 800),
        ("Receivables", "Sales", 1200)]
    print("PASS UI-33.16 single receipt, stock 2, inventory BDT 1600, cash 1200, gross profit 400")


def prepare_trial(password):
    from apps.authentication.models import User
    from apps.signup.models import Offer
    from apps.subscriptions.models import Edition, Feature, Package, PlatformSettings
    from apps.website.services import change

    edition = Edition.objects.create(package=Package.objects.create(name="Browser trial"), revision=1,
                                     trial_days=7, features=Feature.values)
    PlatformSettings.objects.create(pk=1, trial=edition, bank_instructions="Isolated browser fixture")
    edition.price_set.create(months=1, amount="99.00", currency="BDT")
    publisher = User.objects.create_superuser("publisher@example.invalid", password)
    Offer.objects.create(edition=edition, visible=True)
    change(publisher, "en", "page", "terms", "save",
           {"version": "0", "title": "Browser terms", "body": "Disposable browser fixture"}, {})
    change(publisher, "en", "page", "terms", "publish", {"version": "1", "approved": "yes"}, {})


def owner_session():
    import re
    from django.conf import settings
    from django.contrib.staticfiles.handlers import StaticFilesHandler
    from django.core import mail
    from django.core.wsgi import get_wsgi_application
    from django.db import connections
    from django.core.exceptions import ObjectDoesNotExist, MultipleObjectsReturned
    from wsgiref.simple_server import WSGIRequestHandler

    class QuietHandler(WSGIRequestHandler):
        def log_message(self, *args):
            pass  # Do not record browser URLs or verification requests.

    from apps.authentication.models import User
    from apps.website.services import change

    publisher = User.objects.get(email="publisher@example.invalid")
    change(publisher, "bn", "page", "terms", "save",
           {"version": "0", "title": "পরীক্ষার শর্ত", "body": "শুধু অনুশীলনের জন্য। আসল তথ্য দেবেন না।"}, {})
    change(publisher, "bn", "page", "terms", "publish", {"version": "1", "approved": "yes"}, {})
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    settings.SIGNUP_VERIFY_PHONE = False
    settings.SIGNUP_SMS_ADAPTER = ""
    settings.SESSION_COOKIE_NAME = "practice_" + secrets.token_hex(8)
    settings.CSRF_COOKIE_NAME = "practice_csrf_" + secrets.token_hex(8)
    with make_server("127.0.0.1", 0, StaticFilesHandler(get_wsgi_application()),
                     handler_class=QuietHandler) as server:
        worker = Thread(target=server.serve_forever, daemon=True)
        worker.start()
        try:
            print(f"TEST ONLY | Private window: http://127.0.0.1:{server.server_port}/pricing/")
            print("Use trial@example.invalid and synthetic details only. No real payments.")
            while True:
                action = input("code = local test inbox | check = first sale | quit = end session > ").strip()
                if action == "quit":
                    break
                if action == "code":
                    message = next((m for m in reversed(getattr(mail, "outbox", []))
                                    if m.to == ["trial@example.invalid"] and m.subject == "SmartHisab registration"), None)
                    match = message and re.search(r": ([0-9]{8})\n", message.body)
                    print("Local test only: " + match[1] if match else "No test registration code yet.")
                elif action == "check":
                    try:
                        verify_first_sale()
                    except (AssertionError, ObjectDoesNotExist, MultipleObjectsReturned):
                        print("Incomplete or different from FIRST-42 exercise. Review before closing.")
        except (EOFError, KeyboardInterrupt):
            pass
        finally:
            server.shutdown()
            worker.join()
            connections.close_all()


def main(manual=False):
    import django
    from django.core.management import call_command
    from django.core.wsgi import get_wsgi_application
    from django.contrib.staticfiles.handlers import StaticFilesHandler
    from django.db import connections

    with tempfile.TemporaryDirectory(prefix="smarthisab-browser-") as work:
        django.setup()
        from apps.authentication.models import User
        from apps.tenants.models import Branch, BranchAccess, Membership, Role, Warehouse
        from apps.catalogue.models import Unit
        from apps.tenants.services import open_business

        from django.conf import settings
        if manual:
            import re
            db = settings.DATABASES["default"]
            if (not __debug__ or not re.fullmatch(r"owner_session_[0-9a-f]{16}", db["NAME"])
                    or db["HOST"] != "127.0.0.1" or db["USER"] != "phase_one"):
                raise RuntimeError("Use scripts/check_postgres.py --owner-session")
            settings.MEDIA_ROOT = Path(work) / "media"
        call_command("migrate", verbosity=0)
        password = secrets.token_urlsafe(30)
        prepare_trial(password)
        if manual:
            return owner_session()
        actor = User.objects.create_user("browser@example.invalid", password)
        first = open_business(actor, "Browser test shop")
        Unit.objects.create(business=first, name="Each", dimension="count")
        branch = Branch.objects.create(business=first, name="Main outlet")
        Warehouse.objects.create(business=first, branch=branch, name="Main warehouse")
        reviewer = User.objects.create_user("reviewer@example.invalid", password)
        role = Role.objects.create(business=first,name="Returns supervisor",grants=["correct.approve","correct.post"])
        member = Membership.objects.create(business=first,user=reviewer,role=role)
        from apps.tenants.models import WarehouseAccess
        assignment = BranchAccess.objects.create(business=first,membership=member,branch=branch)
        WarehouseAccess.objects.create(business=first, branch=branch, assignment=assignment,
                                       warehouse=Warehouse.objects.get(branch=branch))
        other = open_business(User.objects.create_user("other@example.invalid", password), "Private shop")
        # Independent cashier fixture for variant selection and partial checkout.
        from apps.catalogue.models import Attribute, Option, Product, ProductImage, Selection, Variant
        from apps.pos.models import Register
        from apps.trading.models import Contact
        from apps.trading.services import post
        from django.utils import timezone
        from uuid import uuid4
        outlet = Branch.objects.create(business=other, name="Shoe outlet")
        depot = Warehouse.objects.create(business=other, branch=outlet, name="Shoe room")
        Register.objects.create(business=other, warehouse=depot, name="Shoe till")
        seller = User.objects.create_user("cashier@example.invalid", password)
        role = Role.objects.create(business=other, name="Seller", grants=["pos.sell", "pos.print", "pos.credit", "product.view", "trade.view"])
        seller_link = Membership.objects.create(business=other, user=seller, role=role)
        access = BranchAccess.objects.create(business=other, membership=seller_link, branch=outlet)
        WarehouseAccess.objects.create(business=other, branch=outlet, assignment=access, warehouse=depot)
        Contact.objects.create(business=other, name="Test buyer", customer=True, credit_limit=100)
        pairs = Unit.objects.create(business=other, name="Pair", dimension="count")
        shoes = Product.objects.create(business=other, name="Walking shoe", unit=pairs, kind="variable")
        size = Attribute.objects.create(business=other, name="Size")
        from io import BytesIO
        from PIL import Image
        photo = BytesIO()
        Image.new("RGB", (480, 360), "#B5173A").save(photo, "JPEG")
        ProductImage.objects.create(business=other, product=shoes, jpeg=photo.getvalue(), alt="Test image")
        color = Attribute.objects.create(business=other, name="Color")
        stock = []
        for value, shade in (("40", "Blue"), ("42", "Black")):
            option = Option.objects.create(business=other, attribute=size, name=value)
            variant = Variant.objects.create(business=other, product=shoes, retail=25,
                                             sku="SH-"+value, barcode="000"+value, combination=str(option.pk))
            Selection.objects.create(business=other, variant=variant, option=option)
            tone = Option.objects.create(business=other, attribute=color, name=shade)
            Selection.objects.create(business=other, variant=variant, option=tone)
            stock.append({"variant": variant.pk, "qty": "2", "unit_cost": "10"})
        post(other.owner, {"business": other.pk, "branch": outlet.pk}, other.pk, outlet.pk, "opening",
             {"date": timezone.localdate().isoformat(), "key": str(uuid4()), "warehouse": depot.pk, "lines": stock})
        settings.EMAIL_FILE_PATH = Path(work) / "mail"
        settings.SUBSCRIPTION_SANDBOX_BUSINESS = str(first.pk)
        settings.SUBSCRIPTION_SANDBOX_SECRETS = {}
        settings.SUBSCRIPTION_TEST_RESULTS = {}
        with make_server("127.0.0.1", 0, StaticFilesHandler(get_wsgi_application())) as server:
            worker = Thread(target=server.serve_forever, daemon=True)
            worker.start()
            try:
                # Overall watchdog only. Individual UI waits remain bounded by the Chrome harness.
                timeout = int(os.environ.get("CHROME_SUITE_TIMEOUT", "240"))
                subprocess.run(["node", ROOT / "scripts/browser_smoke.mjs"], check=True, timeout=timeout,
                               env=dict(os.environ, BASE_URL=f"http://127.0.0.1:{server.server_port}",
                                        MFA_TEST_PYTHON=sys.executable, PROFILE=str(Path(work) / "chrome"), TEST_PASSWORD=password,
                                        TEST_MAIL=str(settings.EMAIL_FILE_PATH),
                                        OWN_BUSINESS=str(first.pk), FOREIGN_BUSINESS=str(other.pk), SHOE_BRANCH=str(outlet.pk),
                                        SHOE_PRODUCT=str(shoes.pk)))
                verify_first_sale()
            finally:
                server.shutdown()
                worker.join()
                connections.close_all()


if __name__ == "__main__":
    subprocess.run([sys.executable, ROOT / "scripts/check_postgres.py", "--browser"], check=True)
