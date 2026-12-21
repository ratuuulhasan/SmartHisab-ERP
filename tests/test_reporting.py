import csv
from datetime import timedelta
from decimal import Decimal
from io import BytesIO, StringIO

import pytest
from django.core.files.uploadedfile import SimpleUploadedFile
from django.utils import timezone
from openpyxl import load_workbook

from apps.accounting.exports import spreadsheet_cell
from apps.authentication.models import User
from apps.catalogue.imports import HEADERS
from apps.catalogue.models import Variant
from apps.pos import services as pos
from apps.subscriptions.models import Account
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import Branch, BranchAccess, Membership, Role
from tests.test_accounting import book
from tests.test_corrections import approved, manager, step
from tests.test_pos import context, counter, sale
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def login(client,shop,user=None):
    client.force_login(user or shop[0])
    session = client.session
    session.update({"business":shop[1].pk,"branch":shop[2].pk})
    session.save()
    return f"/books/{shop[1].pk}/{shop[2].pk}/reports/"


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("revoke", [False, True])
@pytest.mark.parametrize("export", [False, True])
def test_ledger_snapshot_allows_concurrent_post_and_rechecks_access(client, shop, monkeypatch, revoke, export):
    from concurrent.futures import ThreadPoolExecutor
    from threading import Event
    from django.db import connections
    from apps.accounting import views

    base = login(client, shop) + "ledger/"
    path = base + "export/csv/" if export else "/api/v1" + base
    entered, resume = Event(), Event()
    original = views.results

    def delayed(*args, **kwargs):
        entered.set()
        assert resume.wait(15)
        return original(*args, **kwargs)

    def read():
        try:
            return client.get(path)
        finally:
            connections.close_all()

    with monkeypatch.context() as patch, ThreadPoolExecutor(max_workers=1) as pool:
        patch.setattr(views, "results", delayed)
        future = pool.submit(read)
        try:
            assert entered.wait(10)
            book(shop, "journal", debit="Bank", credit="Opening equity", amount=2)
            if revoke:
                Membership.objects.filter(user=shop[0], business=shop[1]).update(active=False)
        finally:
            resume.set()
        response = future.result(timeout=10)
    if revoke:
        assert response.status_code == 404
    elif export:
        assert response.status_code == 200
        assert b"Opening equity" not in response.content
        assert b"Opening equity" in client.get(path).content
    else:
        assert response.json()["count"] == 0
        assert client.get(path).json()["count"] == 1


def test_dashboard_reconciles_returns_dates_and_inventory(client,shop,counter,manager):
    shift,a,b = counter
    base = login(client,shop)
    po = command(shop,"order",warehouse=shop[3].pk,contact=shop[4].pk,lines=[line(b,2,6)])
    receipt = command(shop,"receive",source=po.pk,lines=[line(b,2)])
    invoice = pos.post(*context(shop),"sale",sale(shift,a))
    step(shop,"post",approved(shop,manager,"sale_return",[line(a,".5")],source=invoice.document_id,payout="bank"))
    step(shop,"post",approved(shop,manager,"purchase_return",[line(b,1)],source=receipt.pk,payout="bank"))
    page = client.get(base+"dashboard/")
    data = dict(page.context["tables"][0]["rows"])
    assert data["Net sales"]==5 and data["Net purchases"]==6
    assert page.context["tables"][1]["rows"]==[(timezone.localdate(),5,6)]
    assert data["Net profit"]==client.get(base+"profit/").context["tables"][0]["rows"][-1][-1]
    inventory = client.get(base+"inventory/").context["tables"][0]["rows"]
    assert data["Closing stock value"]==sum(row[-1] for row in inventory)
    before = timezone.localdate()-timedelta(days=1)
    assert client.get(base+"dashboard/",{"start":before,"end":before}).context["tables"][1]["rows"]==[]


@pytest.mark.django_db(transaction=True)
@pytest.mark.parametrize("revoke", ["warehouse", "export", "subscription"])
def test_recheck_spooled_download_before_release(client, shop, monkeypatch, revoke):
    from concurrent.futures import ThreadPoolExecutor
    from django.db import connections
    from apps.accounting import exports
    from apps.tenants.models import AccessEvent, WarehouseAccess

    _, business, branch, warehouse, *_ = shop
    user = User.objects.create_user("exporter@example.invalid")
    role = Role.objects.create(business=business, name="Export", grants=["books.view", "books.export"])
    member = Membership.objects.create(business=business, user=user, role=role)
    assignment = BranchAccess.objects.create(business=business, branch=branch, membership=member)
    assign_existing(assignment)
    base = login(client, shop, user)
    command(shop, "opening", warehouse=warehouse.pk, lines=[line(shop[5][0], 1, 5)])
    download = exports.download
    files = []

    def change_access():
        try:
            if revoke == "warehouse":
                WarehouseAccess.objects.filter(assignment=assignment, warehouse=warehouse).delete()
            elif revoke == "export":
                Role.objects.filter(pk=role.pk).update(grants=["books.view"])
            else:
                Account.objects.filter(business=business).update(cancelled=True)
        finally:
            connections.close_all()

    def intercept(*args):
        response = download(*args)
        files.append(response.file_to_stream)
        with ThreadPoolExecutor(max_workers=1) as pool:
            pool.submit(change_access).result(timeout=10)
        return response

    monkeypatch.setattr(exports, "BUFFER_LIMIT", 16)
    monkeypatch.setattr(exports, "download", intercept)
    assert client.get(base+"inventory/export/csv/").status_code == 403
    assert len(files) == 1 and files[0].closed
    assert not AccessEvent.objects.filter(actor=user, action="export.inventory.csv").exists()


def test_spooled_inventory_and_downloads_preserve_full_rows(client, shop, monkeypatch):
    import json
    from apps.accounting import exports

    base = login(client, shop) + "inventory/"
    command(shop, "opening", warehouse=shop[3].pk, lines=[line(v, 2, 3) for v in shop[5]])
    url = "/api/v1" + base
    expected = client.get(url, {"page":1}).json()["tables"]
    monkeypatch.setattr(exports, "BUFFER_LIMIT", 16)

    def streamed(path):
        response = client.get(path)
        assert response.streaming and "private" in response["Cache-Control"]
        assert "no-store" in response["Cache-Control"]
        return b"".join(response.streaming_content)

    assert json.loads(streamed(url)) == {"currency":"BDT", "tables":expected}
    csv_rows = list(csv.reader(StringIO(streamed(base+"export/csv/").decode("utf-8-sig"))))
    assert csv_rows[-2:] == expected[0]["rows"]
    wb = load_workbook(BytesIO(streamed(base+"export/xlsx/")), read_only=True)
    assert [row[1] for row in list(wb.active.values)[-2:]] == ["A", "B"]
    wb.close()


def test_export_scope_formats_and_inert_cells(client,shop):
    base = login(client,shop)
    reason = "=SUM(1,2)"
    book(shop,"journal",debit="Bank",credit="Opening equity",amount=10,reason=reason)
    dl = base+"ledger/export/"
    raw = client.get(dl+"csv/").content.decode("utf-8-sig")
    assert "'"+reason in list(csv.reader(StringIO(raw)))[-1]
    response = client.get(dl+"xlsx/")
    wb = load_workbook(BytesIO(response.content),read_only=True)
    row = list(wb.active.rows)[-1]
    assert any(c.value=="'"+reason and c.data_type=="s" for c in row)
    assert any(c.value==10 and c.data_type=="n" for c in row)
    assert spreadsheet_cell(Decimal("-2.50"))==Decimal("-2.50")
    assert spreadsheet_cell("\t +1").startswith("'")
    assert client.get(dl+"pdf/").content.startswith(b"%PDF-")
    assert client.get(dl+"print/").status_code==200
    reader = User.objects.create_user("report-reader@example.invalid")
    role = Role.objects.create(business=shop[1],name="Read only",grants=["books.view"])
    member = Membership.objects.create(business=shop[1],user=reader,role=role)
    assign_existing(BranchAccess.objects.create(business=shop[1],branch=shop[2],membership=member))
    login(client,shop,reader)
    assert b'class="export"' not in client.get(base+"ledger/").content
    assert client.get(base+"ledger/").status_code==200
    for fmt in ("csv","xlsx","pdf","print"):
        assert client.get(dl+fmt+"/").status_code==403
    role.grants.append("books.export")
    role.save()
    hidden = Branch.objects.create(business=shop[1],name="Private")
    assert client.get(dl+"csv/",{"selected_branch":hidden.pk}).status_code==400
    assert client.get(dl+"csv/",{"all_branches":"on"}).status_code==403
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    assert client.get(dl+"csv/").status_code==403


def test_pagination_full_export_and_language(client,shop):
    base = login(client,shop)
    for n in range(26):
        book(shop,"journal",debit="Bank",credit="Opening equity",amount=1,reason=f"Batch {n}")
    assert len(client.get(base+"ledger/").context["tables"][0]["page"])==25
    assert len(client.get(base+"ledger/?page_0=2").context["tables"][0]["page"])==1
    assert client.get(base+"ledger/export/csv/?page_0=2").content.count(b"Batch ")==26
    client.post("/language/setlang/",{"language":"bn","next":base+"dashboard/"})
    page = client.get(base+"dashboard/")
    assert 'lang="bn"' in page.content.decode() and "নিট বিক্রয়" in page.content.decode()
    assert client.get(base+"dashboard/export/pdf/").content.startswith(b"%PDF-")


def test_import_review_revalidation_and_replay(client,shop):
    login(client,shop)
    path = f"/catalogue/{shop[1].pk}/import/"
    def stage(*skus):
        buf = StringIO()
        writer = csv.writer(buf)
        writer.writerow(HEADERS)
        for sku in skus:
            writer.writerow(["Shoes","simple","Each","","",sku,sku,"20","0","",""])
        res = client.post(path,{"file":SimpleUploadedFile("items.csv",buf.getvalue().encode())})
        return res.context["batch"]
    batch = stage("001")
    assert batch.state=="ready" and not Variant.objects.filter(sku="001").exists()
    conflicting = stage("002","001")
    for _ in range(2):
        assert client.post(path,{"batch":batch.pk}).status_code==200
    assert Variant.objects.filter(business=shop[1],sku="001").count()==1
    assert client.post(path,{"batch":conflicting.pk}).status_code==200
    conflicting.refresh_from_db()
    assert conflicting.state=="invalid" and conflicting.errors[0][0]==3
    assert not Variant.objects.filter(sku="002").exists()
    alternate = Branch.objects.create(business=shop[1],name="Second shop")
    session = client.session
    session["branch"] = alternate.pk
    session.save()
    assert client.post(path,{"batch":batch.pk}).status_code==404


@pytest.mark.parametrize("read,export",[(True,False),(False,True)])
def test_expired_report_export_policy(client,read,export):
    from tests.test_subscriptions import make_shop, set_end
    _,user,business,_ = make_shop(expired_read=read,expired_export=export)
    branch = Branch.objects.create(business=business,name="Outlet")
    base = login(client,(user,business,branch))
    set_end(business,timezone.now()-timedelta(days=4))
    assert client.get(base+"dashboard/").status_code==(200 if read else 403)
    assert client.get(base+"dashboard/export/csv/").status_code==(200 if export else 403)


def test_report_controls_and_totals(client, shop):
    from apps.accounting.reports import REPORTS
    from apps.accounting.templatetags.report_ui import taka
    from django.utils.translation import override

    base = login(client, shop)
    today = timezone.localdate()
    start = today - timedelta(days=6)
    params = dict(selected_branch=shop[2].pk, start=start, end=today)
    for kind in REPORTS:
        response = client.get(base + kind + "/", params)
        assert response.status_code == 200, kind
        assert b"report-guide-title" in response.content and not response.context["filters"].errors
    html = client.get(base + "ledger/", dict(params, page_0=3, account="Cash")).content.decode()
    scope = f"selected_branch={shop[2].pk}&amp;start={start}&amp;end={today}"
    assert f'profit/?{scope}"' in html
    assert f'ledger/export/csv/?{scope}&amp;account=Cash"' in html
    assert 'aria-current="true">7 days' in html
    invalid = client.get(base + "profit/", dict(params, end=start - timedelta(days=1)))
    assert b'role="alert"' in invalid.content and b'class="export"' not in invalid.content
    assert taka(Decimal("-1234567.89")) == "−12,34,567.89"
    with override("bn"):
        assert taka(Decimal("123456.70")) == "১,২৩,৪৫৬.৭০"
