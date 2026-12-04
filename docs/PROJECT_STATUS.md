# Project status · 2026-12-05
Phase 01 completed through P01-002. Completed scope: Django environments, custom email identity, registration/login/reset/logout, session API, active memberships, verified business/branch selection, business and location management, tenant roles, assignment/revocation, scoped permissions and access events. The posting service contracts are design deliverables. Financial and inventory posting will be implemented in Phase 04.

## Acceptance evidence
- Fresh PostgreSQL 19.0 cluster, SCRAM login and isolated non-superuser database owner. All migrations applied, migrate --check passed, makemigrations --check --dry-run reported no changes. 21 tests passed.
- Local SQLite migrated. 17 tests passed; four direct PostgreSQL constraint tests skipped. Current test failures: zero.
- Headless Chrome exercised login, owner workspace selection, assigned branch visibility and rejection of a second business ID, preserving the original session scope.
- pip check and Django development system checks passed. Production check --deploy returned security.W021 for disabled HSTS preload. See K-005.
- Migrations: authentication/0001_initial; tenants/0001_initial, 0002_scope_constraints, 0003_accessevent; built-in auth, sessions and contenttypes migrations.

Phase 01 blockers: none. SMTP delivery and cPanel host acceptance require staging. Phases 02–13 remain pending. Next task P02-001 starts after the owner's next phase instruction. First bounded step: define versioned package, feature, cycle price and subscription models and their constraint tests.
