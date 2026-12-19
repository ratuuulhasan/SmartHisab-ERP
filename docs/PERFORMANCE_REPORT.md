# Phase 18 performance report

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
