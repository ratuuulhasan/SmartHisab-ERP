# SmartHisab ERP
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
