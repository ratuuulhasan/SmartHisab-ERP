"""F11 report API pagination, session scope and pre-delivery rechecks."""
from concurrent.futures import ThreadPoolExecutor

import pytest
from django.db import connections

from apps.accounting import exports
from apps.catalogue.models import Product, Variant
from apps.subscriptions.models import Account
from apps.tenants.models import Role, WarehouseAccess
from tests.test_reporting import login
from tests.test_trading import command, line, shop
from tests.test_warehouse_access import staff


def inventory_rows(shop, start, stop):
    business, warehouse = shop[1], shop[3]
    unit = shop[5][0].product.unit
    names = [f"ITEM-{i:05d}" for i in range(start, stop)]
    products = Product.objects.bulk_create([
        Product(business=business, unit=unit, name=name, kind="simple") for name in names])
    variants = Variant.objects.bulk_create([
        Variant(business=business, product=p, sku=p.name, barcode=p.name, retail=10) for p in products])
    for i in range(0, len(variants), 100):
        command(shop, "opening", warehouse=warehouse.pk, lines=[line(v, 2, 3) for v in variants[i:i+100]])
    return names


@pytest.mark.django_db
def test_partial_access_pagination_and_revocation(client, shop, staff):
    member, hidden, worker = staff
    names = inventory_rows(shop, 0, 31)
    command(shop, "opening", warehouse=hidden.pk, lines=[line(shop[5][0], 1, 8)])
    url = f"/api/v1/books/{shop[1].pk}/{shop[2].pk}/reports/inventory/"
    assert client.get(url).status_code == 403
    login(client, worker)
    pages = []
    for number, length in [(1, 25), (2, 6)]:
        response = client.get(url, {"page": number})
        assert response.status_code == 200
        assert {"private", "no-store"} <= set(response["Cache-Control"].split(", "))
        data = response.json()
        assert data["page_size"] == 25 and data["count"] == 31
        assert data["next"] == (2 if number == 1 else None)
        assert data["previous"] == (1 if number == 2 else None)
        rows = data["tables"][0]["rows"]
        assert len(rows) == length
        pages.extend(rows)
    assert [row[1] for row in pages] == names
    assert client.get(url).json()["tables"][0]["rows"] == pages
    for value in ("0", "-1", "2.5", "9999999999"):
        assert client.get(url, {"page": value}).status_code == 400
    assert client.get(url, {"page": 3}).status_code == 404
    Role.objects.filter(pk=member.role_id).update(grants=[])
    for query in ({}, {"page": 2}):
        assert client.get(url, query).status_code == 403


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("loss", ["role", "warehouse", "subscription"])
def test_inventory_revoked_before_delivery(client, shop, staff, monkeypatch, loss):
    member, _, worker = staff
    inventory_rows(shop, 0, 2)
    url = "/api/v1" + login(client, worker) + "inventory/"
    original = exports.buffered_response
    streams = []

    def revoke():
        try:
            if loss == "role":
                return Role.objects.filter(pk=member.role_id).update(grants=[])
            if loss == "warehouse":
                return WarehouseAccess.objects.filter(assignment__membership=member).delete()[0]
            return Account.objects.filter(business=shop[1]).update(cancelled=True)
        finally:
            connections.close_all()

    def after_snapshot(*args):
        response = original(*args)
        streams.append(response.file_to_stream)
        with ThreadPoolExecutor(max_workers=1) as pool:
            assert pool.submit(revoke).result(timeout=10) == 1
        return response

    monkeypatch.setattr(exports, "BUFFER_LIMIT", 1)
    monkeypatch.setattr(exports, "buffered_response", after_snapshot)
    response = client.get(url)
    assert response.status_code == 403 and b"ITEM-" not in response.content
    assert len(streams) == 1 and streams[0].closed


def test_pdf_draws_short_values_once_and_keeps_complex_paragraphs(monkeypatch):
    from reportlab.pdfgen.canvas import Canvas
    from apps.accounting import exports

    drawn, paragraphs = [], []
    draw = Canvas.drawString
    paragraph = exports.Paragraph

    def record(canvas, x, y, text, *args, **kwargs):
        drawn.append(text)
        return draw(canvas, x, y, text, *args, **kwargs)

    def shaped(text, *args, **kwargs):
        paragraphs.append(text)
        return paragraph(text, *args, **kwargs)

    monkeypatch.setattr(Canvas, "drawString", record)
    monkeypatch.setattr(exports, "Paragraph", shaped)
    identifiers = [f"SKU-{i:05d}" for i in range(100)]
    rows = [(sku, "পণ্য <A> & B", "-3.25") for sku in identifiers]
    rows.append(("W" * 60, "Two words", "0.00"))
    result = exports.download("pdf", "inventory", "Stock", ["BDT"], [
        {"title": "Stock", "headings": ["SKU", "Item", "Value"], "rows": rows}])
    assert result.content.startswith(b"%PDF-")
    assert [text for text in drawn if text.startswith("SKU-")] == identifiers
    assert drawn.count("-3.25") == 100 and "0.00" in drawn
    assert "W" * 60 in paragraphs and "Two words" in paragraphs
    assert sum("BooksBangla" in text and "&lt;A&gt; &amp; B" in text for text in paragraphs) == 100
