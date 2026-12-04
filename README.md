# SmartHisab ERP
Commercial subscription ERP for independent businesses with multiple branches and warehouses. Phase 00 establishes requirements and engineering contracts. The application entry point and initial migrations are scheduled for Phase 01.

## Getting started on Windows

From the repository root, use the project interpreter directly. To recreate it with a compatible Python installation, run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
git status --short --branch
```

On POSIX use `python3.13 -m venv .venv` and `.venv/bin/python`. Use PostgreSQL for shared deployments and database integration tests. Keep development credentials in the process environment or a private local configuration. A production profile must fail startup on missing required settings.

Read the [current status](docs/PROJECT_STATUS.md), [handover](docs/HANDOVER.md), [phase gates](docs/ROADMAP.md) and [task backlog](docs/TASKS.md). Product scope is in the [SRS](docs/SRS.md) and [feature catalogue](docs/FEATURES.md).
