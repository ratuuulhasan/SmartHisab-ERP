# Phase 22.9 · Local staging rehearsal

UI-33.31 · [Rehearsal and current local digest](UI_33_HOSTING_CAPACITY.md). Compare all collected files. Earlier archive references below are historical. No remote deployment.

**Historical archive only.** The e0fba86 ZIP predates the P22-08-R1 privacy change. Never use that archive with real records. See [current handover](HANDOVER.md).

P22-09 · 21 December 2026 · **Local staging preparation verified. Hosted staging blocked. Commercial release NOT READY.** The owner confirmed there is no cPanel staging host and requested local work only. No remote deployment, customer data, pilot or production changes.

## Artifact and provenance

- Application baseline f8904f2. Local packaging and preflight checkpoint e0fba8662fde4364aa8d7b33d070a3b3667bf37f. No business logic or schema change.
- SmartHisab-ERP-staging-4b17523e2d68.zip · 555,639 bytes · 322 files including 46 migration modules.
- SHA-256 `4b17523e2d68a1a10571d9386bebb473990fe4941ac1a235c5372d73d11f163f`. The adjacent .zip.sha256 file and repeat packaging matched locally. Compare with this trusted record before extraction. Rebuilding on another compression toolchain may change the digest.
- Internal engineering artifact only. No release tag. The unresolved payment proof and verification note export defect is present. Keep it isolated from customers, public traffic and real payment records.

## Observed results

|Check|Result|
|---|---|
|Local prerequisites|Windows, Python 3.13.17, Django 5.2.20, PostgreSQL 19.0 and libpq 190000. pip check passed. All 17 applicable runtime pins matched. Host Linux packages and wheels unverified.|
|Extracted archive|Rebuilt twice, verified ZIP members, checksum, allowlist and blank example secrets. Extracted to temporary storage and used the existing local virtual environment. No fresh host installation.|
|PostgreSQL TLS|Temporary certificate on 127.0.0.1. verify-full negotiated TLS 1.3. A deliberately incorrect certificate hostname was rejected.|
|Roles and schema|Migrated as a separate owner. Runtime check verified migration consistency, no pending migrations, valid indexes and sampled permissions. Session insert, update and delete rolled back. No live database migration.|
|Configuration rejection|Rejected a privileged runtime user, writable migration history, unexpected web host, database and mail sink, enrollment approval and private media under the document root. These seven cases supplement the certificate mismatch.|
|Passenger and assets|Imported production WSGI and checked in-process redirects, canonical origin, private no-store and noindex responses. Collected 43 files and compared representative assets. No Apache or Passenger worker exercised.|
|Jobs and recovery|job_health reported zero items in each queue on the empty fixture. clearsessions ran. The separate audit executed eight cron commands on restored data, verified a private JPEG hash, prior-build reads, inventory and dashboard values. No timed cron, real email, encrypted offsite restore or full rollback certification.|
|Regression and Chrome|280 pytest passes in 290.14 s and 25 browser scenarios passed using isolated local fixtures. These ran from the source checkout separately from the extracted-package tests.|
|Release checks|69 passed, 2 failed in 96.59 s. Both payment export confidentiality assertions remain open under [P22-08-R1](PHASE_22_FINAL_REPORT.md). Counts overlap regression.|
|Deployment warnings|security.W005 and security.W021 remain pending domain-owner review of subdomains and preload. No warning was suppressed.|

## Local reproduction

From a clean checkout of the recorded revision, use the project virtual environment with Git, PostgreSQL utilities, working libpq, OpenSSL and Chrome. Set OPENSSL_BIN or CHROME_BIN when discovery needs an explicit executable. No container, root access or persistent worker is required. Run each separately and retain its exit code.

```powershell
python -m pip check
python scripts/package_staging.py
python scripts/rehearse_staging.py
python scripts/check_postgres.py --audit --rollback
python scripts/check_browser.py
python scripts/check_postgres.py --release-gates
```

The packager reads committed paths only, refuses tracked edits to those inputs and verifies ZIP integrity. It includes application code, migrations, templates, static sources, Passenger startup, runtime pins, notices, a blank configuration example and the read-only staging check. Keep the ZIP and digest outside version control. The local harness starts its own loopback PostgreSQL server in a temporary directory with synthetic credentials and a one-day certificate. It never needs a real account. Run it on a development machine only.

To exercise the extracted build, verify the recorded digest against a trusted revision before extraction. From the repository root, replace the placeholder with that verified archive and run this using the repository Python environment.

```python
from pathlib import Path
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from scripts.rehearse_staging import rehearse

with TemporaryDirectory() as directory:
    work = Path(directory)
    with ZipFile("VERIFIED_ARCHIVE.zip") as archive:
        archive.extractall(work / "app")
    rehearse(work / "app", work)
```

## Host preparation pending separate authorization

No staging host exists for this run. The following steps are for a future isolated rehearsal only. Record each result with a date, reviewer, private evidence reference and exact archive digest. Keep credentials, connection strings, backups, private files and access logs outside Git.

1. Obtain an approved staging domain, private cPanel account, access controls, test window and rollback owner. Restrict every route at the edge before routing traffic, including public pages and static assets. Require HTTPS and no public indexing. The public robots response permits crawling, so an application noindex header alone is insufficient. Disable shared caches for private routes. Use synthetic tenants only.
2. Confirm Python and Passenger support, PostgreSQL with a matching certificate and trusted CA, cron, TLS mail capture, libpq, dependency wheels, storage, CPU and memory limits. Confirm server clock, backups, monitoring and a private temporary directory. No installation into production or shared customer databases.
3. Verify the SHA-256 digest before unpacking into a new private application directory outside all document roots. Select a fresh virtual environment in cPanel. Run `python -m pip install -r requirements.txt` and `python -m pip check` there. Select passenger_wsgi.py and callable application. Configure Passenger, CLI and cron separately using the [cPanel guide](CPANEL_DEPLOYMENT.md). Do not rely on automatic .env loading.
4. Set production settings, one exact staging hostname, independent staging-only Django and MFA secrets, separate absolute private media and collected static paths and an isolated SMTP sink. Keep enrollment approval, sandbox merchant fields and SMS credentials empty. Use mock engagement adapters, no external sends or real money. If trusting forwarded HTTPS, allow only confirmed peer IPs and require protocol overwrite. Test a direct client cannot reach the backend. Map only collected static files at /static/. Deny private files, logs, environment and source through every web alias.
5. Use a dedicated staging database and certificate hostname with PGSSLROOTCERT and verify-full. Separate migration and runtime roles. Require [backup and recovery](RECOVERY.md) before changing existing staging. As the schema owner run `python manage.py check --deploy`, `python manage.py migrate --plan`, then approved `python manage.py migrate --noinput` and `python manage.py collectstatic --noinput`. Verify custom account conflicts and index validity. Restrict the application role to database connection, schema usage, required application DML, sequence usage and read-only django_migrations. Deny schema creation, database creation and administrative roles. Review inherited and future grants after migration.
6. Switch to the Passenger runtime identity. Run `python manage.py migrate --check`, then the following command from the extracted root. Supply expected values independently from the approved deployment record. Its database transaction is read-only. In-process routing cannot prove the behavior of the actual web server.

```sh
python -m scripts.check_staging --host "$EXPECTED_STAGE_HOST" \
  --database "$EXPECTED_STAGE_DB" --pg-host "$EXPECTED_DB_HOST" \
  --mail-sink "$EXPECTED_MAIL_SINK" --document-root "$STAGING_DOCUMENT_ROOT"
```

7. Restart through the provider's documented Passenger controls. Verify certificate chain, redirect, cookie flags, hostname, proxy handling, no-store and noindex, login, MFA, both portal redirects, collected assets and private file denial. Verify independently with two synthetic businesses, warehouse revocations, a sale, reversal and reconciled ledger. Confirm mail reaches only the sink. Capture redacted error and alert receipts.
8. Use the [cron wrapper](CPANEL_DEPLOYMENT.md) with the exact staging paths under the runtime identity. Prove scheduled execution and missed-run recovery. Add job_health --minutes 30 to monitored cron and alert on nonzero exits. Record queue ages and backup cutoffs. No external payment, provider activation or pilot.

## Stop and rollback

If access restrictions, grants, TLS, migrations, privacy checks or reconciliation fail, keep traffic blocked and suspend staging cron. Preserve audit records, reconcile post-cutoff writes and use the [recovery procedure](RECOVERY.md) to restore matching code, database, media, keys and static assets into an isolated target. Verify hashes, permissions, job state, stock, journals and balances before any switch. Never reset a customer database. No rollback against a real host took place.
