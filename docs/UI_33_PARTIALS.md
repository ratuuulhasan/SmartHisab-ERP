# UI-33 · Original partial features · 2026-12-25

Scope is the 20 rows whose UI-31 status equals Partial in [the historical inventory](UI_31_FEATURES.csv). Counts in that snapshot stay unchanged. F.3 started as Missing and remains separately tracked in [UI-32 gateways](UI_32_GATEWAYS.md). Local verification covers only the named criterion. No merchant, hosted recovery, human pilot or release sign-off.

[UI-33.17 decision](UI_33_RELEASE_ROADMAP.md) · 10 local, 5 required with external evidence pending, 5 deferred. Verification entries below reflect their original dates.

## Local work

|ID|Criterion and evidence|Acceptance boundary|
|---|---|---|
|01.3|Already verified locally in [UI-32.4](UI_32_HEALTH.md), apps/subscriptions/health.py and tests/test_platform_health.py|Private operator health display. Missing observations remain unknown. No fresh host evidence inferred.|
|34.3|tests/test_engagement.py public listing matrix, publication filters and tenant pages|Scope listings, product and variant by publication. Toggle prices on/off across visible/hidden and active/retired, each with all, matching, alternate and unknown categories. Preserve spaces and escaped labels. Reject NUL and overlong filters. Verify cancellation, unpublished sites, unrelated branch, tenant and page two.|
|09.3|tests/test_overview.py, scripts/browser_smoke.mjs, templates/shop_dashboard.html|Gross profit in BDT comes from the existing Gross margin row. A 10 sale with 4 product cost and 2 rent yields 6 gross and 4 net. A half return without rent leaves 3 gross. Dues are closing balances. Compare yesterday for today only. Exercise owner, full branch books reader with and without trade/POS, no books, limited warehouse and cancelled account.|
|06.3|[UI-33.2 maintenance](UI_33_MAINTENANCE.md), tests/test_maintenance.py|Local pause and resume, operator controls, callbacks and queues. No guarantee of complete system quiescence.|
|22.3|[UI-33.6 stock loss controls](UI_33_LOSSES.md), tests/test_stock_losses.py|Explicit damage and expiry, exact tracked lots, approval, issue cost, loss report and journal tie-out verified locally. No historical inference.|
|07.3|[UI-33.7 provider settings](UI_33_CONFIGURATION.md), tests/test_platform_health.py|Operator-only presence and status checks. Keep credentials outside the UI. No live verification implied.|
|I.3|[UI-33.10 retention](UI_33_RETENTION.md), tests/test_retention.py|Monthly active-paid comparison, suspension, return and distinct renewals verified locally. Missing history may affect estimates.|
|30.3|[UI-33.11 history](UI_33_TIMELINE.md), tests/test_customer_timeline.py, tests/test_staff_production.py|Customer segments and scoped activity history verified locally. Current consent revision gates messages.|
|25.3|[UI-33.5 wallets](UI_33_WALLETS.md) and [UI-33.14 cards](UI_33_CARDS.md)|Manual merchant balances, owner-confirmed deposits, fees and capped refunds verified locally. No external verification.|
|38.2|[UI-33.13](UI_33_BUSINESS_DATE.md) and owner decision on 27 December|BDT and Asia/Dhaka only. Local midnight and exchange checks apply within this scope.|

## Open work in priority order

Priority indicates work order and dependency, not an assertion of a confirmed incident. Each source ID is the task key.

|ID|Priority and state|Evidence and next acceptance check|
|---|---|---|
|39.3|P1 blocked on host|[UI-33.3 local drill](UI_33_RECOVERY.md) matched all fixture tables, sequences and media, measured the cutoff gap and verified posting. Full encrypted recovery, timing and cutover on authorized hosting remain open.|
|J.2|P1 blocked on staging|scripts/rehearse_staging.py provides a local drill. Obtain host authorization and verify Passenger, TLS, cron, failure rollback and restore.|
|08.2|P1 partial|[UI-33.4](UI_33_MONITORING.md) verifies local trace, redaction, queue warnings, clear counts and health slots. Confirm recipient routing, retention and access controls on the target host.|
|38.3|P2 partial|[UI-33.8](UI_33_LANGUAGE.md) and [UI-33.15](UI_33_DEVICE_CHECKS.md) cover local validation, touch and keyboard cancellation, focus and explicit discard. Verify on physical Android and shop laptop before closure.|
|D.3|P2 partial|[UI-33.9 setup](UI_33_SETUP.md) and [UI-33.16 checkout](UI_33_FIRST_OWNER.md) verified locally. Use the observation sheet with a first-time shop owner before closing.|

## Deferred from first release

No production operation or advertising. These five require new scope approval and their own verification.

|ID|Priority and state|Evidence and next acceptance check|
|---|---|---|
|05.3|P1 blocked on merchant|tests/test_subscription_sandbox.py covers local lookup. Require F.2 evidence plus reconciliation, renewal and duplicate callback acceptance before live activation.|
|F.2|P1 blocked on providers|SSLCommerz and aamarPay fixtures only. Verify successful, failed and mismatched settlement with approved sandbox profiles and provider approval.|
|33.1|P3 blocked on test store|[UI-33.12](UI_33_WOO.md) verifies local size-specific refresh and stable mappings. Test product, variation and stock round trips with credentials on an isolated store.|
|33.2|P3 blocked on 33.1|[UI-33.12](UI_33_WOO.md) checks local retry and missing variation review. Verify real test order ingestion, mapping conflicts, idempotent retries and reconciliation on that store.|
|36.2|P3 blocked on scope and providers|tests/test_integrations.py uses merchant and courier fixtures. Delivery stays excluded. Require approval and sandbox evidence before expanding scope.|

## Verification

Run python scripts/check_postgres.py --ui33, python scripts/check_browser.py and python -m scripts.ui_inventory --check in the configured environment. The first two use disposable local data. No schema, new grants, accounting posting or deployment changes.

PostgreSQL 32 passed in 37.24s, Django check clean, no migration drift. Chrome passed 62 checkpoints including the posted overview at 320, 390, 768 and 1366 px. Inventory validated 1504 controls, 145 routes and 119 models. Local criteria met for 01.3 (prior evidence), 09.3 and 34.3. UI-33.2 adds 06.3 for the defined local scope. 16 remained open at UI-33.2. UI-33.6 closes 22.3 locally, leaving 15 open including the partial 25.3 card scope. UI-33.7 closes 07.3 locally, leaving 14 open. UI-33.10 closes I.3 locally, leaving 13 open. UI-33.11 closes 30.3 locally, leaving 12 open. UI-33.14 closes 25.3 locally, leaving 11 open. No commercial approval.
