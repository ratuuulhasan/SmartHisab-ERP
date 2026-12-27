# UI-33.17 · First release scope and evidence

UI-33.26 · [Current first-release gap review](UI_33_FINAL_READINESS.md) reconciles all original status groups and Phase 22 priorities. Pilot HOLD.

UI-33.25 · [Local practice session](UI_33_DEVICE_SESSION.md) for D.3 and 38.3. Obtain separate supervised results before closing either requirement.

Decision on 2026-12-27. The owner selected BDT and Asia/Dhaka, manual subscription payments verified by the platform operator, and no WooCommerce or courier offer in this release. This does not change shop POS tenders or authorize a pilot. Keep fixtures in isolated development only.

Implementation contract: reuse ENABLE_PROVIDER_SIMULATIONS, already false for production. Require it for subscription sandbox discovery, provider notifications, callbacks, reconciliation work and operator presentation even when test credentials are present. Preserve manual verification, messaging and old records. No database change. Exercise existing manual billing, disabled adapters, tenant guards and simulated provider workflows on disposable PostgreSQL.

## Disposition of the 11 remaining UI criteria

The [20 original partials](UI_33_PARTIALS.md) now have 10 locally accepted criteria (9 previous plus 1 scope decision), 5 still required and 5 deferred. Keep the historical inventory unchanged. The following IDs belong to the UI inventory, separate from Phase 22.

|ID|State|Owner and evidence required|
|---|---|---|
|38.2|Accepted locally|Product owner confirmed [currency and clock boundary](UI_33_BUSINESS_DATE.md). Any additional currency or zone requires fresh posting, rounding and cutoff tests.|
|J.2|Required, blocked|Operations needs written staging authorization and an isolated Python/PostgreSQL host. Record Passenger startup, TLS, private media denial, cron runs and rollback to the previous build.|
|39.3|Required, blocked|On that host, operations must restore an encrypted backup into isolation, verify database, media, posting and sequences, compare actual recovery time and lost interval to agreed RTO/RPO, rehearse cutover. [Local drill](UI_33_RECOVERY.md).|
|08.2|Required, partial|Operations and security must deliver a synthetic alert to the intended recipient, confirm recovery, limited access, redaction and log expiry on the target. [Local coverage](UI_33_MONITORING.md).|
|38.3|Required, partial|QA can run the [physical device sheet](UI_33_DEVICE_CHECKS.md) independently on an Android phone and shop laptop with isolated fixtures. Record device, language, layout, focus, cancellation and failures.|
|D.3|Required, partial|After device checks observe a consenting first-time owner using the [task sheet](UI_33_FIRST_OWNER.md) without coaching in a test shop. Record assistance and receipt, stock and payment outcomes.|
|F.2|Deferred|Payments team needs merchant approval and documented sandbox checks for SSLCommerz and aamarPay.|
|05.3|Deferred|After F.2 verify amount, currency, replay, reconciliation and exactly-once subscription renewal before enabling automated checkout.|
|33.1|Deferred|Integrations team needs an authorized isolated WooCommerce store and transport verification for products, variations and stock.|
|33.2|Deferred|After 33.1 prove order mapping, retry safety and reconciliation against that store.|
|36.2|Deferred|Require approved merchant/courier scope and provider sandbox evidence. No courier or delivery offer.|

F.3 (automatic mobile provider integration) was separately missing in the original inventory. Keep it outside this release. No live merchant credentials are needed for manual subscription verification.

## Release decision · NOT READY · pilot on hold

Before a pilot, attach dated, redacted evidence with build ID, environment, reviewer and result. Keep sensitive records outside Git. Review both languages of published CMS pages, prices, plan descriptions and sales materials on the actual target. Remove deferred promises and verify disabled routes and workers with production settings. Only an authorized operator may approve an independently matched manual payment. Check wrong reference, rejection, duplicate approval, receipt, expiry and renewal against the settlement record.

The [Phase 22 tracker](PHASE_22_ISSUE_TRACKER.md) last recorded 12 unresolved on 21 December. Its counts overlap this work. No independent closure here. Keep all seven high gates open pending review.

- F05 security and tenant access, including independent JSON v2 export review P22-08-R1A and explicit review of optional MFA risk.
- F07 independent finance review of journals, stock, returns, card fees and reconciliation.
- F11 approved workload budgets and target-host performance evidence.
- F01 deployment, legal policies, retention, licenses and support contacts.
- F03 disaster recovery, export and private media evidence.
- F02 manual billing and independent confirmation that excluded integrations stay unavailable.
- F15 [pilot entry, daily checks and exit](pilot/ACCEPTANCE.md). Obtain separate authorization before enrollment. Proposed five consecutive reconciled trading days per store, zero unexplained differences, no open critical/high incidents, owner, finance, security and operations sign-off. Then reassess release.

UI-33.18 · [Access and export evidence pack](UI_33_EXPORT_REVIEW.md) prepared for P22-08-R1A. Independent review remains external. No deployment or enrollment authorized.

UI-33.19 · [Owner portability](UI_33_OWNER_PORTABILITY.md) adds four scoped tables for independent review. No change to the five external UI criteria or pilot gate.

UI-33.20 · [F07 worksheet and local results](UI_33_FINANCE_REVIEW.md) available. Independent finance acceptance remains open.

UI-33.21 · [F11 API and export performance](UI_33_API_REVIEW.md) verified locally. Hosted capacity and external client lifecycle remain open.

UI-33.22 · [Local package rehearsal](UI_33_HOSTING_REVIEW.md) complete. No change to J.2, 39.3 or 08.2 hosted evidence requirements.

UI-33.23 · [Local encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) matched the synthetic cutoff. 39.3 still needs offsite custody, representative hosted recovery and signed objectives.

UI-33.24 · [Manual payment and refund review](UI_33_BILLING_REVIEW.md) verified locally. F02 still needs independent statement reconciliation and published offer checks.

## Local verification · 27 December 2026

- Baseline python scripts/check_postgres.py --release-gates passed 81 tests in 90.29 s.
- First --release-scope run passed 80 with one missing import in the new pricing test. Corrected the test import. Rerun python scripts/check_postgres.py --release-scope passed 81 in 89.95 s. Django system checks clear and no model migration drift. Suites overlap and differ in scope.
- python -m scripts.ui_inventory --check passed. Matched all 20 historical partial IDs and 11 roadmap IDs and checked local links. No new browser, device, merchant, hosted or human acceptance run.
