# Phase 22.7 regression report

21 December 2026 · Base 20f31fb · **NOT READY**

The initial worktree was clean and aligned with origin/main. The 22.6 tracker records one scope resolution, eight partial findings and four blocked closures. This regression pass authorizes no deployment, new product scope or pilot.

## Prerequisites and execution

Windows, Python 3.13.17, Django 5.2.20, PostgreSQL 19.0 tools, Node 26.13.1 and Chrome. Run from the repository root in the project virtual environment, with CHROME_BIN pointing to Chrome. Each launcher uses a fresh loopback cluster and synthetic data. No customer records or live service credentials are needed.

```powershell
python scripts/check_postgres.py --regression
python scripts/check_postgres.py --accounting
python scripts/check_postgres.py --audit --rollback
python scripts/check_browser.py
```

## Run results

- PostgreSQL audit and rollback completed with 280 passed in 672.06 seconds and no failed or skipped tests reported. No migration drift. The full pytest run includes the targeted tests.
- The separate accounting run passed 24 tests in 102.40 seconds after successfully migrating accounting 0003 → 0002 → 0003 on a disposable database.
- Chrome passed 25 scenarios including mobile signup and onboarding, cross-business switching denial, purchases, POS checkout and print output, MFA, manual settlement, support and CMS publishing.
- Restore checks passed for eight cron commands, prior Phase 12 code reading the restored invoice and stock, and a private JPEG digest. Restored dashboard values were sales 25, profit 21, closing stock 8 and zero customer and supplier dues.
- Passenger import, redirect to HTTPS, static assets, invalid configuration rejection and log redaction passed locally. Deployment checks still report security.W005 and security.W021. Domain-wide HTTPS and preload decisions need owner review.
- The owner confirmed PostgreSQL as the sole database target. No live database, running demo process or deployment configuration was changed. A running development server started with --noreload needs a restart to pick up the calendar fix.

## Financial and concurrency checks

The five targeted cases in tests/test_phase22_regression.py passed in 83.80 seconds. These assertions cover the following invariants.

- Two workers identify distinct PostgreSQL backend PIDs and meet at a barrier. Three units at 4 compete between a POS order and a bill of materials. Exactly one posting succeeds. A sale leaves inventory 10 and profit 18. Assembly leaves inventory 22, clears 12 through each side of production clearing and yields no profit. The winner is deliberately unspecified.
- Two distinct batches compete for those same last units. One can post. Two submissions of the identical batch key both receive one run ID. Each scenario reconciles movement quantities and values to balances, Stock to inventory and documents to posting events.
- A payroll fault injected between the bank and liability legs must roll back the entire payment while preserving the first approval. Retry and replay yield one document, gross 110.75, Bank 105.50, deductions payable 5.25 and net profit impact −110.75.
- P22-07-R1 · Low · The previous target report advanced 32 days into the next month. The original expression raised OverflowError for December 9999 in isolation. The view now gets the selected month's last day from calendar.monthrange. Authenticated requests for 9999-12 return 200 and 2026-13 returns 400. No schema change.

The wider suite includes independent purchase receipts, overpayment, credit and checkout races, duplicate payment and trial activation, concurrent return quantities, serial sales, transfer recall and payroll approvals. Financial checks include journal seals, exact reversals, closed periods, stock and subledger reconciliation, tax, split tender and partial refunds. tests/test_business_simulation.py uses six isolated sectors and calculates expected inventory, profit and financial position.

## Limits

Local testing cannot verify a hosted proxy, production capacity, live settlements, offsite recovery, physical devices, legal review, independent finance sign-off or customer acceptance. The [original tracker](PHASE_22_ISSUE_TRACKER.md) remains authoritative. Hold at 22.7.
