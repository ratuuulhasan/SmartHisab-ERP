"""Opt-in loopback PostgreSQL benchmark. No network requests or configurable targets."""
import ctypes
import json
import math
import os
import statistics
import time
from concurrent.futures import ThreadPoolExecutor
from threading import Barrier, BoundedSemaphore

import pytest
from django.db import connection, connections
from django.test import Client

from apps.authentication.models import User
from apps.catalogue.models import Product, Variant
from apps.pos.services import post
from tests.warehouse_fixtures import assign_existing
from apps.tenants.models import Role, Membership, BranchAccess
from tests.test_industry import till
from tests.test_pos import context, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop


def peak_mib():
    if os.name == "nt":
        # PROCESS_MEMORY_COUNTERS starts with two DWORDs followed by eight SIZE_Ts.
        class Memory(ctypes.Structure):
            _fields_ = [("size", ctypes.c_uint32), ("faults", ctypes.c_uint32),
                        ("peak", ctypes.c_size_t), ("remaining", ctypes.c_size_t * 7)]
        info = Memory()
        info.size = ctypes.sizeof(info)
        if ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(-1), ctypes.byref(info), info.size):
            return round(info.peak / 2**20, 1)
    return None


def summarize(rows):
    latencies = sorted(r[1] for r in rows)
    return dict(n=len(rows), errors=sum(r[2] != 200 for r in rows),
                median_ms=round(statistics.median(latencies),1),
                p95_ms=round(latencies[math.ceil(.95*len(rows))-1],1),
                sql_per_request=round(statistics.mean(r[3] for r in rows),1))


@pytest.mark.django_db(transaction=True)
def test_local_capacity(shop):
    cfg = connection.settings_dict
    assert connection.vendor == "postgresql" and cfg["HOST"] == "127.0.0.1"
    assert cfg["NAME"] == "test_phase_one"
    owner, business, branch, warehouse, customer, _ = shop
    shift, item = till(shop), shop[5][0]
    item.retail = 10
    item.save(update_fields=["retail"])
    lines = [line(item,200,4)]
    for i in range(50):
        product = Product.objects.create(business=business,unit=item.product.unit,name=f"Boot {i}",kind="simple")
        v = Variant.objects.create(business=business,product=product,sku=f"S{i}",barcode=f"C{i}",retail=10)
        lines.append(line(v,5,4))
    command(shop,"opening",warehouse=warehouse.pk,lines=lines)
    for _ in range(75):
        post(*context(shop),"sale",sale(shift,item,customer=customer.pk))
    role = Role.objects.create(business=business,name="Sales and reports",grants=["pos.sell","books.view"])
    users = []
    for i in range(100):
        u = User.objects.create_user(f"staff{i}@example.invalid")
        m = Membership.objects.create(business=business,user=u,role=role)
        assign_existing(BranchAccess.objects.create(business=business,membership=m,branch=branch))
        client = Client()
        login(client,shop,u)
        users.append(client)
    root = f"{business.pk}/{branch.pk}/"
    api = "/api/v1/pos/"+root
    books = "/api/v1/books/"+root+"reports/"
    paths = {"lookup":api+"items/?q=Boot","preview":api+"preview/",
             "dashboard":"/books/"+root+"reports/dashboard/",
             "ledger":books+"ledger/?page=2","inventory":books+"inventory/?page=2"}
    payload = {"lines":[line(item,1)],"customer":customer.pk}
    slots = BoundedSemaphore(10)

    def request(client, name):
        count = 0
        def observe(execute, sql, params, many, context):
            nonlocal count
            count += 1
            return execute(sql, params, many, context)
        start = time.perf_counter()
        with slots:
            try:
                with connection.execute_wrapper(observe):
                    response = (client.post(paths[name],payload,content_type="application/json")
                                if name=="preview" else client.get(paths[name]))
            finally:
                # Django's test client may retain one connection per waiting user.
                # Match the production CONN_MAX_AGE=0 boundary before admitting another request.
                connections.close_all()
        return name,(time.perf_counter()-start)*1000,response.status_code,count

    for name in paths:
        result = request(users[0],name)
        assert result[2] == 200,result
    waves = (10, 10, 10) if os.environ.get("PERF_REPEAT_TEN") == "1" else (10, 50, 100)
    for n in waves:
        barrier = Barrier(n,timeout=120)
        def worker(index):
            try:
                rows = []
                for j in range(len(paths)):
                    barrier.wait()
                    rows.append(request(users[index],list(paths)[(index+j)%len(paths)]))
                return rows
            except Exception:
                barrier.abort()
                raise
            finally:
                connections.close_all()
        cpu, start = time.process_time(), time.perf_counter()
        with ThreadPoolExecutor(max_workers=n) as pool:
            rows = [r for group in pool.map(worker, range(n)) for r in group]
        elapsed = time.perf_counter()-start
        summary = dict(users=n,seconds=round(elapsed,2),rps=round(len(rows)/elapsed,2),
                       cpu_s=round(time.process_time()-cpu,2),peak_mib=peak_mib(),**summarize(rows))
        summary["routes"] = {p:summarize([r for r in rows if r[0]==p]) for p in paths}
        print("LOAD",json.dumps(summary),flush=True)
        assert not summary["errors"]


@pytest.mark.django_db(transaction=True)
def test_hot_paths(shop, client, monkeypatch):
    from decimal import Decimal
    import tracemalloc
    from threading import Event
    from django.test.utils import CaptureQueriesContext
    from apps.accounting import views, exports
    from tests.test_accounting import book

    assert connection.settings_dict["HOST"] == "127.0.0.1" and connection.settings_dict["NAME"] == "test_phase_one"
    _, business, branch, _, contact, variants = shop
    base = login(client, shop)
    url = f"/api/v1/pos/{business.pk}/{branch.pk}/preview/"
    items = [Variant.objects.create(business=business, product=Product.objects.create(
             business=business, unit=variants[0].product.unit, name=f"Test {i}", kind="simple"),
             sku=f"T{i}", barcode=f"X{i}", retail=10) for i in range(40)]
    for size in (1, 40):
        times = []
        for _ in range(6):
            payload = {"customer": contact.pk, "lines": [line(v, 1+i%4) for i,v in enumerate(items[:size])]}
            with CaptureQueriesContext(connection) as capture:
                start = time.perf_counter()
                response = client.post(url, payload, content_type="application/json")
                elapsed = time.perf_counter()-start
            assert response.status_code == 200 and Decimal(response.json()["total"]) == (10 if size==1 else 1000)
            times.append(elapsed*1000)
        print("CART", size, len(capture), round(statistics.median(times[1:]),2), flush=True)

    entered, resume = Event(), Event()
    original = views.results
    def delayed(*args, **kwargs):
        entered.set()
        assert resume.wait(15)
        return original(*args, **kwargs)
    def download():
        try:
            return client.get(base + "ledger/export/csv/")
        finally:
            connections.close_all()
    with monkeypatch.context() as patch, ThreadPoolExecutor(max_workers=1) as pool:
        patch.setattr(views, "results", delayed)
        future = pool.submit(download)
        assert entered.wait(10)
        from threading import Timer
        timer = Timer(1, resume.set)
        timer.start()
        start = time.perf_counter()
        try:
            book(shop, "journal", debit="Bank", credit="Opening equity", amount=2)
            print("POST_MS", round((time.perf_counter()-start)*1000,2), flush=True)
        finally:
            timer.join()
        assert future.result(timeout=10).status_code == 200

    tracemalloc.start()
    try:
        tables = [{"title":"Ledger","headings":["Reason","ID"],"rows":(("x"*150, i) for i in range(30000))}]
        response = exports.download("csv","ledger","Ledger",[],tables)
        length = sum(map(len,response.streaming_content)) if response.streaming else len(response.content)
        response.close()
        print("CSV_BYTES_PEAK", length, tracemalloc.get_traced_memory()[1], flush=True)
    finally:
        tracemalloc.stop()


@pytest.mark.django_db(transaction=True)
def test_inventory_formats(shop, client):
    """Local, synthetic request profiling. Validate bodies outside the measured interval."""
    import csv
    import tracemalloc
    from io import BytesIO, StringIO

    from openpyxl import load_workbook
    from tests.test_api_review import inventory_rows

    assert connection.vendor == "postgresql" and connection.settings_dict["HOST"] == "127.0.0.1"
    assert connection.settings_dict["NAME"] == "test_phase_one"
    base = login(client, shop) + "inventory/"
    api = "/api/v1" + base
    names = inventory_rows(shop, 0, 31)
    assert client.get(api, {"page": 1}).status_code == 200

    def measure(label, url):
        count = 0

        def observe(execute, sql, params, many, context):
            nonlocal count
            count += 1
            return execute(sql, params, many, context)

        tracemalloc.start()
        try:
            start = time.perf_counter()
            with connection.execute_wrapper(observe):
                response = client.get(url)
                assert response.status_code == 200
                assert {"private", "no-store"} <= set(response["Cache-Control"].split(", "))
                body = b"".join(response.streaming_content) if response.streaming else response.content
            ms = round((time.perf_counter() - start) * 1000, 1)
            peak = tracemalloc.get_traced_memory()[1]
        finally:
            tracemalloc.stop()
        print("FORMAT", label, len(names), count, ms, peak, len(body), response.streaming, flush=True)
        return body, count

    _, small = measure("page", api + "?page=1")
    names.extend(inventory_rows(shop, 31, 1000))
    page, large = measure("page", api + "?page=40")
    assert large <= small + 1
    assert [r[1] for r in json.loads(page)["tables"][0]["rows"]] == names[-25:]
    legacy, _ = measure("legacy", api)
    rows = json.loads(legacy)["tables"][0]["rows"]
    assert [r[1] for r in rows] == names
    for fmt in ("csv", "xlsx", "print", "pdf"):
        body, _ = measure(fmt, base + f"export/{fmt}/")
        if fmt == "csv":
            assert list(csv.reader(StringIO(body.decode("utf-8-sig"))))[5:] == rows
        elif fmt == "xlsx":
            workbook = load_workbook(BytesIO(body), read_only=True)
            try:
                assert [r[1] for r in list(workbook.active.values)[5:]] == names
            finally:
                workbook.close()
        elif fmt == "print":
            assert body.count(b"ITEM-") == 2 * len(names)
        else:
            assert body.startswith(b"%PDF-") and body.rstrip().endswith(b"%%EOF")
