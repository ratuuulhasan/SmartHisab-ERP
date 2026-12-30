# Install SmartHisab ERP on Python-enabled cPanel

UI-33.32 · See [backup automation and alerts](UI_33_BACKUP_MONITORING.md). After separate host approval run the read-only recovery_status probe independently, for example every five minutes. Keep job_health --record separate. Integrate backup_snapshot only through a single-instance host wrapper that has already drained all writers. Never schedule a bare write-pause assertion.

UI-33.31 · [Local package and target requirements](UI_33_HOSTING_CAPACITY.md). For staging use a clean dedicated collected static directory per build. The read-only checker compares every collected asset against the configured Django finders and rejects missing, changed, linked or additional files. Do not mix unrelated host files into that directory.

UI-33.22 · Use the [current local package and prerequisites](UI_33_HOSTING_REVIEW.md). The historical staging digest is superseded. Clear every sandbox variable including BKASH_SANDBOX_* for this rehearsal. Keep staging restricted at the edge. Do not install on a host without separate authorization.

**UI-33.17 · First release** · Use production settings with ENABLE_PROVIDER_SIMULATIONS false. Leave test credentials unset. Use manual platform verification for subscription payments. Keep WooCommerce and courier disabled and out of published content. Provider examples below apply only to isolated tests. See [scope and evidence](UI_33_RELEASE_ROADMAP.md).

## Phase 22.9 private staging

Start with the [local staging rehearsal](PHASE_22_9_STAGING.md). Only local preparation was authorized. The owner confirmed no staging host is available. Use separate migration and runtime credentials, private edge access and a mail sink. The runtime check requires read-only django_migrations and session DML. Do not expose customer services while P22-08-R1 is open. Resolve all earlier example paths to the specific approved revision.

## P22-06 production gates

Follow [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) for proxy validation, enrollment review, restricted provider behavior, job health and recovery. Set DJANGO_TRUSTED_PROXY_IPS to the actual comma-separated immediate peer IPs whenever DJANGO_TRUST_PROXY_HTTPS=1. Missing or invalid lists block startup. Leave DJANGO_ENROLLMENT_APPROVAL unset pending qualified approval. After subscriptions.0011_platform_health schedule `python manage.py job_health --record` and route nonzero results to an operator. See [health reports](UI_32_HEALTH.md).

P22-05 · Verify private OS temporary storage outside public paths, account isolation, free space, quotas and automatic cleanup. Large inventory JSON and CSV/XLSX exports use temporary files above 512 KiB. Allow for multiple simultaneous exports and spreadsheet working files. Check Passenger file response delivery, disconnect cleanup, PDF memory and worker timeouts on authorized staging.

P22-03 · Configure the private [MFA master key](MFA.md) for Passenger, CLI and cron before upgrade. Preserve a separate protected copy. Synchronize system time, restart all workers and supervise privileged enrollment before opening access.

P21-01 · Apply [production gates](PRODUCTION_DEPLOYMENT_CHECKLIST.md) and the [upgrade procedure](UPGRADE_GUIDE.md) before any approved change. Historical directory examples below must be replaced with the actual authorized release path.

Phase 18 · Allow PostgreSQL migration 0005 to run outside a wrapping transaction. Check pg_index.indisvalid for trade_branch_date_idx after interruption before retrying. Budget database slots across Passenger and cron. Production logs use sanitized JSON stderr instead of Django admin email. Verify host forwarding and independent redaction of access logs before opening traffic.

P14-10 · Put the canonical exact hostname first in DJANGO_ALLOWED_HOSTS. Replace the example release path everywhere, including the cron environment. Apply migrations through subscriptions.0010_support_center. Validate /robots.txt and /sitemap.xml over HTTPS and confirm noindex headers reach login, /app/ and /platform/ without proxy caching. Keep sandbox reconciliation confined to isolated acceptance installations. Use the [release checklist](RELEASE_CHECKLIST.md) before switching traffic.

P14-08 · Apply signup.0002_demo_and_acquisition and schedule expire_demos every five minutes. See [cleanup, privacy and proxy checks](DEMO_AND_SALES.md).

P14-07 · Apply subscriptions.0009_owner_portal and schedule send_subscription_reminders alongside expiry and renewal processing. See [cron commands and delivery recovery](SUBSCRIPTION_PORTAL.md). Verify TLS SMTP on the authorized host before enabling owner emails.

P14-06 · Leave sandbox credentials blank on the commercial host. For an isolated test environment apply migration 0008 and run the [reconciliation cron and acceptance procedure](SUBSCRIPTION_SANDBOX.md).

For P14-05 apply subscriptions.0007_manual_checkout before serving the new code. Configure and verify manual payment destinations under Platform settings. Include PostgreSQL evidence in restricted backups. See [operating procedure](MANUAL_CHECKOUT.md).

For Phase 14.2 back up PostgreSQL including website revisions, inspect the migration plan, apply website.0001_initial before switching code, collect static files and restart Passenger. Route /website/images/ through Django and keep draft previews behind platform authentication. Disable proxy caching of CMS responses. Verify host request caps allow a 1 MiB image plus form overhead. Check publication and withdrawal with a separate anonymous browser. The schema is additive. Preserve revision data on code rollback.

## Prerequisites

Confirm the provider supports a selectable Python interpreter, Passenger WSGI, an application root outside public_html, HTTPS, environment injection, a static alias, cron and PostgreSQL with verified TLS. Use Python 3.13 for parity with local acceptance. The pinned psycopg package requires host libpq. Check that binary wheels or build support exist for Pillow and the reporting packages. Record provider-specific restart controls, log paths, request limits and backup tooling. No root access is assumed.

## Install a candidate in staging

1. Verify the release checksum and extract the source into a fresh private release directory. Keep the prior code, environment and static files intact. Use the provider's Python app manager to create an isolated environment. When using a shell instead, run `python3.13 -m venv /home/ACCOUNT/venvs/rc1`. Activate the selected environment and change to the directory containing manage.py.
2. Provision an empty PostgreSQL database. Use a migration role with schema creation rights. Restrict the runtime role to connection, schema usage, application table reads and writes and sequence access. Apply default privileges for future migrations and verify them. Keep database superuser privileges outside the application. Use a host name matching the database certificate and install the CA via PGSSLROOTCERT or libpq's trusted CA location.
3. Use .env.example as the variable inventory. Configure the application manager and cron environment separately. Django reads exported variables. Set DJANGO_SETTINGS_MODULE=config.settings.production, a unique high-entropy DJANGO_SECRET_KEY, the comma-separated exact host list, PostgreSQL variables, TLS SMTP host and sender, and any required SMTP credentials. Generate the secret in a private terminal using `python -c "import secrets; print(secrets.token_urlsafe(64))"`. Store secrets outside the release and web roots. Use mock delivery for rehearsals and a controlled test SMTP sink for account mail.
4. Set absolute DJANGO_STATIC_ROOT and DJANGO_PRIVATE_MEDIA_ROOT to separate directories, for example /home/ACCOUNT/assets/rc1 and /home/ACCOUNT/protected/media. Publish only the collected assets at /static/ with directory listings disabled. Serve public catalogue pages through Django. Product images use authenticated database-backed views. Keep uploads, application code, logs, environment files and backups inaccessible to the web server's static handler.
5. Set Passenger startup file `passenger_wsgi.py` and callable `application`. Select the app's virtualenv interpreter. For hosts exposing only a WSGI module use `config.wsgi:application` with production settings explicitly exported. Configure the domain at the site root. Enable DJANGO_TRUST_PROXY_HTTPS=1 only when a trusted proxy overwrites X-Forwarded-Proto and direct backend access is blocked. Verify HTTP redirects once and HTTPS reaches Django. Enable DJANGO_HSTS_SUBDOMAINS=1 only after all subdomains support HTTPS. Preload requires a separate domain-owner decision.

Run the following in staging. Take a [verified recovery point](RECOVERY.md) before upgrading an existing workspace. Review the migration plan and reserved accounts in K-016 before applying changes.

```bash
python -m pip install -r requirements.txt
python -m pip check
python manage.py check --deploy
python manage.py migrate --plan
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py collectstatic --noinput
python manage.py createsuperuser
```

Create the first platform administrator once. Restart via the host panel, or touch tmp/restart.txt only if the provider documents that mechanism. Verify HTTPS login, secure cookies, collected assets, private media denial, tenant switching and a reconciled test sale. Follow [onboarding](ONBOARDING.md). Record Passenger and application error log locations. Restrict access and redact cookies, reset and unsubscribe URLs, credentials, webhook bodies and customer details. Alert on 5xx rates, failed cron runs, overdue queues and backup age.

## Cron schedule

Use a private executable wrapper at /home/ACCOUNT/bin/erp-job. Replace ACCOUNT and all paths with the host's actual paths. Keep the shell environment file owner-readable only, with trusted shell-quoted assignments and production settings. Cron often starts with a minimal environment.

```sh
#!/bin/sh
set -eu
umask 077
set -a
. /home/ACCOUNT/protected/erp.env
set +a
cd /home/ACCOUNT/releases/rc1
exec /home/ACCOUNT/venvs/rc1/bin/python manage.py "$@" --settings=config.settings.production
```

```cron
* * * * * /home/ACCOUNT/bin/erp-job schedule_subscription_expiry --limit 200
7 * * * * /home/ACCOUNT/bin/erp-job schedule_subscription_renewals --limit 200
17 * * * * /home/ACCOUNT/bin/erp-job schedule_expenses
*/10 * * * * /home/ACCOUNT/bin/erp-job job_health --record
*/5 * * * * /home/ACCOUNT/bin/erp-job run_engagement_jobs --limit 100
*/5 * * * * /home/ACCOUNT/bin/erp-job run_integration_jobs --refresh --limit 100
*/5 * * * * /home/ACCOUNT/bin/erp-job expire_signups
*/5 * * * * /home/ACCOUNT/bin/erp-job expire_demos
*/15 * * * * /home/ACCOUNT/bin/erp-job send_subscription_reminders --limit 50
23 2 * * * /home/ACCOUNT/bin/erp-job clearsessions
```

In the cPanel cron editor enter the schedule and command separately. Capture exit status and counts in protected monitoring, check queue ages and adjust limits to host capacity. Retry unconfigured engagement deliveries only after configuration review. Reconcile ambiguous outcomes first. See [provider operations](INTEGRATIONS.md) and [backup, restore and rollback](RECOVERY.md). A live deployment requires explicit authorization.
