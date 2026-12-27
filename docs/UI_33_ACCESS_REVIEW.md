# UI-33.27 · Tenant access and private data review

28 December 2026 · Runtime baseline 04c5d73 · P22-08-R1A · **Independent sign-off pending. F05 partial, F03 blocked. Pilot HOLD and commercial release NOT READY.**

This is an engineering regression on local synthetic shops. No independent assessor, host or customer session was supplied. There is no approval for production testing. No runtime permission, MFA, model, migration or export format changes.

## Scope and reproduction

From the project root with the project virtual environment and PostgreSQL tools on PATH, run `python scripts/check_postgres.py --access-review`. Use only the disposable loopback runner. The command runs Django checks, migration drift detection and the export review plus tenant, identity, MFA and API tests. The delivery tests use PostgreSQL transactions and separate connections. Reuse the [export review](UI_33_EXPORT_REVIEW.md), [portability specification](UI_33_OWNER_PORTABILITY.md) and [field inventory](UI_33_EXPORT_FIELDS.csv).

|Boundary|Expected behavior and evidence|
|---|---|
|Owner eligibility|tests/test_export_review.py checks an unrelated owner, a platform-only account with a verified session, an inactive membership, the wrong selected shop and a staff role with all grants. Require denial, no attachment and no successful workspace.export event.|
|Same owner, two businesses|Switch the active business in one session. Reject the previous shop's URL. Compare the selected branch, warehouses, staff email, role and both access lists to the fixture. Require one attributed audit per successful download. Exercise buffered and spooled files.|
|Revocation|Revoke membership or cancel the subscription on another connection after snapshot preparation and before the delivery lock. Require denial without private content or export audit, and close the rejected spooled response. This covers a specific ordering before delivery. It cannot recall bytes already transmitted.|
|Private payment data|tests/phase22_acceptance.py compares pending, verified and rejected payments. Only rejected payments include a customer-facing reason. Operator proof bytes, proof hash and confirmation notes stay out of owner downloads. Independently check the operator proof route and audit.|
|Entitlement and related records|tests/test_owner_portability.py covers four added projections. Expired read and export are separate policies. Ticket replies and images can be in authorized exports. Check scope, audit and retention separately from backup access.|
|Branch, warehouse and API|tests/test_tenants.py, test_warehouse_access.py, test_reporting.py and test_api_review.py cover switching, stale assignments, both transfer ends, queued work, scoped reports and paginated inventory. These cases do not exercise every route or role combination.|
|Identity|tests/test_identity.py and test_mfa.py cover authentication, CSRF, throttling, enrollment, replay, recovery, reset and changes to privileges. Password-only privileged access remains possible under the agreed optional policy.|

## Decisions still needed

1. **High · F05** — A privileged user without a factor or an applicable mandatory business policy can authenticate with a password. The current policy is deliberate. Require an independent risk decision, including operator enrollment, recovery custody and review of privileged access before pilot. Do not change this policy through a test fixture.
2. **High · F05/F03** — The field inventory has 72 direct business filters, 21 other scopes including related records and primary key, and 28 excluded models. A matching schema does not prove safe content. Review all 93 projections and the separate legacy fields, especially nested correction data, free text, membership email, payroll, support attachments and reviewer IDs. Decide permitted use, retention and deletion for downloaded copies. No raw customer exports belong in Git.
3. **High · F05** — On an authorized isolated host confirm private cache behavior through the actual proxy, session expiry, role revocation, back navigation and denial of direct private files. No host was available. Keep evidence references redacted. The local response headers alone cannot establish what a proxy stores.
4. An independent security reviewer should reproduce the cases from a clean checkout, record the exact commit and tool versions, document any exceptions and complete the [reviewer record](UI_33_EXPORT_REVIEW.md). Data operations must evaluate F03 separately, including hosted recovery. Do not use these counts as independent approval.

## Local results

Windows with PostgreSQL 19.0, Python 3.13.17, Django 5.2.20 and pytest 9.2.0. Initial run 123 passed in 156.92 s. Expanded run **125 passed in 162.94 s**, exit 0, no skips, Django checks clean and no migration drift. Counts overlap. Both clusters shut down. No browser, external provider or deployed server involved.

Eight additional cases relative to the previous export test file passed. All four unauthorized principals were denied. Cancellation after preparation prevented both delivery modes with no successful export event. Switching shops returned only the expected membership and assignment lists, with exactly two successful events attributed to the correct owner and businesses. No new disclosure was observed in the tested cases. The field inventory was compared to generated schema metadata, not exhaustively populated across all 93 projections.

|Test source (selected cases only)|Passed|
|---|---:|
|phase22_acceptance.py|10|
|test_export_review.py|12|
|test_owner_portability.py|8|
|test_tenants.py|15|
|test_identity.py|4|
|test_mfa.py|11|
|test_api_review.py|5|
|test_warehouse_access.py|8|
|test_reporting.py|15|
|test_recurring.py|10|
|test_shop_wallets.py|9|
|test_overview.py|9|
|test_release_gates.py|1|
|test_subscriptions.py|4|
|test_support_analytics.py|1|
|test_manual_checkout.py|3|
