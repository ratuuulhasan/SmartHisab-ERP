# UI-33.32 · Encrypted snapshots and recovery alerts

30 December 2026 · Local preparation only. **F03 and 39.3 remain blocked. F10 and 08.2 require hosted evidence. Pilot HOLD and commercial release NOT READY.** No real backup schedule, offsite account, alert recipient or customer database was used.

## Run the isolated checks

With the project environment and compatible PostgreSQL tools, GnuPG and gpgconf available, run separately from the repository root.

```powershell
$env:PATH="C:\Program Files\PostgreSQL\19\bin;$env:PATH"
$env:GPG_BIN="C:\Program Files\Git\usr\bin\gpg.exe"
.\.venv\Scripts\python.exe scripts/check_postgres.py --snapshot-recovery
.\.venv\Scripts\python.exe scripts/check_postgres.py --encrypted-recovery
.\.venv\Scripts\python.exe scripts/check_postgres.py --monitoring
```

These commands create disposable PostgreSQL clusters. The first command calls the actual snapshot management command with a temporary key and restores its six-part archive. The control manifest stays outside that archive. The [earlier drill](UI_33_ENCRYPTED_RECOVERY.md) includes its own seventh test manifest and remains available separately. Never use the synthetic keyring, in-memory checks or test extractor for a live recovery.

## Host automation contract

The backup command automates the local capture and encryption stage. Its output alone cannot establish offsite success. A host operator must integrate a single-instance scheduler, write drain, private storage, independent register, transfer and alert channel before enabling it. No deployment, key generation for customers or cron installation is authorized here.

- Use a private host account, a trusted executable PATH, PostgreSQL client tools compatible with the server, verified TLS in production and a protected public-only GnuPG home. Keep private recovery keys and application secrets in separate recoverable custody. No keys or connection strings in command arguments or Git.
- Configure absolute BACKUP_DOCUMENT_ROOT for the actual web root and BACKUP_ROOT for dedicated owner-only storage (0700 on Linux), outside the app, public aliases, static and media. Use an encrypted volume with hard-link support and sufficient space for temporary plaintext dump, media, combined archive and encrypted output. Check all web aliases independently. An interrupted process may leave private work directories. Review and dispose of them under the host policy.
- Set BACKUP_GNUPGHOME to the protected public keyring, BACKUP_RECIPIENT to the independently verified full recovery fingerprint and RELEASE_COMMIT to the exact deployed 40-character Git revision. GPG_BIN may point to the approved GnuPG executable. Preflight key validity and practice key recovery. Treat all paths and settings as administrator-controlled.

### Authorized scheduler sequence

1. At the agreed daily window obtain an exclusive host job lock. Confirm backup storage, expected host and deployment. Pause web writes, background writers and scheduled jobs, drain outstanding transactions and record cutoff totals. The in-app maintenance notice alone is insufficient. If the host cannot ensure a consistent cutoff, use a coordinated provider snapshot instead.
2. Only after drain confirmation call `python manage.py backup_snapshot --writes-paused` through the private environment. The flag is an explicit operator assertion. It cannot detect external writers. Never schedule the bare command with this flag on an active shop.
3. On success record the JSON filename, SHA-256, UTC cutoff and revision in an authenticated independent register. The encrypted archive has database.dump, media.tar, contents, migrations, revision and cutoff. The command publishes a complete file without replacing a previous one. It does not delete backups, record success or copy offsite. Resume service under the documented drain procedure after confirming the cutoff and protecting the capture. Have an operator handle failed drains and restarts.
4. Verify an independent offsite copy against the registered checksum. Then call `python manage.py record_recovery backup success`. On failure notify operations immediately, record `record_recovery backup failure` where possible and retain the last verified backup. A missing run or inaccessible database needs independent host monitoring. Keep register and outputs private.
5. Follow [isolated recovery](RECOVERY.md) with the registered digest, separate key custody and matching release. Restore into a new empty destination with outbound delivery disabled. Reconcile manifests, sequences, media, invoice replay, balances and tenant denial. Record `record_recovery restore success` only on independently confirmed success, otherwise record failure. Never interpret a restored historical checkpoint as current evidence. Agree retention, RPO, RTO and cutoff reconciliation before pilot.

## Read-only alert probe

Continue running `job_health --record` every ten minutes. An independent scheduler can execute `python manage.py recovery_status` every five minutes. It emits checkpoint labels, queued attention count and recent HTTP error count with no tenant fields. The probe never refreshes the heartbeat it monitors. A nonzero exit requires investigation. Check for absent probes separately. The host monitor should alert on transition, deduplicate repeated failures and notify recovery after an observed clear result. A live alert route, acknowledgement and delivery test are pending.

A monitor older than 30 minutes, backup observation older than 26 hours, restore observation older than 90 days, unknown, failed or future checkpoints, queue attention and server error counts in the last 24 hourly buckets need attention. Ages refer to observations. Use the independent register to check actual backup cutoff age. A recent HTTP error can keep the probe red after the queue clears. See [monitoring](UI_33_MONITORING.md).

## Local results

- Monitoring passed 92 tests in 76.96 s. The operational six-component capture and restore run passed 20 tests in 23.44 s. Failed encryption left the previous archive intact. The expected manifest remained outside the snapshot.
- The separate seven-component compatibility run passed 20 tests in 45.40 s with no migration drift or Django check errors. These runs share tests. The restored manifest matched 129 tables, 120 sequences and two media files. The public-only identity could not decrypt the archive and the truncated copy was rejected.
- The compatibility fixture took 4.358 s to back up and 3.882 s to restore, reaching validation in 10.626 s. This small synthetic dataset and disposable key cannot establish hosted recovery time, recovery point or real key availability.

## Extracted package

Local archive SmartHisab-ERP-staging-236602bbb06b.zip from 55891fb, SHA-256 236602bbb06bb0ff4eada67c4c7f7b026ab0e34ef7501a09c84ef253acded6df. Verified 421 members, sidecar, archive integrity and both management commands against Git. Extracted rehearsal passed PostgreSQL TLS 1.3, hostname rejection, role separation, migration history and indexes, asset checks, in-process routing, ten existing cron commands, empty-queue heartbeat and rolled-back session writes. Deployment warnings security.W005 and security.W021 remain for HSTS subdomain coverage and preload pending domain review. No cPanel access, hosted cron or production restore was tested.
