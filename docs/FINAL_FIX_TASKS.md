# Phase 15 remediation register

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

## Historical findings

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md). Track as a child finding in [TASKS.md](TASKS.md). The original issue IDs are unchanged.

## Previous register notes

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

## Original remediation record

P22-05 · [Performance](PERFORMANCE_REPORT.md) measured locally from 68ead02. Average SQL per request fell from 20.2 to 15.6. With ten active slots and 100 queued or active sessions, p95 fell from 9122.0 to 8312.4 ms. Ten-session results varied. F11 High P0 remains open.

P21-01 · No additional closure. See [current release blockers](FINAL_KNOWN_ISSUES.md). F04 and F06 remain locally accepted.

P18-01 · F05 and F11 remain open. See [security acceptance](SECURITY_AUDIT.md) and [performance evidence](PERFORMANCE_REPORT.md). Confirm warehouse grants, operator MFA, hosted proxy policy, authenticated external client lifecycle, unpaged memory and load budgets.

## Phase 16 · NOT READY · 2026-12-13

F04 and F06 passed local acceptance. 13 of 15 audit items remain open, including seven P0 gates. F05, F07, F08, F10 and F11 have partial fixes. Earlier status and next-step entries below are historical.

Next P16-08 under F05. Agree the warehouse access matrix, including unassigned staff, existing grants, transfers and owner access. Verify revocation across branch views, APIs, exports and queued jobs. Do not deploy or enroll customers.

P16-07 · Label estimated churn and explain missing suspension history. 218 PostgreSQL tests passed in 206.13s and 23 Chrome workflows passed. No migration. Correlation, job alerts and platform load tests remain open. Parent P15-F10 remains open for outstanding acceptance.

P16-06 · Separate POS receipt permission and distinguish invoicing from delivery. Applied tenants.0004 locally. 218 PostgreSQL tests and 23 Chrome workflows passed. Existing seller rights preserved. Three paper formats enforce revocation. No new shipment workflow. Hosted controls and real printers remain unverified. Parents P15-F05 and P15-F08 remain open for outstanding acceptance.

P16-05 · Owner-approved customer group pricing through POS and returns. Applied trading.0004 locally. 46 PostgreSQL tests passed including cross-business rejection, staff denial, minimum, branch, quantity, promotion, stale total and original refund after reassignment. First run had one stale fixture write, corrected without relaxing validation. Parent P15-F06 locally verified for the specified scope.

P16-04 · Meter one unit per successful new POS sale across branches per coverage term. 54 PostgreSQL tests passed including contention, failed posting rollback, replay, collections, expiry and changed limits. No migration or historical backfill. Two provisional tests for a discarded sales freeze had fixture errors before the owner defined the billable event. Original billing tests restored. Parent P15-F04 locally verified for the specified scope.

P16-03 · Bound ledger API pages and recheck access after nonblocking report reads. 19 PostgreSQL ledger, reporting, accounting and contract tests passed. 31 rows split 25 and 6 with stable balances, full authorized export, 28 HTML queries and zero business row locks. Concurrent posting and revocation passed. No migration. Production load evidence remains open. Parent P15-F11 remains open for outstanding acceptance.

P16-02 · Independent immutable approval for closed shift variances. Local pos.0004 applied. PostgreSQL passed 31 variance, POS, accounting and correction tests including concurrent replay. Only the variance review portion is complete. No automatic financial adjustment. Parent P15-F07 remains open for outstanding acceptance.

P16-01 · Private responses use no-store by default. PostgreSQL passed 26 release, ledger, tenant and hardening checks. No migration. Proxy verification is open. Parent P15-F05 remains open for outstanding acceptance.

2026-12-13 · Baseline 6269e92 · All items were open at baseline. [Audit evidence](FINAL_AUDIT_REPORT.md)

F01 means P15-F01 throughout the audit. Numeric dependencies use the same prefix. P0 blocks customer exposure. P1 precedes acceptance of the affected workflow. P2 is conditional on advertised scope. Priorities are recommendations for planning. No remediation or deployment is authorized by this document.

|ID|Severity|Priority|Dependencies|Suggested owner|Acceptance criteria|
|---|---|---|---|---|---|
|P15-F01|High|P0|Written staging authorization and approved host|Release engineering and operations|Rehearse Python Passenger, PostgreSQL verify-full, static and private aliases, proxy source trust, HSTS decisions, secret rotation and all scheduled commands. Record missed-run recovery, email and SMS receipts. Require approved plans, localized legal policy and support contacts before enrollment. No real customers during rehearsal.|
|P15-F02|High|P0|01, merchant agreements, test credentials|Payments and integrations|Separate merchant and SaaS accounts. For each advertised provider demonstrate signed callbacks or verified status lookup, wrong amount rejection, retries, duplicate suppression and one settlement with statement reconciliation. Verify Woo product, variation, inventory conflict and order and courier sync with provider IDs. Keep unsupported adapters disabled and excluded from sales material.|
|P15-F03|High|P0|01, retention and recovery objectives|Data operations|Inventory all tenant tables, media and exports. Prove scoped portable export under expiry policy and exclusion of a second tenant. Restore encrypted off-host database and matching private files, verify hashes, stock and journal totals, time recovery and demonstrate rollback without losing new postings.|
|P15-F04|High|P0|Commercial definition of usage events|Subscriptions|Disable sale of unmetered quotas until one approved operation emits durable usage per term. Test contention, replay, plan changes and expiry, including no counter increase after rollback.|
|P15-F05|High|P0|Role matrix and approved access policies|Security|Test revocation across endpoints, exports, print and background jobs, branch and warehouse assignments, operator MFA and session expiry. Provide separate print authority where required. Apply private no-store to sensitive responses including ledger HTML and API. Verify cache and back-navigation behavior through staging proxy.|
|P15-F06|High|P1|Approved price precedence|POS and catalogue|Document group eligibility and minimums. Match authorized group, branch, quantity and promotion across preview, checkout, receipt and return. Reject unauthorized overrides and test conflicts.|
|P15-F07|High|P0|Finance-approved posting and tax rules|Finance and POS|Demonstrate independent variance resolution with a signed immutable history. Reconcile purchase discounts, input and output VAT, landed cost, partial returns and distinct tender accounts to finance-approved fixtures. Confirm recurring expense approval before posting. Obtain independent sign-off or formally exclude unsupported workflows.|
|P15-F08|Medium|P2|02 for remote tracking|Sales operations|Demonstrate address, packing, dispatch, failure, cancellation, tracking and reconciled fees. A saved cart linked to an invoice alone must never mark a shipment delivered.|
|P15-F09|Medium|P1|07 for tax and cost definitions|Reporting and inventory|Reconcile filtered expense, margin and due cards, supplier group statements, employee sales, aging and dead stock against dated movements. Test damage and expiry reason reports with cutoff and role checks.|
|P15-F10|Medium|P1|Event retention and privacy rules|Operations and platform|Capture actor, scope, object, result and request ID across representative successes and denials without secrets. Show failed-job health and alert recovery. Define churn cohort with historical suspension evidence or label the estimate. Load-test the platform summary.|
|P15-F11|High|P0|API consumers and agreed latency targets|API and database|Document bounded ledger pagination. With 31 rows and size 25 return 25 and 6 distinct rows in stable order. Keep authorized full exports separate. Measure memory and concurrent posting during reports. Reduce lock duration without exposing stale permissions. Verify API schema, authentication and private response headers.|
|P15-F12|Medium|P2|Signed industry scope and finance review|Product and HR|Separate commissioned member accruals from employee payouts. Verify targets, attendance and customer segmentation if offered. Explicitly defer optional payroll and manufacturing or demonstrate independently reconciled fixtures before advertising.|
|P15-F13|Medium|P1|Device list and supported locales|QA and localization|Rehearse POS, validation, receipt and report flows in both languages on Chrome, Edge, Firefox and physical phones. Check keyboard focus, scanner, A4, 58 mm and 80 mm printouts and barcode readability. Document currency and timezone restrictions.|
|P15-F14|Medium|P1|05 and representative fixture matrix|QA and product|Record every menu, button, POST form, JS action, filter, destructive confirmation and conditional state by role. Exercise maintenance, disabled controls, CSRF rejection, stale submissions, onboarding handoffs, price visibility, pagination, empty and populated states. Reconcile each mutation with database and audit evidence.|
|P15-F15|High|P0|01–14 closed or explicitly excluded from signed scope|Release owner|Re-run full regression and release checks on the exact candidate, archive evidence and obtain independent security, accounting and operations approval. Seek separate written approval before controlled pilot. Require pilot incident and reconciliation review before wider release.|

For each closure record the tested commit, actor roles, environment, commands, expected and actual results, rollback evidence and reviewer. An exclusion must identify the disabled surface, affected plans, disclosure and retest. External approvals and customer-data safety cannot be waived by passing a local suite.
