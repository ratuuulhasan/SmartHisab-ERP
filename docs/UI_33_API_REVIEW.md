# UI-33.21 · Local API and large report evidence · 27–28 December 2026

F11 remains open. Source baseline a4d98a5. Use the commit containing this file to repeat the tests. No remote traffic or live accounts. Synthetic Django clients, isolated test_phase_one on loopback PostgreSQL. No browser, proxy, TLS, Passenger or merchant operations in these numbers.

## Reproduce

Use the existing development environment with the PostgreSQL command tools on PATH. Run sequentially. The runner clears libpq host address, service and options overrides for these tests and provisions a disposable cluster for each command.

```text
python scripts/check_postgres.py --performance
python scripts/check_postgres.py --api-review
```

## Local load sample

The existing tests/performance_local.py harness signs in 100 distinct synthetic staff accounts, warms five routes and runs barrier-synchronized waves. Each user makes one request per route. Ten slots admit work, so wall times include waiting. Connections close after each request. This is a read and cart preview mix, not 100 simultaneous sales or database connections. Client CPU is process time. Peak working set is cumulative for the Python process, excluding the database server. No capacity threshold approved.

|Sessions|Requests|Non-200|Median ms|p95 ms|SQL/request|Req/s|CPU s|Peak MiB|
|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|10|50|0|653.3|853.9|15.8|13.22|5.08|149.4|
|50|250|0|2658.3|5388.8|15.8|11.05|29.31|149.4|
|100|500|0|4319.9|7816.1|15.8|12.46|58.72|149.4|

|Route|10 p95 ms|50 p95 ms|100 p95 ms|100 SQL/request|
|---|---:|---:|---:|---:|
|lookup|901|5549.4|7646.3|11|
|preview|734.7|4683.6|8081.7|12|
|dashboard|842.3|5700.7|7884.2|21|
|ledger|853.9|5088.9|7794.3|18|
|inventory|807.5|5404.7|7734.5|17|

All 800 measured requests returned HTTP 200. The slowest wave had a 7.82 s p95. A successful response can still make a cashier wait. Do not infer an improvement from a single sample against historical builds. See [prior measurements](PERFORMANCE_REPORT.md).

## What clients should do

Use a signed-in Django session and CSRF for state changes. Browser sessions use DRF SessionAuthentication. No independent third-party credential lifecycle is certified. For inventory start with GET /api/v1/books/{business}/{branch}/reports/inventory/?page=1 and follow next until null. Each page contains at most 25 rows. The inventory path without page retains the full scoped v1 response for existing readers. This is a read route, separate from file export permission. Ledger defaults to the first page. Pages are separate snapshots, so they do not guarantee a frozen dataset during concurrent edits.

Export via the authorized report download when a complete file is needed. Prefer CSV for large tables. Downloads can include private records. Keep them out of shared folders and logs. Expired or revoked access must not be retried using another identity.

## API and report results

The load simulation passed in 96.56 s. Initial API review 51 passed in 108.63 s. Final API review with added multipage PDF coverage 52 passed in 85.82 s. Suites overlap. Django check reported no issues and makemigrations --check --dry-run found no drift.

- tests/test_api_review.py confirms partial warehouse visibility, 31 visible rows split into 25 and 6 in SKU order, invalid and out-of-range page handling, anonymous denial and revocation in the same session. A separate connection removed the role grants, removed warehouse access or cancelled the subscription after a full legacy response was prepared. All three requests returned 403 and closed the temporary file before delivery.
- Ledger likewise split 25/6 with private, no-store and no business row locks in the measured HTML read. Existing tests cover CSRF, API route contracts, warehouse boundaries, scoped POS and download rechecks. These results cover selected workflows, not every endpoint or a staging proxy.
- Final POS preview took 12 SQL statements at both one and 40 lines. Median after warmup was 20.11 and 26.56 ms respectively. A journal post completed in 46.04 ms during a one-second export pause. The 30,000-row CSV writer produced 4,728,924 bytes with 670,251 peak traced Python bytes.

## Format measurements

Each sample includes one Django test client request and body consumption under tracemalloc. Body assertions run afterwards. Timings include instrumentation overhead. Peak is traced Python allocation, not server RSS. The API suite uses 1,000 synthetic stock items with simple ASCII names, two units each. No simultaneous load waves during format tests.

|Request|SQL after|Before ms|After ms|Before peak bytes|After peak bytes|After body bytes|
|---|---:|---:|---:|---:|---:|---:|
|31 items, first page|15|87.3|75.4|98920|98727|1540|
|1,000 items, page 40|15|95.5|81.9|103546|105063|1544|
|Legacy full inventory|14|364.5|308.0|315497|314540|54130|
|CSV|16|320.8|406.6|434720|435065|43118|
|Excel|16|1302.5|1059.9|480491|480077|25503|
|HTML print|17|598.5|672.8|1075054|1088802|99700|
|PDF|16|18197.2|3456.7|16275311|2603122|85402|

Only PDF rendering changed. Short fitting ASCII tokens use direct text with the same typeface and leading. Long, mixed, escaped and Bangla text retain the paragraph path. Measured PDF time fell 81.0% and peak traced allocations fell 84.0% on this fixture. Other timing differences are single-run variation, including slower CSV and print samples. The 1,000-row probe checks PDF framing. A separate mixed-language test checks 100 ordered SKU draws, negative numbers, escaping, Bengali font selection and wide cell fallback. No visual or physical print acceptance. Real Bangla-heavy reports may see smaller gains.

## Outstanding decisions

Keep F11 open. Agree p95, throughput, worker and memory budgets. Check authorized host spool capacity, large mixed-language reports, real proxy caching, simultaneous posts and checkouts with partial warehouse assignments. Inventory without page still scales with all visible rows. PDF layout still builds an in-memory table. Identify legacy clients before changing the API contract. Define external client issuance, scope, expiry, rotation and revocation before enabling such access. No hosted load or external client credentials authorized.
