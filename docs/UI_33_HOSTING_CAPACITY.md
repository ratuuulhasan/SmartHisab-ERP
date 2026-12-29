# UI-33.31 · Local cPanel package and capacity check

30 December 2026 · Local Windows environment · Python 3.13.17, Django 5.2.20, psycopg 3.3.9, PostgreSQL 19.0. Installed dependency consistency passed. No new dependencies, migrations, runtime data or live provider calls.

**F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY.** No approved staging account, operational budget or real host measurement. A local rehearsal cannot establish an Apache/Passenger install, certificate issuance or customer capacity.

## Workload and results

At 2de7ba2, before changing staging tools, ran `python scripts/check_postgres.py --performance` using a disposable loopback database. No simultaneous benchmark or test suite. One synthetic shop, 50 additional products, 75 prior sales and separate authenticated staff sessions. Each session sent one request per route in synchronized waves. Ten slots cap simultaneous in-process Django requests. Timings include queue waits and connection cleanup. These are reads and pricing previews, not simultaneous sale commits. No network, TLS handshakes, proxy, browser rendering or hosting quotas in these timings.

|Sessions|Requests|HTTP errors|Median ms|p95 ms|Requests/s|Mean SQL/request|CPU seconds|Peak process MiB|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|10|50|0|706.1|845.1|12.31|15.8|5.55|147|
|50|250|0|2510.9|4319.6|11.83|15.8|30.42|147|
|100|500|0|4067.2|7285|13.45|15.8|56.23|147|

|Route|10 p95 ms|50 p95 ms|100 p95 ms|100 mean SQL/request|
|---|---:|---:|---:|---:|
|lookup|852|4356.4|7241.4|11|
|preview|612.1|4193.6|6768.6|12|
|dashboard|836.2|4325.2|7294.4|21|
|ledger|858.3|4310.2|7304.6|18|
|inventory|772.3|4301.2|7367.9|17|

800 requests, zero non-200 responses. One performance test passed in 107.96 seconds. Memory is the Windows test process high-water mark, excluding PostgreSQL and other processes. Throughput stayed near 12–13 requests per second while high-percentile latency grew from under a second to over seven seconds. Inventory had the longest p95 at 100 clients. Dashboard had the highest average SQL count. Do not infer a guaranteed shop count or speed improvement from a single run.

Before any hosted load, agree acceptable p95, throughput, error, memory and connection limits. Obtain an authorized isolated host and a test window. Reproduce real branch/warehouse grants and concurrent checkout, receipt rendering, long inventory and report exports. Observe Passenger queue time, database locks, worker restarts and throttling separately. Record a stop condition and abort on host pressure. [Prior API profiling](UI_33_API_REVIEW.md) still applies.

## Deployment package

Source d75cce167e1143b0d1ed48b7b2796d3bea612681 includes the current public navigation script and POS receipt template/styles. The older 69128a6c93a7 package predates these changes. `scripts/check_staging.py` now compares the dedicated collected directory against Django static finders and first-match source files rather than five examples. Collect to a fresh isolated destination per release. Keep the directory free of unrelated files, symlinks and junctions. If comparison fails, inspect the deployment configuration and rebuild to a new directory. Never clear a shared folder. The check reads files locally and cannot confirm an external static alias or cache.

Follow [the extracted-tree instructions](PHASE_22_9_STAGING.md) using the current digest. Run `python scripts/package_staging.py` on the committed source. Keep the ZIP and checksum local. The first auxiliary source comparison stopped on Git workspace ownership detection. Use the same per-command safe directory for this repository as the packager. No global Git trust changes.

### Extracted-tree evidence

- Local file `SmartHisab-ERP-staging-a984dc052121.zip`, 419 verified members. Recomputed SHA-256 `a984dc0521211302e2056d513c65e42b38fd69c770bdf801be74db3fe4b79dd5` matched the generated sidecar. Checked the committed website script, receipt CSS and template and staging checker against extracted files with normalized line endings.
- The extracted tree passed `scripts.rehearse_staging.rehearse` using disposable, separate migrator and runtime roles. All 52 collected assets matched. Separate temporary copies with a same-size changed theme script, a missing script and an extra file each failed verification as expected.
- PostgreSQL negotiated TLS 1.3 and rejected a mismatched certificate hostname. Verified migration history, index validity, runtime privileges and a rolled-back session write. The in-process application imported Passenger WSGI, redirected HTTP, emitted HSTS and protected anonymous app and operator entry points with redirects, no-store and noindex.
- Ten cron commands ran under the restricted role with empty queues. The monitoring heartbeat persisted. Negative checks rejected wrong hosts, mail sink, database, open enrollment, provider credentials, private path placement and excessive privileges. No live mail, real queue timing or external alerts were verified.
- Django deployment checks reported **security.W005** and **security.W021**. Subdomain HSTS and preload are off. The domain owner must review full subdomain HTTPS coverage and preload commitments before changing the policy. No warnings suppressed. Database TLS and in-process responses do not prove public HTTPS.

### Upgrade and rollback

`python scripts/check_postgres.py --deployment-review` passed 30 tests in 35.19 s. No model migration drift. Upgrade checks retained historical inventory, postings, warehouse assignments and receipt permissions. A local PostgreSQL restore passed eight legacy job invocations, a private JPEG hash comparison and invoice, stock and dashboard checks. Prior UI-33.21 code could read the restored invoice and inventory. Production logging redaction, startup, invalid configuration and redirect checks passed with the two deployment warnings above.

This demonstrates a limited compatibility read, not a full host rollback. Before deployment obtain a dedicated host, written approval and recovery objectives. Follow the [cPanel checklist](CPANEL_DEPLOYMENT.md) and [staging procedure](PHASE_22_9_STAGING.md). Retain the prior compatible application and assets. Stop traffic and cron on failure, preserve evidence, restore the compatible build and validate it. For incompatible schemas rehearse coordinated database and media recovery in isolation and reconcile later writes before an approved cutover. No destructive commands or live changes were performed.
