# UI-33.12 · WooCommerce local verification

Owner scope on 2026-12-26 is local only. There is no isolated WooCommerce store. Use the existing WooCommerceMock and disposable PostgreSQL. No new endpoint, network transport, credential, package, migration or feature switch. Keep provider simulation disabled in production.

Run `python scripts/check_postgres.py --woo` with PostgreSQL tools on PATH. Includes integration jobs, POS, warehouse access and maintenance tests. The [WooCommerce v3 REST reference](https://woocommerce.github.io/woocommerce-rest-api-docs/) informs the fixture fields. Enforcing a mapped child for a variable product is a SmartHisab intake rule.

## Local acceptance

- Publish two sizes with different prices and balances. Sell one unit of size 41 through POS. Refresh twice within one slot. Check that only one job runs, IDs stay stable and the mock and local snapshots agree for both sizes.
- Sign a registered order for size 42. Review the missing customer, map it and retry through the console. Replaying the signed body returns the same job. A conflicting status at the same time needs review. A later revision updates the same record.
- A mismatched parent or absent variation for a variable product must stop the whole order before saving. A simple guest order can use variation ID zero. Neither a second branch nor another tenant can reuse the first connection's mapping.
- Compare ERP stock balances and counts of inventory movements, documents and journal transfers before and after order intake. Order capture never fulfils the order. Reconcile published product and variation snapshots separately. The mock reconciler does not fetch orders from a store.

## Results

Baseline reproduced the missing variation defect (28 passed, one failed). After the guard and guest isolation test, 30 passed in 34.40s. The two stocks went from 3 and 5 to 2 and 5. Django system check clean, no migration drift. No live store calls.

## Remaining verification

33.1 needs separately authorized isolated hosting and a reviewed real transport. Verify product and variation writes by independently reading back identifiers, options, prices and stock after an ERP stock change. Record sanitized evidence of the source and destination values.

33.2 then needs actual signed deliveries from that store, a duplicate, customer and variation conflicts, revision ordering, retries, comparison against the source order and checks for duplicate ERP postings. Use synthetic customers only. Keep third-party delivery and real payments disabled. No provider or commercial approval.
