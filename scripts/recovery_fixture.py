"""Synthetic data for scripts/check_postgres.py --recovery. No production inputs."""
from collections import Counter
from hashlib import sha256
from io import BytesIO
import json
import os
from pathlib import Path
from uuid import uuid4

from django.db import connection
from django.db.models import Sum
from django.test import Client
from django.urls import reverse
from PIL import Image

from apps.accounting.reports import report
from apps.authentication.models import User
from apps.catalogue.models import Product, ProductImage, Unit, Variant
from apps.pos.models import Receipt, Shift
from apps.pos.operations import operate
from apps.pos.services import outstanding, post
from apps.subscriptions.models import (Edition, Feature, Invoice, Package, Payment, PlatformSettings,
                                       Price, Reply, Ticket)
from apps.tenants.context import resolve
from apps.tenants.models import Branch, Business, Warehouse
from apps.tenants.services import open_business
from apps.trading.models import Balance, Contact, Document, JournalTransfer, Movement
from apps.trading.services import account_due
from apps.website.models import Entry, Revision
from scripts.recovery_drill import check, compare, snapshot
from tests.test_pos import context, sale
from tests.test_trading import command, line


def picture(color, fmt="PNG"):
    out = BytesIO()
    Image.new("RGB", (16, 12), color).save(out, fmt)
    return out.getvalue()


def seed(media):
    check(not Business.objects.exists() and not User.objects.exists(), "Requires an empty fixture")
    plan = Edition.objects.create(package=Package.objects.create(name="Recovery"), revision=1,
                                  features=Feature.values, trial_days=7)
    PlatformSettings.objects.create(pk=1, trial=plan)
    owner = User.objects.create_user("fixture@example.invalid", os.environ["RECOVERY_LOGIN"])
    business = open_business(owner, "Fixture")
    other = open_business(User.objects.create_user("outside@example.invalid"), "Outside")
    Branch.objects.create(business=other, name="Other")
    branch = Branch.objects.create(business=business, name="Main")
    store = Warehouse.objects.create(business=business, branch=branch, name="Store")
    unit = Unit.objects.create(business=business, name="Pair", dimension="count")
    product = Product.objects.create(business=business, unit=unit, name="Shoe", kind="simple")
    item = Variant.objects.create(business=business, product=product, sku="PAIR", barcode="PAIR", retail=10)
    party = Contact.objects.create(business=business, name="Trader", customer=True, supplier=True, credit_limit=100)
    shop = (owner, business, branch, store, party, [item])
    command(shop, "opening", warehouse=store.pk, lines=[line(item, 3, 4)])
    order = command(shop, "order", warehouse=store.pk, contact=party.pk, lines=[line(item, 2, 4)])
    command(shop, "receive", source=order.pk, lines=[line(item, 2)])
    register = operate(*context(shop), "register", {"name": "Till", "warehouse": store.pk, "prefix": "REC"})
    shift = operate(*context(shop), "open", {"register": register.pk, "opening": "0"})
    post(*context(shop), "sale", sale(shift, item, cash="4", customer=party.pk))

    ProductImage.objects.create(business=business, product=product, jpeg=picture("red", "JPEG"), alt="Fixture")
    ticket = Ticket.objects.create(business=business, subject="Fixture")
    Reply.objects.create(ticket=ticket, author=owner, body="Proof", attachment=picture("green"))
    price = Price.objects.create(edition=plan, months=1, amount=50, currency="BDT")
    invoice = Invoice.objects.create(business=business, price=price, key=uuid4(), subtotal=50, discount=0,
                                     total=50, currency="BDT")
    proof = picture("blue")
    Payment.objects.create(invoice=invoice, reference="FIXTURE", amount=50, currency="BDT", submitted_by=owner,
                           evidence=proof, evidence_hash=sha256(proof).hexdigest())
    editor = User.objects.create_superuser("editor@example.invalid", os.environ["RECOVERY_LOGIN"])
    entry = Entry.objects.create(language="en", kind="logo", slug="site")
    Revision.objects.create(entry=entry, author=editor, data={}, image=picture("purple"))
    # Additional file tree probes exercise the operations archive independently of database images.
    for name, color in (("a/shared.png", "yellow"), ("b/nested/shared.png", "black")):
        target = media / name
        target.parent.mkdir(parents=True)
        target.write_bytes(picture(color))


def verify_replay():
    receipt = Receipt.objects.select_related("document").get()
    doc = receipt.document
    payload = sale(Shift.objects.get(), Variant.objects.get(), cash="4",
                   customer=doc.contact_id, key=str(doc.key))
    replay = post(*context((doc.actor, doc.business, doc.branch)), "sale", payload)
    check(replay.pk == receipt.pk and Receipt.objects.count() == 1, "Duplicate restored checkout")
    print("PASS original checkout key returned the restored receipt")


def extra_sale():
    branch = Branch.objects.get(name="Main")
    shop = (branch.business.owner, branch.business, branch)
    return post(*context(shop), "sale", sale(Shift.objects.get(), Variant.objects.get()))


def reconcile():
    receipt = Receipt.objects.get()
    doc = receipt.document
    balance = Balance.objects.get()
    check((balance.qty, balance.value) == (4, 16), "Wrong stock balance")
    check(Movement.objects.filter(business=doc.business, variant=balance.variant, warehouse=balance.warehouse)
          .aggregate(q=Sum("qty"), v=Sum("value")) == {"q": 4, "v": 16}, "Movement mismatch")
    check(outstanding(receipt) == 6 and account_due(Document.objects.get(operation="receive")) == 8,
          "Invoice due mismatch")
    pairs = Counter(JournalTransfer.objects.values_list("document__operation", "debit__name", "credit__name", "amount"))
    check(pairs == Counter([("opening", "Stock", "Opening equity", 12), ("receive", "Stock", "Payables", 8),
                            ("sale", "Cost of goods sold", "Stock", 4), ("sale", "Receivables", "Sales", 10),
                            ("sale", "Cash", "Receivables", 4)]), "Journal mismatch")
    ctx = resolve(doc.actor, {"business": doc.business_id, "branch": doc.branch_id})
    totals = dict(report(ctx, "dashboard", doc.date, doc.date)[0]["rows"])
    expected = {"Net sales": 10, "Net purchases": 8, "Net profit": 6, "Closing stock value": 16,
                "Customer due": 6, "Supplier due": 8}
    check(all(totals[k] == value for k, value in expected.items()), "Financial report mismatch")
    print("PASS five journal pairs and inventory", expected)


def access():
    image, reply, payment = ProductImage.objects.get(), Reply.objects.get(), Payment.objects.get()
    check(sha256(payment.evidence).hexdigest() == payment.evidence_hash, "Evidence mismatch")
    for blob in (image.jpeg, reply.attachment, payment.evidence, Revision.objects.get().image):
        with Image.open(BytesIO(blob)) as photo:
            photo.load()
    urls = [(reverse("catalogue-image", args=[image.business_id, image.pk]), image.jpeg),
            (reverse("billing-attachment", args=[image.business_id, reply.ticket_id, reply.pk]), reply.attachment)]
    for branch in Branch.objects.all():
        client = Client(HTTP_HOST="127.0.0.1")
        owner = branch.business.owner
        if branch.business_id == image.business_id:
            check(client.login(email=owner.email, password=os.environ["RECOVERY_LOGIN"]), "Login failed")
        else:
            client.force_login(owner)
        session = client.session
        session.update({"business": branch.business_id, "branch": branch.pk})
        session.save()
        proof = client.get(reverse("platform:proof", args=[payment.pk]))
        check(proof.status_code in (403, 404) and bytes(payment.evidence) not in proof.content,
              "Platform evidence exposed to a business user")
        for url, content in urls:
            response = client.get(url)
            if branch.business_id == image.business_id:
                check(response.status_code == 200 and response.content == bytes(content), "Owner media mismatch")
            else:
                check(response.status_code in (403, 404) and bytes(content) not in response.content,
                      "Foreign media access")
    print("PASS four image stores, owner sign-in, scoped product and ticket access")


def stage(action):
    root = Path(os.environ["RECOVERY_FIXTURE_ROOT"])
    expected = "phase_restore" if action == "verify" else "phase_one"
    db = connection.settings_dict
    check(db["HOST"] == "127.0.0.1" and db["NAME"] == expected and db["USER"] == "phase_one"
          and (root / "data" / "postmaster.pid").is_file(), "Requires the disposable recovery cluster")
    media = root / "media"
    manifest = root / "manifest.json"
    if action == "seed":
        seed(media)
    elif action == "snapshot":
        reconcile()
        manifest.write_text(json.dumps(snapshot(media)), encoding="utf-8")
    elif action == "later":
        extra_sale()
        (media / "after.txt").write_text("After cutoff", encoding="utf-8")
        check(Receipt.objects.count() == 2 and Balance.objects.get().qty == 3, "Missing post-cutoff transaction")
    elif action == "verify":
        if os.environ.get("RECOVERY_DECRYPTED") == "1":
            manifest = root / "decrypted" / "manifest.json"
        expected = json.loads(manifest.read_text(encoding="utf-8"))
        compare(snapshot(root / "restored"), expected)
        print("PASS matching manifest", {k: len(v) for k, v in expected.items()})
        check(Business.objects.count() == 2 and Receipt.objects.count() == 1, "Cutoff mismatch")
        verify_replay()
        reconcile()
        access()
        extra_sale()
        check(Receipt.objects.count() == 2 and Balance.objects.get().qty == 3, "Restored posting failed")
        print("PASS one post-cutoff sale and file excluded, fresh sale on restored copy")
    else:
        raise ValueError("Unknown stage")
