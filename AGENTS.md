# Engineering instructions

Phase 14.10 uses explicit public page discovery. Keep indexing disabled by default, production canonical links pinned to the first configured host and trial verification enforced even before plans are published. Run the PostgreSQL audit with rollback and Chrome checks. Local evidence cannot certify a provider, live host, legal policy or commercial release.

Phase 14.9 keeps ticket images private to selected active owners and platform superusers. Preserve ticket and reply scoping, image normalization and download auditing. Publish help guides through the existing CMS. Keep platform collection and confirmed refund metrics independent of merchant ledgers. See docs/SUPPORT_ANALYTICS.md.

Phase 14.2 uses platform-owned website revisions. Route CMS writes through apps.website.services.change and the platform guard. Public readers may select published content and approved defaults only. Keep drafts, archived media and editorial history private. Preserve plain-text validation, template escaping, image normalization, version checks and transactional platform audit events. See docs/WEBSITE_CMS.md.

Phase 14 uses PostgreSQL throughout. Keep public content, authenticated workspace and operator navigation separate. Resolve entry points through public:home, workspace:home and platform:dashboard. Preserve existing scoped module URLs. Never expose tenant rows, support data, internal prices or draft content through public views. Public pages need bilingual keyboard and narrow viewport checks. Stop at each authorized subphase boundary.
Start each bounded task with git status, docs/PROJECT_STATUS.md, docs/TASKS.md, docs/HANDOVER.md and its governing contract. Preserve existing changes. Work within the authorized phase. Write down dependencies, acceptance checks and actual results. Update status, task list, decisions, issues, handover and changelog as applicable at each meaningful completion. Commit only with permission. Never reset history or deploy without authorization.

Use Python 3.12+ compatible with Django 5.2 LTS, DRF, Django templates and PostgreSQL. Use PostgreSQL for local development, tests and browser acceptance. Verify exact versions, security support and redistribution terms before introducing Python packages or browser assets. Keep a third-party inventory with release, license, upstream URL, notices and review date. Secrets belong outside version control.

Use a modular monolith. Resolve a verified membership and branch context for every tenant operation. Scope all related objects, admin actions, private media, jobs, queries, exports and input choices. Enforce grants, entitlement and current limits in services. Separate platform and tenant privileges. Use an initial custom User migration before dependent apps.

All posting goes through explicit atomic services. Use Decimal, stable lock order, idempotency, immutable ledgers, reversals and a durable job/outbox record. Keep external calls outside database transactions. Never publish a transactional module before its journal and stock effects reconcile. Run concurrent transaction tests against PostgreSQL using independent connections.

Use Django migrations, representative upgrade tests and real database-backed metrics. Every completed feature needs working models, validation, permissions, service, user workflow and tests as applicable. Record unverified integrations and hardware explicitly. Use original assets. Preserve bilingual accessibility, commercial licensing records and a cPanel deployment path with Passenger and cron.
