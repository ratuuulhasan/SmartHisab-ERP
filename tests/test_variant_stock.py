from decimal import Decimal
from io import BytesIO

import pytest
from django.urls import reverse
from PIL import Image

from apps.authentication.models import User
from apps.catalogue.models import Attribute, Option, ProductImage, Selection, Variant
from apps.pos.operations import operate
from apps.tenants.models import Warehouse, Branch
from apps.tenants.services import open_business
from tests.test_pos import context
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


def image_for(business, product):
    out = BytesIO()
    Image.new("RGB", (640, 480), "red").save(out, "JPEG")
    return ProductImage.objects.create(business=business, product=product, jpeg=out.getvalue(), alt="Sample")


def test_matrix_scopes_and_distinguishes_zero_from_missing(client, shop, staff):
    member, second, worker = staff
    _, b, branch, warehouse, _, (base, _) = shop
    product = base.product
    product.kind = "variable"
    product.save()
    size = Attribute.objects.create(business=b, name="Size")
    color = Attribute.objects.create(business=b, name="Color")
    for i, (n, shade) in enumerate([("42", "Red"), ("40", "Blue"), ("42", "Blue")]):
        v = base if i == 0 else Variant.objects.create(
            business=b, product=product, sku=f"S{i}", barcode=f"000{i}", combination=str(i), retail=5)
        for axis, value in [(size, n), (color, shade)]:
            opt, _ = Option.objects.get_or_create(business=b, attribute=axis, name=value)
            Selection.objects.create(business=b, variant=v, option=opt)
    command(shop, "opening", warehouse=warehouse.pk, lines=[line(base, 10, 1)])
    command(shop, "opening", warehouse=second.pk, lines=[line(base, 7, 1)])
    path = reverse("catalogue-detail", args=[b.pk, product.pk])
    login(client, shop)
    assert client.get(path).context["stock"]["total"] == 17
    assert client.get(path, {"warehouse": second.pk}).context["stock"]["total"] == 7
    remote = Branch.objects.create(business=b, name="Other")
    hidden = Warehouse.objects.create(business=b, branch=remote, name="Elsewhere")
    assert client.get(path, {"warehouse": hidden.pk}).status_code == 404
    login(client, worker)
    listing = reverse("catalogue", args=[b.pk])
    assert (path + "#variant-stock").encode() in client.get(listing).content
    response = client.get(path)
    matrix = response.context["stock"]
    assert matrix["total"] == 10 and matrix["columns"] == ["Blue", "Red"]
    assert matrix["rows"][0][0] == "40"
    assert matrix["rows"][0][1][0].on_hand == 0
    assert matrix["rows"][0][1][1] is None
    assert matrix["rows"][1][2] == 10
    assert b"Restricted" not in response.content
    assert client.get(path, {"warehouse": second.pk}).status_code == 404
    member.role.grants = ["product.view"]
    member.role.save()
    assert client.get(path).context["stock"] is None
    assert b"#variant-stock" not in client.get(listing).content


def test_lookup_photo_and_register_stock_require_separate_grants(client, shop, staff, configured_trial):
    member, other, worker = staff
    _, b, br, w, _, (v, _) = shop
    photo = image_for(b, v.product)
    command(shop, "opening", warehouse=w.pk, lines=[line(v, "10.125", 8)])
    command(shop, "opening", warehouse=other.pk, lines=[line(v, 50, 2)])
    login(client, worker)
    url = reverse("pos-items", args=[b.pk, br.pk])
    def lookup():
        response = client.get(url, {"barcode": v.barcode})
        assert "no-store" in response["Cache-Control"]
        return response.json()[0]
    assert "on_hand" not in lookup()
    reg = operate(*context(shop), "register", dict(warehouse=w.pk, name="Counter", prefix="TILL"))
    operate(*context(worker), "open", dict(register=reg.pk, opening="0"))
    data = lookup()
    assert Decimal(data["on_hand"]) == Decimal("10.125")
    assert "cost" not in data
    thumbnail = data["thumbnail"]
    response = client.get(thumbnail)
    assert response["Content-Type"] == "image/jpeg" and "no-store" in response["Cache-Control"]
    assert Image.open(BytesIO(response.content)).size == (240, 180)
    assert client.get(thumbnail.split("?")[0]).content == bytes(photo.jpeg)
    outsider = User.objects.create_user("foreign@example.invalid")
    tenant = open_business(outsider, "Other")
    assert client.get(reverse("catalogue-image", args=[tenant.pk, photo.pk]), {"size": "pos"}).status_code == 403
    member.role.grants = ["pos.sell"]
    member.role.save()
    assert not {"thumbnail", "on_hand"}.intersection(lookup())
    assert client.get(thumbnail).status_code == 403


def test_pos_only_subscription_omits_stock_and_photo(client, configured_trial):
    from apps.catalogue.models import Product, Unit
    from apps.subscriptions.models import Edition

    owner = User.objects.create_user("pos-only@example.invalid")
    limited = Edition.objects.create(package=configured_trial.package, revision=2,
                                     features=["pos"], trial_days=7)
    b = open_business(owner, "Limited", trial_edition=limited)
    branch = Branch.objects.create(business=b, name="Counter")
    warehouse = Warehouse.objects.create(business=b, branch=branch, name="Store")
    store = (owner, b, branch)
    unit = Unit.objects.create(business=b, name="Each", dimension="count")
    product = Product.objects.create(business=b, name="Sample", kind="simple", unit=unit)
    Variant.objects.create(business=b, product=product, sku="TEST", barcode="0123", retail=10)
    image = image_for(b, product)
    reg = operate(*context(store), "register", dict(warehouse=warehouse.pk, name="Main", prefix="MAIN"))
    operate(*context(store), "open", dict(register=reg.pk, opening="0"))
    login(client, store)
    row = client.get(reverse("pos-items", args=[b.pk, branch.pk])).json()[0]
    assert not {"thumbnail", "on_hand"}.intersection(row)
    assert client.get(reverse("catalogue-image", args=[b.pk, image.pk]), {"size": "pos"}).status_code == 403
