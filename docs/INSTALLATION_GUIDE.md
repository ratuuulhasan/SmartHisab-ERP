# Install 1.0.0-rc.3 for evaluation

For a Phase 22.3 or later checkout, also configure [MFA_MASTER_KEY](MFA.md) before running Django, install the updated requirements and apply authentication.0002_mfa. The historical rc.3 package predates MFA.

Use a private, isolated environment with synthetic records. A shared host needs separate authorization. Never point tests at a customer database.

## Verify the package

Obtain the expected SHA-256 from the release owner through a trusted channel. Verify it **before** extraction. On Windows use `Get-FileHash SmartHisab-ERP-1.0.0-rc.3.zip -Algorithm SHA256`. On Linux use `sha256sum -c SmartHisab-ERP-1.0.0-rc.3.zip.sha256` from the directory containing both files. A checksum alone does not authenticate the publisher. Extract into a new private directory. Work in the directory containing manage.py.

## Local evaluation

1. Install Python 3.13, PostgreSQL, libpq and matching PostgreSQL command-line tools. Create a dedicated database and role with schema creation rights in that database only. Do not use a database superuser for application traffic.
2. Create a clean environment. On Linux run `python3.13 -m venv .venv` and `. .venv/bin/activate`. On Windows use `py -3.13 -m venv .venv` and `.\.venv\Scripts\Activate.ps1`.
3. Run `python -m pip install -r requirements.txt` then `python -m pip check`. Resolve all mismatches before continuing. Development test tools use requirements-dev.txt separately.
4. Supply PGHOST, PGPORT, PGDATABASE, PGUSER, PGPASSWORD and an isolated DJANGO_SECRET_KEY through private environment injection. Use loopback and a dedicated database for development. Set DJANGO_SETTINGS_MODULE to config.settings.development only for local use. [.env.example](../.env.example) lists variables. Creating an environment file alone does not load it. Local email is written to .local-mail. Keep it private.
5. Confirm the target and inspect the plan. On a fresh database only, run the remaining lines after approval.

```bash
python manage.py check
python manage.py migrate --plan
python manage.py migrate --noinput
python manage.py migrate --check
python manage.py createsuperuser
python manage.py runserver 127.0.0.1:8000
```

6. Open the root page. Anonymous visits to /app/ and /platform/ should prompt for login. Sign in with the dedicated test administrator and follow the [operator guide](SUPER_ADMIN_MANUAL.md). A fresh installation has no authorized real offers or customer activity. Do not invent sales or enable real providers.

## Independent regression

Use a clean development environment with requirements-dev.txt and PostgreSQL tools on PATH. Run `python scripts/check_postgres.py --audit`. The additional `--rollback` check requires a full Git checkout containing the historical Phase 12 revision used in scripts/check_postgres.py. The source ZIP has no Git history. For browser acceptance install the locked QA dependencies with `npm ci --prefix scripts --ignore-scripts`, provide Node 24 or newer and set CHROME_BIN to Chrome. Run `python scripts/check_browser.py`. For the bounded local benchmark run `python scripts/check_postgres.py --performance` separately.

## Authorized hosting

Do not expose the development server. Use [cPanel installation](CPANEL_DEPLOYMENT.md) and the [production checklist](PRODUCTION_DEPLOYMENT_CHECKLIST.md). Replace historical example paths with the exact private candidate paths. Production requires verified PostgreSQL TLS, SMTP, separate static and protected media directories, HTTPS and Passenger. Stop on configuration errors. Never resolve them by weakening validation.
