# SmartHisab ERP

## Product catalogue

Publish a package edition with the catalogue feature and select a workspace covered by that edition. Grant staff product viewing and the relevant editing, pricing, cost, label or import permissions. In Catalogue setup, add a unit before creating the first product. Variable products use configurable options such as size or colour. Print Code 128 or QR labels through the browser, or download a CSV/XLSX template to validate up to 500 new-product rows without applying changes.
## Platform setup

After migrating, create a platform administrator with `python manage.py createsuperuser` and sign in at `/platform/`. Publish a package with its features, limits, trial/grace days, currency and cycle prices. Select its trial in Platform settings to start new businesses automatically. Earlier Phase 01 businesses retain their access on a private legacy edition. New businesses without a trial can still open their billing page and request an invoice.

The owner selects Subscription and support from their workspace, requests an invoice, then submits a manual payment reference. A separate administrator verifies the receipt against external evidence. Owners can also schedule renewal invoices, open support tickets and grant time-limited summary access. Cron commands are documented in the [deployment guide](docs/CPANEL_DEPLOYMENT.md).

Commercial subscription ERP for independent businesses with multiple branches and warehouses. Phase 01 provides email accounts and tenant workspaces. Owners manage roles, membership and locations from the workspace.

## Getting started on Windows

From the repository root, use the project interpreter directly. To recreate it with a compatible Python installation, run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
git status --short --branch
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ and choose Create account. Local development writes email to the ignored .local-mail directory; open the setup link there, sign in, then create a business and branch. A second user registers separately; the owner can assign their email a role and branches. Only the local development profile uses file-based email.

On POSIX use `python3.13 -m venv .venv` and `.venv/bin/python`. Install libpq accessible to the Python process. For PostgreSQL development export PGDATABASE, PGUSER, PGPASSWORD, PGHOST and optionally PGPORT. With PGDATABASE unset, development uses SQLite. Production reads the variables in .env.example from the environment, requires PostgreSQL with verified TLS and uses STARTTLS SMTP. Supply the trusted database root certificate via libpq configuration.

Read the [current status](docs/PROJECT_STATUS.md), [handover](docs/HANDOVER.md), [phase gates](docs/ROADMAP.md) and [task backlog](docs/TASKS.md). Product scope is in the [SRS](docs/SRS.md) and [feature catalogue](docs/FEATURES.md).
