# Phase gates

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

## P22-06 boundary

Local remediation and external acceptance are tracked separately in [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md). Hold at Phase 22.6 while the seven P0 gates remain open. Require separate deployment and pilot authorization.

P21-01 · Commercial review recorded in [the release report](COMMERCIAL_RELEASE_REPORT.md). Preparation of an archive is independent of pilot, commercial or deployment authorization.

P20-01 covers [controlled pilot preparation](PILOT_TEST_PLAN.md) only. Actual enrollment, execution, exit review and commercial approval have separate gates.

P18-01 · 2026-12-14 · Local hardening checks complete. **NOT READY**. [Security review](SECURITY_AUDIT.md) and [load measurements](PERFORMANCE_REPORT.md) record 223 PostgreSQL tests and 23 Chrome workflows passed. Both measured runs completed 800 requests each with zero HTTP errors after fixing benchmark connection retention. Updated 100-client p95 was 5.75 s with ten processing slots. W005 and W021 remain. All 13 open audit items including seven P0 gates carry forward. Next P16-08 requires the warehouse grant matrix and revocation tests.

## Phase 16 · NOT READY · 2026-12-13

Track Phase 16 fixes against [the remediation register](FINAL_FIX_TASKS.md). Parent acceptance depends on all listed tests and external evidence. Next P16-08 under F05. Agree the warehouse access matrix, including unassigned staff, existing grants, transfers and owner access. Verify revocation across branch views, APIs, exports and queued jobs. Do not deploy or enroll customers.

P14-09 acceptance details and metric definitions are in [Support and analytics](SUPPORT_ANALYTICS.md). P14-10 has separate local and hosted acceptance gates. See [release checklist](RELEASE_CHECKLIST.md) before requesting staging approval.

## Commercial website and portal

One bounded delivery per instruction. Local development can proceed on the Phase 13 source while staging and pilot gates remain open.

|Phase|Scope|Depends on|Acceptance|
|---|---|---|---|
|14.1|Public architecture and responsive layout|Existing authentication, branding, PostgreSQL and operator guards|Bilingual feature and industry guides, separate entry points, consistent trial availability, tenant denial and mobile navigation pass.|
|14.2|[Website CMS](WEBSITE_CMS.md)|14.1 and platform grants|Publish approved revisions, reject stale changes, sanitize assets, isolate drafts by language and audit changes.|
|14.3|Pricing, signup and provisioning|14.2, billing editions and identity|Compare approved offers, verify required contacts and provision a tenant exactly once under concurrency.|
|14.4|Onboarding wizard|14.3 tenant defaults|Persist twelve steps, validate access, skip and revisit optional work, reuse locations and resume safely. Verified locally in P14-04.|
|14.5|[Subscription checkout and manual payment](MANUAL_CHECKOUT.md)|14.3–4, billing snapshots and private evidence|Recompute fees and coupons, reject duplicate proofs and issue one receipt per verified payment.|
|14.6|[Automatic gateway adapters](SUBSCRIPTION_SANDBOX.md)|14.5 and provider documentation|Test amount, currency, signatures, retries and reconciliation in sandbox. Require provider acceptance before activation. Hosted checks tracked under K-034.|
|14.7|[Subscription portal and renewal](SUBSCRIPTION_PORTAL.md)|14.5 verified settlement, 14.6 sandbox isolation and entitlement policies|Verify owner scope, lifecycle, reminder deduplication, export, receipts, plan changes and cancellation. Keep K-034 independent of manual verification.|
|14.8|[Live demo and leads](DEMO_AND_SALES.md)|14.2–7 and consent policy|Isolate expiring demos, prevent external effects and verify reset, referral attribution and lead access.|
|14.9|Support and sales analytics|14.7–8, subscription events|Verify tenant tickets and private attachments. Reconcile documented SaaS metrics independently from merchant ledgers.|
|14.10|SEO, security and commercial verification|14.1–9, staging authorization and audit gates|Validate indexing boundaries, accessibility, providers, cron, recovery and release checklist before sign-off.|

## Core ERP

Each gate depends on its listed inputs and the preceding phase. Later roles and workflows extend the posting kernel introduced before purchase posting. A release candidate requires the full release checklist.

|Phase|Scope|Dependencies|Acceptance evidence|
|---|---|---|---|
|00|Repository baseline|Workspace access and supplied blueprint|Manifest, relative links, task references and environment probes pass.|
|01|Identity and tenancy|Phase 00 and owner instruction|Clean PostgreSQL migration, revoked membership, branch and two-business browser/API denial tests pass.|
|02|Platform and subscriptions|Identity, role and branch services|Concurrent quota requests respect limits; expiry enforces configured read/export policy; duplicate settlement credits once.|
|03|Products and prices|Tenant context and feature gates|Duplicate tenant SKU rejected; same SKU across tenants works; variant prices and printed codes resolve correctly.|
|04|Contacts, stock and buying|Products, tenant scope and approved posting contract|Receipt retry changes stock, AP and GL once; balance rebuild and concurrent receipt tests pass.|
|05|Sales and POS|Costed stock, balanced posting and open-item ledgers|Competing checkouts for last unit permit one sale; repeated key returns one invoice; shift, due and journals reconcile.|
|06|Corrections and transfers|Purchase/sale snapshots, eligible quantities and stock locks|Concurrent returns cannot exceed sold qty; transfer preserves total value; damaged return stays unavailable.|
|07|Books and statements|Posting kernel and immutable events from trading modules|Locked periods reject posts; debits equal credits; statements and subledgers reconcile on dated fixtures.|
|08|Reporting and data operations|Posted sources and scoped selectors|Tenant-filtered totals tie to journals; invalid imports identify rows; spreadsheet text stays inert.|
|09|Customer engagement|Contacts, sale/return activity and job infrastructure|Returns reverse earned benefits; concurrent redemption cannot overspend; private fields stay private.|
|10|External adapters|Outbox, posting idempotency and official provider specifications|Adapter sandbox fixtures cover signatures, duplicate events, failures and eventual reconciliation; document live verification status.|
|11|Industry extensions|Core product and transaction workflows|Enabled templates exercise applicable workflow end to end; other templates retain their baseline fields and access.|
|12|Hardening|Integrated scopes and representative PostgreSQL data|Production-backend evidence covers races and isolation; security/performance/recovery findings have owners and release disposition.|
|13|Release candidate|Phase 12 evidence and compatible staging hosting|Staging deployment checks, restore reconciliation and acceptance sign-off recorded. Live deployment needs explicit authorization.|
