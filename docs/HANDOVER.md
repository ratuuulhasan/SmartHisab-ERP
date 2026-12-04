# Engineering handover · Phase 00
Repository initialized on main in the originally empty workspace. The owner selected PostgreSQL and authorized verified updates to origin at https://github.com/ratuuulhasan/SmartHisab-ERP.git. The initial remote head/branch listing was empty. Phase 00 introduces no runtime endpoint, business module, schema migration or application dependency. The local .venv is ignored. No production resource was changed.

## Files in this baseline
Root: AGENTS.md, README.md, CHANGELOG.md and .gitignore. Under docs: SRS.md, FEATURES.md, ARCHITECTURE.md, DATABASE_SCHEMA.md, API_SPEC.md, BUSINESS_RULES.md, SECURITY.md, UI_GUIDELINES.md, TESTING.md, ROADMAP.md, TASKS.md, PROJECT_STATUS.md, HANDOVER.md, DECISIONS.md, KNOWN_ISSUES.md, CPANEL_DEPLOYMENT.md and RELEASE_CHECKLIST.md.

## Resume from the repository root
```powershell
git status --short --branch
git remote -v
git log -1 --oneline
Get-Content docs/PROJECT_STATUS.md,docs/TASKS.md
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
psql --version
pg_isready -h localhost -t 2
```

A separate Windows sandbox identity initialized Git. If Git reports dubious ownership, use the following command for this trusted checkout, substituting the required Git subcommand for status. This does not change global trust.
```powershell
$trustedCheckout = (Get-Location).Path.Replace('\', '/')
git -c "safe.directory=$trustedCheckout" status --short --branch
```

## Next authorized boundary
Wait for Phase 01 instruction. Then start P01-001: review and pin compatible packages and licenses, implement Django settings with custom identity in the first migration, and validate a clean PostgreSQL migration using a dedicated development/test database. No application credentials were supplied. Follow D-001 through D-007 and the posting contracts before implementing transactional features.

## Verification scope
The manifest, nine local documentation links, 14 roadmap gates, all 28 task IDs/states, 40 module entries and 25 functional requirements passed the PowerShell checks. Git confirmed the venv, local environment file and backup dump paths are ignored.

Manifest and internal links, phase/task references, ignore behavior and absence of runtime modules are Phase 00 checks. Python and pip were run via the project venv. The PostgreSQL check establishes listener readiness only. Django tests, PostgreSQL login, migration execution and deployment checks await their implementation phases.
