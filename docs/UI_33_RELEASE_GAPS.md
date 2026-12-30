# UI-33.39 · First commercial release decision

30 December 2026 · Reviewed 72b1621. **NOT READY. Pilot HOLD.** Retain the [agreed offer](UI_33_RELEASE_ROADMAP.md). No new exclusions or feature promises. The 13 audit findings, 150 UI criteria and 19 pilot reference slots overlap. Do not add them or infer a percentage complete.

## প্রথম রিলিজে কী থাকছে

বাংলাদেশি টাকা ও ঢাকা সময়। সাবস্ক্রিপশনের টাকা অপারেটর যাচাই করবেন। দোকানের বিক্রিতে কার্ড, বিকাশ ও নগদের হিসাব রাখা আলাদা বিষয়। অর্ডার ও ইনভয়েস থাকছে। স্বয়ংক্রিয় সাবস্ক্রিপশন পেমেন্ট, WooCommerce, কুরিয়ার ও ডেলিভারি এই রিলিজে নেই। বেতন ও উৎপাদন বাদ দেওয়া হয়নি। চূড়ান্ত যাচাইয়ের আগে এগুলো বিক্রির প্রতিশ্রুতি দেবেন না।

## Where software work may be needed

1. **Posted payroll and production corrections.** The review and production actions in apps/industry/operations.py post final documents. The reversal list in apps/accounting/forms.py covers ordinary financial entries and allocations. It does not include these two document types. Obtain the correction rules before implementing new flows. For payroll cover net funds actually returned, deduction liability, paid periods, separate commissions, replacement pay and two-person approval. For production cover original inputs, output already sold, exact cost, insufficient remaining units and locked periods. Do not add these to a generic journal reversal. Require linked compensating entries, stock and journal agreement, retry and concurrent tests before acceptance. If a documented manual process is proposed, finance and operations must demonstrate it end to end before relying on it.
2. **Inventory API and PDF scale.** apps/accounting/views.py pages inventory when a page is requested. Full responses remain available. apps/accounting/exports.py builds the PDF table in memory. Measure representative Bangla exports and identify legacy clients before changing defaults. If agreed limits fail, bound memory and queries, preserve compatible routes and remeasure. Prior [local capacity](UI_33_HOSTING_CAPACITY.md) at 100 sessions had 7.285 s p95 across 500 requests. No hosted capacity claim.
3. **Conditional work.** Browser session authentication is the default in config/settings/base.py. Do not offer external credentials without a separately scoped lifecycle and revocation review. Retain the owner's optional MFA decision pending risk assessment. Fix demonstrated findings from the following steps and rerun affected checks. No basis to promise zero remaining development.

## Disposition of the 13 findings

|ID|Priority|State|Evidence required before closure|
|---|---|---|---|
|F01|P0|Blocked|Authorized isolated PostgreSQL/cPanel target, Passenger, private routes, HTTPS, mail, cron, rollback and [legal and distribution review](UI_33_COMMERCIAL_VERIFICATION.md).|
|F02|P0|Blocked|Reconcile approved manual statements to invoices, rejections, refunds and renewals. Verify [manual-only billing](UI_33_BILLING_REVIEW.md) and both live languages. Deferred providers do not require live credentials for this offer.|
|F03|P0|Blocked|Independent [offsite restore](UI_33_BACKUP_MONITORING.md), key custody, export privacy and recovery time and loss targets.|
|F05|P0|Partial|Independent [security review](UI_33_SECURITY_HANDOFF.md), privileged MFA risk, tenant/warehouse revocation, proof, cache and print controls.|
|F07|P0|Partial|Independent [finance review](UI_33_FINANCE_HANDOFF.md) of entries, discounts, fees, VAT, tender balances and corrections.|
|F08|P2|Resolved by scope|Retain orders and invoices. Delivery remains excluded.|
|F09|P1|Partial|Finance signs dated balances, group definitions, stock age and expiry classification.|
|F10|P1|Partial|Deliver an alert and recovery to actual recipients. Verify log retention, redaction and job recovery.|
|F11|P0|Partial|Agree capacity thresholds, exercise authorized host and verify [API and PDF limits](UI_33_API_REVIEW.md).|
|F12|P2|Partial|HR and finance sign [payroll and material cost](UI_33_WORKFORCE_REVIEW.md), targeting, consent segmentation and correction procedures.|
|F13|P1|Partial|Physical Android and shop laptop, browser and printer/scanner evidence, both languages and a new owner session.|
|F14|P1|Partial|Verify remaining conditional controls and roles beyond the [tested fixtures](UI_33_ROLE_DEVICE_REVIEW.md).|
|F15|P0|Blocked|Signed independent reviews and separate written entry permission before the [pilot](UI_33_PILOT_ENTRY.md). Require actual reconciled customer days and a separate exit decision.|

## Historical UI reconciliation

[UI-31](UI_31_FEATURES.csv) remains unchanged. Of 150 criteria, 113 carried local verification. Ten prior partials and four missing criteria have subsequent local evidence or agreed scope. The resulting 127 are a historical evidence group only. They are not independently accepted.

- Eleven retained criteria still need evidence. Hosting J.2 and J.3, recovery 39.3, monitoring 08.2, messaging 32.3, signup delivery C.3, statements E.3, legal B.3, devices 38.3, labels 15.3 and first use D.3.
- Eight deferred criteria are 05.3, F.2, F.3, 33.1, 33.2, 33.3, 36.2 and 36.3. Four excluded are 19.3 and 24.1–24.3. See [earlier reconciliation](UI_33_FINAL_READINESS.md).

## Proposed work order, subject to authorization

|Phase|Deliverable and exit condition|
|---|---|
|UI-33.40|Decide correction workflows first. Implement approved gaps with regression tests, agree shop size, response time and recovery targets, then freeze a candidate.|
|UI-33.41|On an authorized isolated host verify deployment, restore, monitoring, mail, capacity and rollback. No production data.|
|UI-33.42|Independent security, finance, HR, legal, licensing, device and usability acceptance on the candidate. Close or explicitly resolve remaining findings and obtain written pilot approval.|
|UI-33.43|Run the controlled pilot with consenting shops. Agree duration before entry. Five consecutive reconciled days is a proposal. Stop on unexplained discrepancies or privacy incidents.|
|UI-33.44|Review signed evidence and outstanding defects against the exact build. Decide release, remediation or hold. No automatic deployment.|

These five work packages are a planning estimate. Findings, changes to the build and unavailable reviewers can require additional cycles. Sign-off cannot be generated from automated tests.

## Verification in this review

Ran `python scripts/check_postgres.py --release-scope` on an isolated temporary PostgreSQL cluster. 81 passed in 82.07 s. Django checks and pip check clean, no migration drift. Confirmed no changes to the packaging source paths between c5dbdc5 and 72b1621. A local consistency check matched all 13 tracker priority and status pairs, register coverage across 19 slots, 13 relative links and 150 distinct original criterion IDs. The first comparison hit a Windows pipe encoding mismatch and passed with an escaped separator. No real host, independent sign-off, payment or pilot evidence added.
