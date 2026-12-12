"""Reconcile the historical upgrade fixture and profile reads on the disposable restore."""
from concurrent.futures import ThreadPoolExecutor
from statistics import median
from time import perf_counter

from django.db import connection, connections
from django.db.models import Sum
from django.test.utils import CaptureQueriesContext

from apps.catalogue.models import Variant
from apps.pos.models import Receipt
from apps.tenants.context import resolve
from apps.trading.models import Balance, Movement


def verify():
    if connection.settings_dict["NAME"] != "phase_restore" or connection.settings_dict["HOST"] != "127.0.0.1":
        raise RuntimeError("Requires the isolated restore fixture")
    from apps.accounting.reports import report
    receipt = Receipt.objects.select_related("document__actor").get(number="PRIOR-1")
    doc = receipt.document
    ctx = resolve(doc.actor, {"business": doc.business_id, "branch": doc.branch_id})
    balance = Balance.objects.get(variant__sku="UPGRADE")
    movements = Movement.objects.filter(warehouse=balance.warehouse, variant=balance.variant)
    assert movements.aggregate(q=Sum("qty"), v=Sum("value")) == {"q": balance.qty, "v": balance.value}
    assert (balance.qty, balance.value) == (2, 8)
    with CaptureQueriesContext(connection) as queries:
        totals = dict(report(ctx, "dashboard", doc.date, doc.date)[0]["rows"])
    assert totals == {"Net sales":25, "Net purchases":0, "Net profit":21, "Closing stock value":8}
    print("PASS restored inventory and dashboard", totals, "queries", len(queries))
    seed = balance.variant
    Variant.objects.bulk_create([
        Variant(business_id=seed.business_id, product_id=seed.product_id, sku=f"LOAD-{i}",
                barcode=f"LOAD-{i}", combination=str(i), retail=1) for i in range(5000)])
    with connection.cursor() as cursor:
        cursor.execute("ANALYZE catalogue_variant")

    def lookup(i):
        return Variant.objects.filter(business_id=doc.business_id, barcode__iexact=f"LOAD-{i}").values_list("sku", flat=True)

    print("PROFILE", lookup(42).explain(analyze=True, buffers=True).replace("\n", " "))

    def sample(offset):
        try:
            times = []
            for i in range(offset, 400, 4):
                start = perf_counter()
                assert lookup(i).get() == f"LOAD-{i}"
                times.append((perf_counter() - start) * 1000)
            return times
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=4) as pool:
        samples = sorted(t for group in pool.map(sample, range(4)) for t in group)
    print(f"PROFILE 400 scoped reads, four workers, median {median(samples):.2f} ms, p95 {samples[379]:.2f} ms")
