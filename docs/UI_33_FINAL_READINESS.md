# UI-33.26 · Commercial readiness and remaining work

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

28 December 2026 · Source 1267c75 · **Pilot HOLD · Commercial release NOT READY**

The agreed offer is BDT, Asia/Dhaka and operator-verified manual subscription payment. Shop POS wallet and card records are separate. No automatic subscription gateway, WooCommerce, shipping, courier or delivery promise. Do not publish a price or feature claim without checking both live-language revisions and plan entitlements. No deployment or customer enrollment in this review.

## What the counts mean

[UI-31](UI_31_FEATURES.csv) recorded 150 criteria across 40 areas and 10 cross-cutting groups. This is a comparison with subsequent evidence, not a new run of every scenario. The original file stays historical.

|Original category|Count|Disposition for this review|
|---|---:|---|
|Locally verified|113|Historical evidence retained. The static inventory checks test references. Two dynamic URL tags still require runtime coverage.|
|Partial|20|[Ten local decisions](UI_33_PARTIALS.md), five required below and five deferred under [the first-release scope](UI_33_RELEASE_ROADMAP.md).|
|Missing|5|08.3 [operator health](UI_32_HEALTH.md), 17.3 [receipt discounts](UI_32_PURCHASES.md), 29.3 recorded VAT by rate and 26.3 [monthly drafts](UI_32_RECURRING.md) have bounded local evidence. F.3 [native automatic payments](UI_32_GATEWAYS.md) deferred. No claim of statutory tax acceptance.|
|Unverified|8|15.3 physical labels, 32.3 hosted messaging, B.3 legal review, C.3 signup delivery, E.3 statement match and J.3 host operation need evidence. 33.3 and 36.3 provider acceptance stay deferred.|
|Excluded|4|19.3 and 24.1–24.3 shipment and delivery excluded by the owner.|

The five deferred partials are 05.3, F.2, 33.1, 33.2 and 36.2. Reopen them only with provider scope, authorization and sandbox evidence. Customer-facing messaging and printing must be tested on the intended channels and equipment or explicitly excluded before sale. Offline POS, AI and voice remain future work. No completion percentage follows from these counts.

## Work order and evidence needed

The [13 audit findings](PHASE_22_ISSUE_TRACKER.md) overlap the UI criteria. Eight are partial, four blocked and only F08 resolved by scope. All seven high-priority findings remain open. No independent sign-off is inferred from a test or this review.

|Priority and ID|Status|Next owner and acceptance evidence|
|---|---|---|
|P0 F05|Partial|Independent security reviewer checks [P22-08-R1A](UI_33_EXPORT_REVIEW.md) and [owner portability](UI_33_OWNER_PORTABILITY.md) against owner, staff and foreign tenants. Confirm private attachment and proof denial, API and warehouse scope, and document privileged optional MFA risk.|
|P0 F07|Partial|Accountant independently reproduces [finance worksheet](UI_33_FINANCE_REVIEW.md) with discounts, VAT, fees, returns, period controls, reversals, stock and customer/supplier reconciliations. Resolve every variance.|
|P0 F01|Blocked|Obtain isolated host and written authorization for J.2. Operations verify [Passenger, HTTPS, static/private files, cron, mail and rollback](UI_33_HOSTING_REVIEW.md). Obtain reviewed legal texts, retention, dependency licenses and actual support contacts.|
|P0 F03|Blocked|After J.2 demonstrate 39.3 on representative data in isolation. Recover encrypted database and media from offsite storage, validate access and agree recovery time and data loss limits. [Local rehearsal](UI_33_ENCRYPTED_RECOVERY.md) and F05 review are prerequisites.|
|P0 F11|Partial|Agree worker, latency, memory and throughput limits before authorized staging load. Measure mixed checkout, exports and large reports. Review [unbounded inventory, PDF memory and external API credentials](UI_33_API_REVIEW.md).|
|P0 F02|Blocked|Operator and independent reviewer compare [manual payment records](UI_33_BILLING_REVIEW.md) to authorized statements, including rejection, duplicates, refunds, renewal and expiry. Check both published languages and disabled provider routes and jobs.|
|P1 F09|Partial|Finance reconciles dated sources to reports, aging and expiry categories and approves definitions.|
|P1 F10|Partial|After J.2 exercise 08.2 [alert and recovery](UI_33_MONITORING.md) with intended recipient. Confirm log expiry, redaction, queue capacity and access.|
|P1 F13|Partial|QA records 38.3 on physical Android, shop laptop and desktop, both languages, touch, keyboard, browser and printed receipts/labels. Then D.3 with a consenting new owner using [isolated practice](UI_33_DEVICE_SESSION.md). Record assistance and failed steps.|
|P1 F14|Partial|QA maps untested actions and dynamic routes to allowed and denied roles. Check visible navigation, saved state and isolation with separate businesses and warehouses.|
|P2 F12|Partial|HR and finance accept monthly pay, two approvals, cash/bank liability, separate commission, BOM weighted cost and corrections before offering them.|
|P2 F08|Resolved by scope|Orders and invoicing only. Reopen before adding fulfillment.|
|P0 F15|Blocked|After entry review and separate authorization run [the pilot](pilot/ACCEPTANCE.md). Proposed five consecutive reconciled days per shop, no unexplained differences, no high or critical incidents and dated sign-offs. [Findings](pilot/FINDINGS.md) show zero observed customer days.|

Start with F05 independent review. F07 and device preparation can proceed separately. Hosted work waits for a named isolated target and explicit permission. Record build, environment, date, reviewer, expected versus observed results and retest decision. Keep customer data, statements, keys and screenshots with personal information outside Git.

## Current local checks

- `python -m scripts.ui_inventory --check` matched 1,587 control candidates, 148 routes including 30 API routes, 121 models and 150 matrix references. `python -m pip check` found no dependency conflicts. Neither check certifies runtime coverage, vulnerability status or license clearance.
- Compared the [previous package](UI_33_HOSTING_REVIEW.md) source 7794191 to 1267c75. The old archive predates the [refund fix](UI_33_BILLING_REVIEW.md) in apps/subscriptions/analytics.py. Use the refreshed local rehearsal artifact only for this revision. No release tag or deployment.
- Ran `python scripts/package_staging.py`, recomputed the digest and rehearsed the extracted archive per [staging procedure](PHASE_22_9_STAGING.md). 419 files, SmartHisab-ERP-staging-69128a6c93a7.zip, SHA-256 `69128a6c93a72f987bac5f7a099a99cd6ffee24dc43c521d3b3f9b4d0b8afbd2`. ZIP and checksum stay local.
- Disposable PostgreSQL TLS and role checks passed including hostname rejection. Migrations checked, 52 static files collected, ten cron commands exercised with empty queues, heartbeat recorded and runtime session writes rolled back. Deployment warnings **security.W005** (HSTS subdomains) and **security.W021** (preload) remain. Review domain ownership, HTTPS coverage and policy on target before considering either. No hosted Passenger, public HTTPS, scheduled execution or hosted restore was tested.
- `python scripts/check_postgres.py --release-scope` initially passed 80 with one 403 on the midnight overview. Login had been created on wall time before advancing to 23:59:59 Dhaka, exceeding the eight-hour session lifetime on early runs. Created the test login at simulated 23:59:59 before posting. The same session crossed midnight with both daily totals and replay assertions intact. Rerun **81 passed in 83.16 s**, clean Django check and no migration drift. No authorization, posting, migration or runtime changes.
- Checked the 13 priority/status pairs against the tracker, 20 partial IDs against the original catalogue, missing and unverified references and 22 internal links. Prior browser and recovery results were not rerun. This targeted review does not certify every button or all historical tests.
