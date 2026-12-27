# UI-33.22 · Local cPanel readiness · 28 December 2026

UI-33.26 · [Rehearsal at 1267c75](UI_33_FINAL_READINESS.md) supersedes the pre-refund archive below. No hosting approval.

**F01 blocked. No staging host or deployment authorization. Pilot HOLD and commercial release NOT READY.** Source baseline 576b62e. PostgreSQL only, Python and Passenger WSGI, no Docker. No real mail, customers, live cron schedule or external integrations.

## Reproduction

Use the project virtual environment and local PostgreSQL 19 binaries on PATH. OPENSSL_BIN may point to the installed OpenSSL executable. Run on a private development machine with full Git history.

```text
python -m pip check
python scripts/check_postgres.py --deployment-review
python scripts/check_postgres.py --recovery
python scripts/rehearse_staging.py
python scripts/package_staging.py
```

The package tool reads committed sources and checks its allowlist. Follow the [extracted-tree rehearsal](PHASE_22_9_STAGING.md) with the current digest. Never place ZIPs, private keys, credentials or backups in Git. Use a fresh temp directory for the rehearsal. The CLI scripts/check_staging.py checks an existing installation in a read-only transaction. The separate rehearsal script creates synthetic local infrastructure and runs jobs only there.

## What was checked

- Production settings and passenger_wsgi.application imported. A temporary database used TLS 1.3 with verify-full and a disposable certificate. A wrong certificate name was rejected. Distinct migration and runtime identities, migration history privileges, valid indexes, session writes rolled back, five representative static assets and a writable private directory were checked. The local HTTP-to-HTTPS redirect and HSTS response were checked in process.
- Staging verification now rejects stray bKash sandbox configuration as well as existing sandbox origins, other provider credentials, non-mock delivery and open enrollment. The production simulation switch stays off. Verify public claims and actual manual billing independently.
- The ten commands in the [cPanel schedule](CPANEL_DEPLOYMENT.md) ran once under the restricted runtime role on an empty isolated database. job_health --record persisted a clean heartbeat. The integration refresh has no provider work with simulations disabled. This checks invocation and privileges, not cron timing, alert delivery or provider settlement.
- The historical upgrade fixture previously used the current Movement model before purchase_terms existed. Use the migration-era model and explicit foreign key IDs. This corrects the rehearsal, with no production schema or accounting change.
- [Recovery drill](UI_33_RECOVERY.md) matched 129 tables, 120 sequences and two private files. The restored copy passed receipt replay, five journal pairs, stock, scoped image and ticket access, post-cutoff exclusions and a fresh sale. Backup 1.831 s, cutoff age 3.082 s, restore 2.349 s, through validation 8.193 s. Nine tests passed in 27.31 s. No encrypted offsite copy, provider restore or service objective was verified.

## Conditions before staging

1. Obtain separate authorization, target domain, account isolation, test window, contact and rollback owner. Keep all staging routes and static paths behind access control. Public robots permits crawling. Do not point customer traffic here.
2. Confirm Python, Passenger, PostgreSQL TLS, disk, CPU, memory, request limits and cPanel cron support. Use a private app root, distinct static alias and private storage outside document roots. Provide secrets separately to Passenger and cron. No live credentials on staging. Use a restricted SMTP sink.
3. Review [installation](CPANEL_DEPLOYMENT.md) and [recovery](RECOVERY.md). Verify an encrypted backup and isolated restore before changing an existing host. Review migration plan, migrate under the migration role, collect static and run read-only checks under the runtime role. Test proxy IP handling, secure sessions, private files and cache behavior externally.
4. Confirm actual schedules, alert routing, SMTP receipt, sanitized logs, retention and backup age. Record host-specific RPO and RTO evidence. Resolve Django security.W005 and security.W021 with the domain owner after reviewing subdomain HTTPS and preload requirements. No warnings suppressed.
5. On failure stop traffic and cron, preserve evidence, restore the last compatible release and its assets, then restart and repeat smoke checks. If database compatibility fails, use coordinated recovery into isolation and reconcile intervening writes before any approved cutover. Never assume a prior-code read test proves full rollback.

## Upgrade and fallback results

After correcting the fixture, --deployment-review passed 23 targeted tests in 28.66 s. No migration drift or missing migrations. The fixture preserved branch and warehouse grants, historical sale and drawer values, and earlier reporting. A separate restore ran eight legacy job smoke checks. Code at 576b62e read invoice PRIOR-1 for 25 BDT and stock value 8 BDT from the restored database. Current code matched private JPEG hash, sales 25, profit 21 and stock 8. Production startup and log redaction checks passed. PostgreSQL 19 is the database version. TLS 1.3 is the negotiated transport version.

The nine recovery tests and 23 deployment tests overlap. pip check found no broken installed requirements. The three updated Python scripts compiled locally. The dependency check does not validate host wheels or licensing.

## Local package provenance

- Source revision 77941916088011f2d3cc202e7aacc8dc5d216e41. Packaging uses committed runtime inputs only. The later evidence and test harness commit is outside those inputs.
- SmartHisab-ERP-staging-6b9bf9aade6c.zip with 419 files. SHA-256 6b9bf9aade6c19a5726e31aa047c649efce95e7d03cd232e2923d6c95432c9a7. Archive and checksum stay local.
- Digest matched before extraction. The extracted tree passed the same isolated TLS rehearsal, including 52 collected static files, ten runtime cron executions, monitoring heartbeat and runtime session rollback. No real Apache or Passenger process served requests.
