# Upgrade and rollback guide

## P22-06 prerequisites

Read [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) before upgrading. Review proxy allowlist, enrollment approval, new features, reserved account codes and names. Practice the three migrations and matched backup rollback before any live change.

P22-04 · Run [accounting preflight and rollback checks](ACCOUNTING_CONTROLS.md) before applying accounting.0003.

P22-03 · [MFA upgrade and recovery](MFA.md) requires PyOTP, an independent MFA_MASTER_KEY, authentication.0002_mfa and a coordinated restart. Keep older password-only workers offline. Confirm privileged enrollment, session invalidation and emergency procedures before opening access.

Phase 22.2 adds tenants.0005_warehouse_access. Back up first and pause writers. Follow the [warehouse migration and rollback procedure](WAREHOUSE_ACCESS.md) before switching versions. Older binaries ignore location grants. Do not reopen staff access on those binaries.

Use this procedure only with authorization for the named environment. A source archive is not a backup. Rehearse the exact upgrade path on an isolated copy before a change window.

## Preflight

1. Record current and target identifiers, dependency sets, migrations, PostgreSQL version, host capacity, active shifts, last posting, invoices and unsettled payments. Keep the current code and virtual environment intact.
2. Build a fresh private release and environment using [installation](INSTALLATION_GUIDE.md). Verify dependency support and checksum. Compare the actual schema with `python manage.py showmigrations --plan` and review `python manage.py migrate --plan`. Review reserved account codes 2210, 2220, 5210 and 5220 under K-016 before proceeding.
3. Review the current [recovery procedure](RECOVERY.md). Confirm a tested off-host database and private media restore, key access, cutoff, recovery objectives and prior build compatibility.

## Changes to verify on older installations

- POS 0004 introduces independent variance review. Assign the reviewer separately from the cashier. Review itself makes no financial adjustment.
- Trading 0004 adds customer group pricing. Existing contacts without a group use general prices. Revalidate preview, checkout, discount minimum and linked refunds.
- Tenants 0004 preserves existing seller receipt access. Recheck pos.print for all roles. New roles need an explicit grant. Review restrictions again after rollback or reapplication.
- Trading 0005 builds trade_branch_date_idx concurrently. Never wrap the migration command in another transaction. After interruption inspect migration history and PostgreSQL index validity before deciding how to recover.
- Successful new POS sales consume one usage unit per applicable term. There is no historical backfill. Ledger clients must traverse pages. Inventory paging is opt-in. Sanitized stderr needs active alert forwarding.

## Apply and validate

During the approved window pause cron and writes, drain traffic and take the verified cutoff backup. Run `python manage.py check --deploy`, `python manage.py migrate --noinput`, `python manage.py migrate --check` and `python manage.py collectstatic --noinput`. Verify the index using a read-only check in the intended schema.

```sql
SELECT indexrelid::regclass, indisvalid, indisready
FROM pg_index WHERE indexrelid = to_regclass('trade_branch_date_idx');
```

Require one row with both flags true. Switch matching code, interpreter and static files together. Restart Passenger, verify login, tenant isolation, storage, subscriptions and [control totals](pilot/DAILY_CLOSE.md). Enable one copy of each scheduled job only after sign-off.

## Stop and recover

On missing data, invalid index, access failure, repeated payment or unbalanced totals, isolate the failed build. Preserve post-cutoff writes and audit evidence. Switch back only to an independently verified compatible build. Otherwise restore into a fresh database and matching private directory and reconcile all later events before an authorized cutover. Never replay accepted payments, fake migration records or rewind a shared database for a single shop. The Phase 12 read test demonstrates a narrow historical path only.
