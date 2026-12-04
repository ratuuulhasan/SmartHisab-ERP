# Engineering handover · Phase 01
The main branch contains the Phase 01 Django application. Development uses an ignored SQLite file by default. Production requires PostgreSQL and TLS. No live service was deployed. Use PROJECT_STATUS.md for counts and KNOWN_ISSUES.md for unverified hosting work.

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
.\.venv\Scripts\python.exe scripts/check_browser.py
.\.venv\Scripts\python.exe manage.py runserver
```

The optional browser check uses Node 22+ as a local Chrome test client. Production uses Python/WSGI. For the deployment configuration check, export .env.example variables in the process environment and run `python manage.py check --deploy --settings=config.settings.production`. For sandbox Git ownership errors, pass a per-command safe.directory for this specific trusted checkout (K-004).

## Next implementation step
Wait at the Phase 01 boundary. P02-001 begins with package/feature definitions, immutable plan versions, cycle prices and subscription state constraints. Integrate entitlement checks at the existing mutation services before exposing packages. Business.access grants in Phase 01 are tenant roles; platform privileges and subscription entitlements are separate boundaries.
