# Project status · 2026-12-05
Phase 03 is complete through P03-002. The catalogue, scoped pricing, browser labels and import previews are available. No active task or failing test remains at the phase boundary. P04-001 is pending separate authorization.

- PostgreSQL 19.0 passed 50 tests in 29.38s, including concurrent duplicate SKU creation. The upgrade preserved both earlier businesses, memberships, branches and suspension. Catalogue migrations 0001 and 0002 applied. No migration drift.
- SQLite passed 42 tests in 27.32s. Eight backend-specific tests were skipped. Both catalogue migrations are applied in the development database. Django and pip checks passed.
- Chrome created a product, generated A4 and 58 mm PDFs and decoded the Code 128 and QR images in print layout, preserving leading zeros. Physical printer and scanner verification remains under K-003.
- Full import application, inventory quantities and accounting posting remain scheduled for later phases. The local Phase 03 acceptance has no blockers.

## Earlier baseline
Phase 02 is complete through P02-002. During recovery the last commit was bc07709. Subscription implementation and three locally applied migrations were present while the handover still described Phase 01. The terminal result from the interrupted process was unavailable, so both suites were rerun.

## Phase 02 acceptance

- PostgreSQL 19.0: 40 passed in 29.32 seconds. The upgrade fixture preserved two Phase 01 businesses, their membership and branch records and the suspended status. Independent connections verified the final quota slot and duplicate receipt settlement. All migrations applied; no migration drift.
- SQLite: 33 passed, 7 PostgreSQL-only tests skipped in 24.83 seconds. Subscription migrations 0001–0006 applied incrementally. Django system check and pip check passed.
- Chrome: login, business selection, assigned branches, foreign switch rejection and owner renewal invoice creation passed against a disposable workspace.
- Completed modules: operator portal, business administration, package revisions and configurable terms, trials, subscription quota/entitlement enforcement, manual billing, scheduled renewal invoices, grace/expiry transitions, owner export policy, support tickets/grants, announcements, branding and maintenance.
- Current failures and Phase 02 blockers: none. Remaining work starts at Phase 03. Next exact task is P03-001, beginning with tenant-scoped categories, brands, units and variant constraints after phase authorization.

## Prior phase
Phase 01 completed through P01-002. Completed scope: Django environments, custom email identity, registration/login/reset/logout, session API, active memberships, verified business/branch selection, business and location management, tenant roles, assignment/revocation, scoped permissions and access events. The posting service contracts are design deliverables. Financial and inventory posting will be implemented in Phase 04.

## Acceptance evidence
- Fresh PostgreSQL 19.0 cluster, SCRAM login and isolated non-superuser database owner. All migrations applied, migrate --check passed, makemigrations --check --dry-run reported no changes. 21 tests passed.
- Local SQLite migrated. 17 tests passed; four direct PostgreSQL constraint tests skipped. Current test failures: zero.
- Headless Chrome exercised login, owner workspace selection, assigned branch visibility and rejection of a second business ID, preserving the original session scope.
- pip check and Django development system checks passed. Production check --deploy returned security.W021 for disabled HSTS preload. See K-005.
- Migrations: authentication/0001_initial; tenants/0001_initial, 0002_scope_constraints, 0003_accessevent; built-in auth, sessions and contenttypes migrations.

SMTP delivery and cPanel host acceptance require staging.
