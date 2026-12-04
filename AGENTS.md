# Engineering instructions
Start each bounded task with git status, docs/PROJECT_STATUS.md, docs/TASKS.md, docs/HANDOVER.md and its governing contract. Preserve existing changes. Work within the authorized phase. Write down dependencies, acceptance checks and actual results. Update status, task list, decisions, issues, handover and changelog as applicable at each meaningful completion. Commit only with permission. Never reset history or deploy without authorization.

Use Python 3.12+ compatible with Django 5.2 LTS, DRF, Django templates and PostgreSQL. SQLite is for local convenience. Verify exact versions, security support and redistribution terms before introducing Python packages or browser assets. Keep a third-party inventory with release, license, upstream URL, notices and review date. Secrets belong outside version control.

Use a modular monolith. Resolve a verified membership and branch context for every tenant operation. Scope all related objects, admin actions, private media, jobs, queries, exports and input choices. Enforce grants, entitlement and current limits in services. Separate platform and tenant privileges. Use an initial custom User migration before dependent apps.

All posting goes through explicit atomic services. Use Decimal, stable lock order, idempotency, immutable ledgers, reversals and a durable job/outbox record. Keep external calls outside database transactions. Never publish a transactional module before its journal and stock effects reconcile. Run concurrent transaction tests against PostgreSQL using independent connections.

Use Django migrations, representative upgrade tests and real database-backed metrics. Every completed feature needs working models, validation, permissions, service, user workflow and tests as applicable. Record unverified integrations and hardware explicitly. Use original assets. Preserve bilingual accessibility, commercial licensing records and a cPanel deployment path with Passenger and cron.
