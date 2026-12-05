# Engineering handover · Phase 03

Recovery began at 2738a7f with an uncommitted catalogue app, browser workflows, tests and migrations. The development database already recorded both catalogue migrations. Review found stale handover and API documentation, a failing browser label decoder and invalid JSON shapes that could raise a server error. The fixes preserve the original migrations and business data.

The catalogue app owns models, migrations, scoped selectors, forms, mutation services, private image delivery, label generation, template validation, HTML views and session API. Its entry points are wired through config, workspace navigation, tenant grants and subscription features. Tests live in tests/test_catalogue.py and tests/test_contracts.py. The browser harness and its locked test-only dependencies live in scripts/. PROJECT_STATUS.md records the accepted results. To exercise the UI, select a business with the catalogue entitlement, add a unit under catalogue setup and create a product.

## Earlier implementation
The recovered application includes Phase 01 identity/tenancy and Phase 02 SaaS administration. Development uses an ignored SQLite file by default. Production requires PostgreSQL and TLS. Use PROJECT_STATUS.md for counts and KNOWN_ISSUES.md for unverified hosting work.

## Recovery and subscription files

Git history ended at bc07709 when recovery began. Untracked subscription code, portal templates and tests were present alongside modified tenant entry points. The migration recorder showed subscriptions 0001–0003 applied. Recovery preserved those files, added incremental migrations 0004–0006, and repaired billing history constraints, invoice withdrawal/replay, legacy conversion, metering maintenance and branch data visibility. No new packages were required.

apps/subscriptions/models.py defines package editions, prices, coverage, schedules, invoices, receipts, metering, support and audit. billing.py handles posting and review. policy.py enforces access and quotas. support.py owns the ticket/grant services. views.py, api.py, forms.py and templates/subscriptions expose operator and owner workflows. The management commands process due timestamps. The tenant forms, selectors, views and services apply effective entitlements. tests/test_subscriptions.py and tests/test_platform_workflows.py cover the new rules. The PostgreSQL runner now verifies an upgrade as well as fresh installation. Chrome exercises renewal through the owner form.

## Files and responsibilities
- manage.py, config/settings, config/urls.py, config/api_errors.py, config/wsgi.py, .env.example, requirements files and pytest.ini configure the application.
- apps/authentication owns User, normalized email login, database-backed throttling and password setup/reset. apps/tenants owns models, verified context, grants, forms, mutation services, audit, HTML/API views and migrations.
- templates and static supply accounts, workspace selection and management screens. tests exercise identity, tenant/branch boundaries, audit, HTTP contracts and PostgreSQL constraints. scripts/check_postgres.py starts and stops a disposable local cluster. scripts/check_browser.py and browser_smoke.mjs run a disposable Chrome browser workflow.
- README, CHANGELOG, THIRD_PARTY, ARCHITECTURE, API_SPEC, openapi.json, BUSINESS_RULES, DECISIONS, KNOWN_ISSUES, TASKS, TESTING and PROJECT_STATUS record the accepted baseline.

## Reproduce
From the repository root, activate the venv or call its interpreter directly. PostgreSQL verification requires initdb, pg_ctl, psql, createdb and a loadable libpq. Run as a regular OS user permitted to start a local server and create temporary files. The script uses a private temporary data directory, loopback port and generated credentials. It leaves the existing PostgreSQL instance untouched.

```powershell
git status --short --branch
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate --noinput
.\.venv\Scripts\python.exe manage.py migrate --check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/check_postgres.py
$env:CHROME_BIN = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
npm.cmd ci --prefix scripts --ignore-scripts
.\.venv\Scripts\python.exe scripts/check_browser.py
.\.venv\Scripts\python.exe manage.py runserver
```

The browser check uses Node 24+ as a local Chrome test client. Production uses Python/WSGI. For the deployment configuration check, export .env.example variables in the process environment and run `python manage.py check --deploy --settings=config.settings.production`. For sandbox Git ownership errors, pass a per-command safe.directory for this specific trusted checkout (K-004).

## Next implementation step
Await Phase 04 authorization. Start P04-001 with contact credit and chart/control accounts, then implement the journal posting kernel, immutable stock movements and weighted-average balances against the existing posting contracts.

For local Phase 02 operator setup, run `python manage.py createsuperuser`, then open /platform/ and publish an offer. Select its trial in Platform settings. The owner billing page is available from the selected workspace. Run `python manage.py schedule_subscription_expiry --limit 200` and `python manage.py schedule_subscription_renewals --limit 200` with that environment's credentials. Live cron and provider-side payment verification were outside this local run.
