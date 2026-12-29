# SmartHisab ERP performance report

UI-33.31 · [Local capacity evidence](UI_33_HOSTING_CAPACITY.md) · 800 requests, zero HTTP errors. Ten active slots. For 10/50/100 sessions p95 was 845.1/4319.6/7285.0 ms. F11 open. No target-host limits inferred.

UI-33.21 · 28 December 2026 · [Local F11 review](UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY.

## Subsequent 22.6 sample

The focused synthetic 501-business operator summary used 10 queries and 41.4 ms in one run. See [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md). This sample does not establish host capacity or replace the 22.5 workload measurements.

## P22-05 · 19 December 2026 · F11 High P0 open

Compared baseline 68ead02 with the Phase 22.5 working tree on the same machine. No live endpoint, shared hosting or customer dataset. Run `python scripts/check_postgres.py --performance` once per build using the same harness. For the baseline use a separate archive of 68ead02 with just the current scripts/check_postgres.py and tests/performance_local.py copied in for supplemental probes. Each run creates an isolated PostgreSQL cluster. No other benchmark or regression suite ran concurrently with the load tests.

Each of 100 synthetic staff accounts has all existing warehouses in the same branch. The workload uses 75 posted sales, 50 additional variants and one warm-up per endpoint. Five synchronized waves rotate through lookup, one-line preview, dashboard HTML, ledger page 2 and inventory page 2. There are ten active client slots. Timings include waiting and connection close. The 100-user run is a queueing test with ten slots. CPU and lifetime peak working set describe the Python process only. Excludes PostgreSQL resources, browser rendering, remote network and Passenger.

| Build | Sessions | Requests | Errors | Median ms | p95 ms | SQL/request | Requests/s | Elapsed s | CPU s | Peak MiB |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| Before | 10 | 50 | 0 | 686.7 | 748.7 | 20.2 | 13.44 | 3.72 | 5.03 | 148.6 |
| After | 10 | 50 | 0 | 784.5 | 905.1 | 15.6 | 11.57 | 4.32 | 5.53 | 142.3 |
| Before | 50 | 250 | 0 | 2723.1 | 4685.3 | 20.2 | 10.94 | 22.84 | 30.75 | 148.6 |
| After | 50 | 250 | 0 | 2722.8 | 4545.3 | 15.6 | 11.09 | 22.54 | 31.25 | 142.3 |
| Before | 100 | 500 | 0 | 5273.3 | 9122 | 20.2 | 10.73 | 46.58 | 63.19 | 148.6 |
| After | 100 | 500 | 0 | 4693.4 | 8312.4 | 15.6 | 11.61 | 43.08 | 61.3 | 142.3 |

| Route at 100 sessions | SQL before | SQL after | p95 before ms | p95 after ms |
|---|---:|---:|---:|---:|
| lookup | 11 | 10 | 9122 | 8196.1 |
| preview | 14 | 12 | 8977.3 | 8433.7 |
| dashboard | 27 | 21 | 9051.1 | 8129.4 |
| ledger | 26 | 18 | 9154.1 | 8297.3 |
| inventory | 23 | 17 | 9279.6 | 8772.5 |

Average SQL fell 22.8%. The 100-session p95 fell 8.9% and the 50-session p95 fell 3.0%. At ten sessions p95 rose 20.9%. Single-run results include host variation. No approved service threshold exists.

Because the first ten-session run slowed down, we ran `python scripts/check_postgres.py --repeat-ten` on an archive of 68ead02 and then on the working tree. Same harness and ten active slots, three groups per build with 50 requests per group. All 300 returned HTTP 200. The median of the three p95 values moved from 871.5 to 807.6 ms. The ranges overlap, so a repeatable improvement at low concurrency remains uncertain.

| Group | Before p95 ms | After p95 ms |
|---|---:|---:|
| 1 | 882.2 | 807.6 |
| 2 | 831.2 | 881.3 |
| 3 | 871.5 | 804.8 |

### Focused probes

Run `python scripts/check_postgres.py --hot-paths`. The first fixture reused a product combination and PostgreSQL refused the setup. The corrected fixture creates distinct products on both builds. Baseline application code was unchanged.

| Probe | Before | After |
|---|---:|---:|
| One-line preview, SQL / median ms | 14 / 24.93 | 12 / 28.83 |
| 40-line preview, SQL / median ms | 170 / 333.31 | 12 / 30.27 |
| Journal post during a deliberately paused ledger CSV export, ms | 1093.65 | 42.15 |
| CSV writer peak traced Python bytes for 30,000 synthetic rows | 21,412,194 | 674,925 |
| CSV output bytes | 4,728,924 | 4,728,924 |

Preview medians use five requests after warm-up, the last request supplies SQL counts. Quantities repeat 1–4 at 10 BDT. Both builds returned 10 and 1,000 BDT for the respective carts. One-line preview latency rose by 3.90 ms. Mixed-quantity pricing now loads the scoped variants, candidate rules and attributes in batches, joining tax to the product. Each line still selects its own threshold. No cross-request price or permission cache.

The contention probe delays report calculation by one second while a separate connection posts a journal. The sample demonstrates removal of a lock wait under this condition. Exports materialize in a read-only repeatable snapshot. The business lock covers final authorization and audit. Membership, ownership, branch, warehouse, export grant and subscription are checked again before release. The test suite also checks 31 ledger entries across pages of 25 and 6, full authorized exports and running totals.

The CSV probe measures serialization with tracemalloc, excluding database setup, OS file cache and browser memory. Ledger and inventory exports iterate querysets in chunks of 256. CSV, XLSX and legacy inventory JSON spill to private temporary files above 512 KiB. Legacy JSON still sends every row. Use the page parameter to bound the client response. Filter validation avoids reading every contact for API and export requests.

### Limits and follow-up

F11 remains open. Agree latency and resource budgets with the operator, test realistic sizes and partial grants, measure sustained writes, check private temporary storage and simultaneous downloads under Passenger, and verify external client authentication and revocation before release. PDF, print and some aggregate reports still scale in memory with selection size. The observations above do not certify a host or a number of paying customers.

## Historical measurements

P22-04 · Seal validation reads journal and movement rows under the tenant lock. Reversal validation also groups source and reversing legs. No new throughput or hosting measurements. Recheck contention before release.

P22-03 · Authenticated requests now check the factor and applicable membership policy. MFA verification takes short user and factor row locks. The concurrency test verifies single consumption only. No new throughput or hosting measurement. F11 remains open.

P22-02 · Warehouse authorization adds scoped subqueries and a post-read grant check. No new capacity benchmark in 22.2. F11 remains open. Remeasure partial and full grant sets on representative data before any performance claim.

P22-01 · [F11](PHASE_22_ISSUE_TRACKER.md) remains open. No benchmark or optimization in this planning step. Capture a fresh controlled baseline before changes.

Phase 21 follow-up · See [the separate rerun](COMMERCIAL_RELEASE_REPORT.md) before using this historical baseline. All 800 requests succeeded but p95 at 100 sessions reached 11841.2 ms. F11 remains open.

14 December 2026 · P18-01 · Local PostgreSQL only · Base 835438b

## Decision

Do not size a production plan from this run. At 100 simultaneous clients the updated build took 5.75 seconds at the 95th percentile including queueing. At 50 it took 2.86 seconds. The 10-client p95 was 0.69 seconds. Production limits, service targets and multi-process behavior have not been established.

## Measurement

Run `python scripts/check_postgres.py --performance` in the activated environment. This opt-in harness starts an isolated PostgreSQL instance bound to loopback. It uses pytest transaction mode, a real test database, Django's in-process client, ORM, sessions, permission checks, templates and JSON responses. There is no remote target. The regular regression suite excludes this benchmark.

The machine reported eight logical processors and about 7.87 GiB visible RAM, with 1.51 GiB free before testing. Each simulated staff user has a separate account and session in the same business and branch. Staff share one role. Two existing SKUs plus 50 more, a stocked opening and 75 posted sales precede measurement. Setup, login and one warm-up per route are excluded.

Each client thread performs five requests. A barrier synchronizes each wave. Requests are evenly rotated between a 40-result product lookup, single-item price preview, dashboard HTML, ledger API page 2 and inventory API page 2. At most ten requests are processed at once. Other sessions wait, so 100 simultaneous clients do not imply 100 live PostgreSQL workers. Wall time starts before the queue. Timings include connection close. Each request counts SQL executions on its thread. These measurements exclude network, TLS, physical printing, Passenger, browser rendering and provider calls. The workload includes previews, not sustained checkout writes. Concurrent posting and duplicate prevention have separate correctness tests.

## Measurements before and after changes

Times are milliseconds except elapsed and CPU seconds. Each row represents a single run. Errors count non-200 responses. An exception fails the run. Client process CPU includes Django and the harness across cores. Peak memory is the Windows process lifetime peak working set, including setup. Neither metric includes the PostgreSQL server, so these are lower bounds on total resources.

|Build|Clients|Requests|Errors|Median|p95|SQL/request|Requests/s|Elapsed s|CPU s|Peak MiB|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Baseline|10|50|0|498.6|574.8|16.8|18.17|2.75|3.94|142.5|
|Baseline|50|250|0|1668.9|2759.4|16.8|17.94|13.94|21.42|142.5|
|Baseline|100|500|0|3386.3|6101.8|16.8|16|31.26|47.84|142.5|
|Updated|10|50|0|559.5|692.8|16|15.8|3.16|4.34|144.2|
|Updated|50|250|0|1634.8|2860.8|16|17.52|14.27|23.17|144.2|
|Updated|100|500|0|3205.9|5750.7|16|16.97|29.47|46.78|144.2|

Both completed runs returned 800/800 successful responses, a 0% observed error rate in each. Average SQL count fell 4.76%. The 100-client p95 fell 5.75%, while p95 increased by 118 ms at 10 clients and 101.4 ms at 50. With one sample per build and a shared local machine, this is mixed evidence. No general latency improvement is established.

### Per route at 100 clients

|Route|SQL before|SQL after|Median before|Median after|p95 before|p95 after|
|---|---:|---:|---:|---:|---:|---:|
|lookup|9|9|3226.7|3256.9|6093.5|5759|
|preview|12|12|3104.7|3375.6|5932.1|5534.8|
|dashboard|22|21|3507.7|3381.5|5966.3|5731.5|
|ledger|23|20|3667.1|3119.5|6305.1|5767.6|
|inventory|18|18|3182|2811.6|6027.4|5627.3|

## Changes and interpretation

- Dashboard and other summaries group opening and current totals in one scan. Ledger avoids unrelated turnover aggregates and computes an opening only for the selected account. Inventory skips unused chart loading. Snapshot isolation, permission rechecks, decimal arithmetic and full permission-checked exports remain.
- Inventory API clients can request 25-row pages. The baseline ignored page 2 and returned 52 rows. The updated build returns 25 rows on page 2 and counts the selection. This changes work per response. Clients omitting page still receive the legacy response. Large unpaged reads and full exports remain a memory risk.
- Trading migration 0005 adds a concurrent PostgreSQL index on business, branch, date and ID. The prefix matches branch-scoped date filters. No planner choice or index-only speedup is claimed on this small dataset. Review EXPLAIN plans, index use, build time and write cost on representative staging data.

## Failures during calibration

The initial fixture attempted a second opening for an already stocked item. The application rejected it. Setup now uses one opening. In the first concurrency run 10 and 50 clients completed but at 100 PostgreSQL exhausted ordinary connection slots and the synchronization barrier broke. An exact error rate is unavailable for the aborted run. Waiting test-client threads held connections across waves. Both recorded runs explicitly close connections before releasing worker slots, consistent with the application's zero persistent connection lifetime. The database connection limit was not increased.

## Hosting gates

Confirm cPanel process and memory quotas, concurrent database sessions, statement limits, cron overlap and proxy timeouts before staging. Budget connections across all Passenger processes, cron tasks and maintenance with reserved headroom. Cap worker concurrency below the remaining database and memory limits. Do not increase connections solely to absorb bursts. Monitor queue depth, lock wait, database CPU, I/O, process RSS, failed jobs and p95 per endpoint. Repeat with representative large ledgers, mixed tenants, checkout writes and exports on an authorized host. Establish service limits and a recovery drill before any pilot. No production or shared-host load test ran.
