# PostgreSQL backup, restore and rollback

UI-33.32 · [Automated local snapshot and recovery status](UI_33_BACKUP_MONITORING.md). The current six-part backup_snapshot archive is compatible with the manual restore layout below. The scheduler must supply an external write drain and offsite verification. No host schedule installed.

UI-32.4 · Follow [recording instructions](UI_32_HEALTH.md) after each independently confirmed backup and isolated restore attempt. Failure outcomes must be recorded too. A restored copy contains historical telemetry, never proof that its own recovery completed.

The operations owner records the release commit, migration list, UTC cutoff, recovery objectives, retention period and key custodians. Use a private account directory outside web roots with umask 077. The host must provide compatible PostgreSQL tools, a trusted CA and encrypted storage. Product images, subscription payment evidence, ticket attachments and CMS images currently reside in PostgreSQL. Include the private media directory for file-backed content. See the [UI-33.3 synthetic recovery drill](UI_33_RECOVERY.md) for local checks. Rebuild collected static files from the matching release.

## Local evidence and production boundary

[UI-33.23](UI_33_ENCRYPTED_RECOVERY.md) exercises a local synthetic encrypted round trip. Its temporary keys and in-memory register are for tests only. Never use them to protect business data. The test bundle adds manifest.json for fixture comparison. The operational example below uses a separate protected register and control totals instead. Neither command installs a recurring backup job.

## Consistent encrypted backup

1. Confirm off-host key recovery and available space. Pause cron and drains, block writes at the hosting layer, drain in-flight requests and record the final posting and invoice IDs, tenant counts, balance totals and open receivables. Keep application secrets and encryption keys in an independent protected store. Use a protected libpq password file or injected environment. Avoid logging connection strings.
2. Run the following Bash example in the configured application environment on a trusted host with GnuPG, GNU tar, GNU coreutils and an encrypted temporary volume. Set BACKUP_WORK to a new empty private directory on that volume, BACKUP_DEST to a unique absolute archive filename, BACKUP_RECIPIENT to the verified recovery key fingerprint and RELEASE_COMMIT to the deployed revision. Set DJANGO_PRIVATE_MEDIA_ROOT explicitly. Use the host's managed encrypted snapshot facility if these tools are unavailable.

```bash
set -euo pipefail
umask 077
export PGSSLMODE=verify-full
: "${BACKUP_WORK:?}" "${BACKUP_DEST:?}" "${BACKUP_RECIPIENT:?}" "${RELEASE_COMMIT:?}" "${DJANGO_PRIVATE_MEDIA_ROOT:?}"
test -d "$BACKUP_WORK"
test ! -e "$BACKUP_DEST" && test ! -L "$BACKUP_DEST" || exit 1
test ! -e "$BACKUP_DEST.partial" && test ! -L "$BACKUP_DEST.partial" || exit 1
test -z "$(ls -A "$BACKUP_WORK")"
test -d "$DJANGO_PRIVATE_MEDIA_ROOT"
date -u > "$BACKUP_WORK/cutoff"
pg_dump --format=custom --no-owner --no-acl --file="$BACKUP_WORK/database.dump"
pg_restore --list "$BACKUP_WORK/database.dump" > "$BACKUP_WORK/contents"
python manage.py showmigrations --plan > "$BACKUP_WORK/migrations"
printf '%s\n' "$RELEASE_COMMIT" > "$BACKUP_WORK/revision"
tar -C "$DJANGO_PRIVATE_MEDIA_ROOT" -cf "$BACKUP_WORK/media.tar" .
tar -C "$BACKUP_WORK" -cf - database.dump media.tar contents migrations revision cutoff |
  gpg --batch --encrypt --recipient "$BACKUP_RECIPIENT" --output "$BACKUP_DEST.partial"
test -s "$BACKUP_DEST.partial"
mv -nT "$BACKUP_DEST.partial" "$BACKUP_DEST"
test ! -e "$BACKUP_DEST.partial"
test -s "$BACKUP_DEST"
sha256sum "$BACKUP_DEST"
```

3. Only accept a successful pipeline and completed archive. Record the checksum in an independently authenticated backup register. Copy encrypted backups off-host, verify against the register and retire temporary plaintext volumes under the host's secure disposal policy. Keep prior known-good recovery points until the latest drill passes. Resume writes and schedules only after recording the cutoff. Monitor backup age, exit status, retention and recovery key availability.

## Restore drill

Use a fresh isolated host, database, role, empty working directory and settings. Keep the working directory separate from the empty private media destination. Run the following blocks in the same private Bash session, pausing for review between blocks. Require a preconfigured trusted GnuPG recovery identity. Supply REGISTERED_SHA256 from the independent register before decryption. Never derive that expected value from the candidate download. Disable provider egress, email, cron and public access. Verify the archive digest against the independent register and decrypt only a trusted backup onto an encrypted workspace. Inspect both tar listings before extraction. Reject unexpected paths, links or ownership. As an unprivileged recovery account extract the outer archive, then media.tar into the empty private directory with ownership and permission restoration disabled. Restrict private files to the recovery identity.

```bash
set -euo pipefail
umask 077
export PGSSLMODE=verify-full
: "${BACKUP_DEST:?}" "${REGISTERED_SHA256:?}" "${DJANGO_PRIVATE_MEDIA_ROOT:?}"
test "$(sha256sum < "$BACKUP_DEST" | cut -d ' ' -f 1)" = "$REGISTERED_SHA256"
test ! -e recovery.tar
test -d "$DJANGO_PRIVATE_MEDIA_ROOT"
test -z "$(ls -A "$DJANGO_PRIVATE_MEDIA_ROOT")"
gpg --batch --output recovery.tar --decrypt "$BACKUP_DEST"
tar -tvf recovery.tar
```

Stop and inspect the listing. Expect exactly database.dump, media.tar, contents, migrations, revision and cutoff as regular files. Verify the approved release and timestamp against the register after extraction.

```bash
tar --no-same-owner --no-same-permissions -xf recovery.tar
tar -tvf media.tar
```

Stop and validate the media listing separately, then continue only on the fresh isolated target.

```bash
tar --no-same-owner --no-same-permissions -C "$DJANGO_PRIVATE_MEDIA_ROOT" -xf media.tar
pg_restore --list database.dump
: "${PGDATABASE:?}" "${PGHOST:?}" "${PGUSER:?}"
psql -X -v ON_ERROR_STOP=1 -d "$PGDATABASE" -c 'SELECT current_database(), current_user, inet_server_addr()'
```

Confirm the displayed endpoint is the isolated target and that the database is empty. Use the restored release's schema owner. Reapply restricted role grants before enabling the runtime user.

```bash
pg_restore --no-owner --no-acl --exit-on-error --single-transaction --dbname="$PGDATABASE" database.dump
python manage.py migrate --plan
python manage.py migrate --check
python manage.py check --deploy
```

Compare migration state with the manifest before applying later upgrades. Reconcile tenant counts, sequences, invoice totals, journal balances, inventory quantity and value, receivables, payables, file checksums and private access. Test login, permissions and a transaction on the isolated copy. Record duration, recoverable cutoff, gaps and reviewer. Discard an incomplete target and provision another empty target for retry.

## Rollback decision

Stop traffic and cron on migration failure, failed sign-in, missing assets, posting drift or unsafe access. Retain failure logs and preserve post-cutoff writes. For this schema-compatible candidate switch the app root, virtual environment, settings and static mapping together to the previous verified release. Restart Passenger and check login, migration state, balances and queue ownership before resuming traffic. The Phase 12 baseline uses config.wsgi.application and needs a hosting entry point appropriate to that release.

For incompatible schema changes restore into a separate database and matching private directory. Reconcile all writes after cutoff, external payment references and outstanding jobs before an authorized cutover. Avoid replaying accepted payments or messages. Keep the failed environment isolated for review. The local --audit --rollback drill exercises database recovery and prior-code reads only. Production recovery and traffic switching require staging evidence.
