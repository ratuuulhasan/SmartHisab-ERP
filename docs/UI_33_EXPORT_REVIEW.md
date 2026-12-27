# UI-33.18 · Owner export and access review · 27 December 2026

UI-33.27 · Use [the expanded local access review](UI_33_ACCESS_REVIEW.md) and `python scripts/check_postgres.py --access-review` for the next independent assessment. Keep the reviewer record below unfilled until actual review.

**UI-33.19 update** · Review the [four added projections](UI_33_OWNER_PORTABILITY.md) on the current candidate. The current [field inventory](UI_33_EXPORT_FIELDS.csv) includes 93 projected and 28 excluded application models. For the original 89/32 snapshot and results below, use commit 4f7eba2. Independent approval remains outstanding.

**P22-08-R1A remains open under F05 and F03.** This is an engineering evidence pack for an independent reviewer. Pilot on hold and release not ready. Application source under review is b04a5c6. Use the commit containing this pack for the test runner, tests and inventory. No application or migration changes.

## Reproduce privately

Use a clean checkout of the candidate, project development dependencies, PostgreSQL tools on PATH and an isolated local test environment. Record git rev-parse HEAD, Python and PostgreSQL versions, run date, exit code and pytest node results. Do not attach credentials, real exports, proof images, cookies or customer identifiers. No real business or staging access is needed.

```text
git status --short
python scripts/check_postgres.py --export-review
```

The runner creates a temporary loopback cluster, runs Django checks, migration drift detection and named pytest cases, then stops it. Keep pytest output private and expect zero failures and skips. For inventory drift inspect the diff against [the reviewed field list](UI_33_EXPORT_FIELDS.csv) before accepting a new baseline. scripts/export_review.py reads model metadata and the table allowlist only. To inspect in a configured isolated Django environment run:

```text
python manage.py shell -c "from scripts.export_review import inventory; print(inventory())"
```

## What to verify independently

|Boundary|Code and test evidence|Required observation|
|---|---|---|
|Selected active owner|apps/subscriptions/views.py owner_business and export, billing.owner. tests/test_export_review.py and tests/phase22_acceptance.py|All staff grants still deny the full workspace download. Even another business of the same owner requires selection. Verify unrelated owner, inactive membership and platform-only account separately.|
|Payment projection|apps/subscriptions/portability.py SCOPES, FIELDS and download. tests/phase22_acceptance.py test_owner_payment_projection|Only selected invoice payments. Check pending, verified and rejected in both buffered and streamed responses. No proof, proof hash or approval note. Only a rejection exposes its customer-facing reason.|
|Operator proof|apps/subscriptions/views.py proof. tests/phase22_acceptance.py and tests/test_manual_checkout.py|Owner denied, authorized operator gets matching normalized bytes with no-store and one payment.proof_view event. Confirm least privilege and private media handling independently.|
|Last access check|tests/test_export_review.py test_revocation_between_snapshot_and_delivery|After the read snapshot, a separate connection commits membership revocation before lock acquisition. Check both response sizes, denial with no attachment, no successful workspace.export audit and closed prepared stream. This tests one scheduled order, not revocation after transmission starts.|
|Subscription and tenant|tests/test_subscriptions.py expiry matrix, tests/test_release_gates.py portable data test, tests/phase22_acceptance.py expired ticket matrix and tests/test_support_analytics.py private ticket test|Read and export policies vary independently. Cancellation denies download. Match permitted ticket and product files to synthetic fixtures, reject unrelated rows and check exactly one successful export audit.|
|Restricted staff reports|tests/test_reporting.py and tests/test_warehouse_access.py|Check loss of warehouse, role or subscription permission before report delivery. Check warehouse-scoped reports, transfers, replays and queued work separately from the owner-only full export.|

## Data decisions for F03

The [historical snapshot](PHASE_22_EXPORT_INVENTORY.csv) had 114 models. The new CSV covers 121 application models. 89 have direct table projections and 32 do not. These are counts of models, not a completeness or privacy score. The CSV excludes Django framework models. It maps direct columns and the conditional payment reason. It does not enumerate nested JSON keys or prove that all data in a column belongs in a download.

Seven additions since that snapshot:

- accounting.WalletEntry is projected. Confirm owner need for provider, reference, amount and fee.
- accounting.ExpenseSchedule, accounting.ExpenseDraft, trading.StockThreshold and pos.WalletRequest have no dedicated tables in this export. Decide whether owners need schedule, draft, alert and pending-payment history. Require a minimal approved field list, tenant joins, status tests and agreement on retention before any expansion. Keep raw request payloads, keys and digests private.
- subscriptions.BkashCheckout and subscriptions.HealthSample stay outside the owner export. Preserve the separation of provider and operations data.

Review legacy top-level business, branches, warehouses, roles, memberships (including email), branch_access and warehouse_access separately in views.export. Inspect free text and nested fields such as corrections.Request.payload, support replies, staff data, payroll and reviewer IDs. Decide what is necessary and permitted. A scoped JSON download cannot replace coordinated database and media recovery.

## Independent reviewer record · unfilled

- Reviewer and independence, date, exact commit, environment and redacted evidence reference ____________________
- Reproduce the tests, inspect allowlists and joins, independently compare two isolated tenants with distinguishable fixture records. Confirm negative responses and audit attribution. Findings, severity and retest IDs ____________________
- On authorized staging verify cache, back-navigation, proxy and session expiry, privileged access including optional MFA risk, private downloads and role revocation. Record host and evidence reference ____________________
- Record privacy and portability decisions, exceptions, owner and due dates ____________________
- Security and data operations decisions for F05 and F03 separately, signatures and date ____________________

Missing evidence or unexplained disclosure keeps the gate open. No hosted, merchant, physical device or customer acceptance is inferred. See [release roadmap](UI_33_RELEASE_ROADMAP.md).

## Local engineering evidence

Windows, Python 3.13.17, Django 5.2.20, pytest 9.2.0, PostgreSQL 19.0. First run 30 passed in 41.88 s. Expanded run 46 collected, 46 passed in 60.51 s, zero skipped. Runs overlap. Django checks reported no issues and no migration drift. No browser or live application tests in this pass.

|Suite or selected cases|Passed in expanded run|
|---|---:|
|tests/phase22_acceptance.py|10|
|tests/test_export_review.py|4|
|tests/test_warehouse_access.py|8|
|tests/test_reporting.py|15|
|tests/test_release_gates.py|1|
|tests/test_subscriptions.py|4|
|tests/test_support_analytics.py|1|
|tests/test_manual_checkout.py|3|
