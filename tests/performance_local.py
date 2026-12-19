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
    for n in (10,50,100):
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
