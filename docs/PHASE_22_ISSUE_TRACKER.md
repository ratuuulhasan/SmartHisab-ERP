# Phase 22 issue tracker

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY.

UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY.

UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY.

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY.

UI-33.32 · 30 December 2026 · [Backup and monitoring](UI_33_BACKUP_MONITORING.md). Local archive 236602bbb06b from 55891fb. Monitoring 92 passed, snapshot and legacy restore 20 passed each. F03 blocked, F10 partial, 39.3 and 08.2 open. Pilot HOLD. Commercial release NOT READY.

UI-33.31 · 30 December 2026 · [Local hosting review](UI_33_HOSTING_CAPACITY.md). Archive a984dc052121 from d75cce1, 52 assets matched, 30 deployment tests passed, 800 local requests without HTTP errors. No authorized host. F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY.

UI-33.30 · 30 December 2026 · [Device and receipt preparation](UI_33_DEVICE_ACCEPTANCE.md) passed 40 PostgreSQL tests and 76 Chrome checkpoints on rerun. Local scope only. Physical devices, printer and first-time participant evidence still outstanding. Pilot HOLD, commercial release NOT READY. F13 remains partial.

UI-33.29 · 30 December 2026 · [Navigation review](UI_33_NAVIGATION.md) passed 78 PostgreSQL tests and 75 Chrome checkpoints with a 420 s suite watchdog after two 240 s timeouts. Fixed public menu focus on resize. Both CMS destination tags and six bilingual role walks verified. F13 and F14 remain partial. Pilot HOLD, release NOT READY.

UI-33.28 · 29 December 2026 · [Two-day reconciliation](UI_33_FINANCE_CLOSE.md) matched. PostgreSQL finance suite 88 passed in 250.18 s. Expanded case rerun individually passed in 84.47 s. No Django issues or migration drift. F07 independent sign-off outstanding. Pilot HOLD, release NOT READY.

UI-33.27 · 28 December 2026 · [Local access review](UI_33_ACCESS_REVIEW.md) passed 125 tests in 162.94 s. No Django check issues or migration drift. Independent P22-08-R1A and hosted verification pending. Pilot HOLD, release NOT READY. F05 partial, F03 blocked.

UI-33.26 · 28 December 2026 · [Commercial review](UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment.

UI-33.25 · 28 December 2026 · [Local practice session](UI_33_DEVICE_SESSION.md) ready. 59 tests passed, 74 Chrome checkpoints passed and two synthetic HTTP registrations verified English and Bangla. D.3 and 38.3 still require human and physical device evidence. Pilot HOLD, release NOT READY.

UI-33.24 · 28 December 2026 · [Manual billing review](UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY.

UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY.

UI-33.22 · 28 December 2026 · [Local hosting review](UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY.

UI-33.21 · 28 December 2026 · [Local F11 review](UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY.

UI-33.20 · 27 December 2026 · [Finance review](UI_33_FINANCE_REVIEW.md) passed 87 tests in 73.13 s on disposable PostgreSQL. Fifteen vouchers, stock, open items and reports reconciled locally. Django checks clear, no migration drift. F07 independent finance sign-off pending. Pilot HOLD, release NOT READY.

UI-33.19 · 27 December 2026 · [Owner export](UI_33_OWNER_PORTABILITY.md) adds four tenant-scoped projections and bilingual privacy guidance. Disposable PostgreSQL --export-review passed 82 tests in 84.58 s. Django checks clear, no migration drift. P22-08-R1A independent review remains open. Pilot HOLD, release NOT READY.

UI-33.18 · 2026-12-27 · [Export review pack](UI_33_EXPORT_REVIEW.md) prepared. Disposable PostgreSQL passed 46 tests in 60.51 s, including separate-connection owner revocation and schema drift checks. Django checks clear. No migration changes. P22-08-R1A remains open. Pilot HOLD, commercial release NOT READY.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap.

Next P22-08-R1A needs independent export and access review. P22-09H needs an authorized staging target. Keep P22-10P blocked until all [entry conditions](pilot/ACCEPTANCE.md) and business-specific approvals are recorded. Stop within Phase 22.

## Historical decision before P22-08-R1

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

## Earlier stage

P22-09 · 21 December 2026 · **Local staging preparation verified. Hosted staging blocked. Commercial release NOT READY.** The owner confirmed there is no cPanel staging host and requested local work only. No remote deployment, customer data, pilot or production changes.

PostgreSQL regression passed 280 tests in 290.14 s and Chrome passed 25 scenarios. Release gates separately returned 69 passed and 2 failed in 96.59 s. P22-08-R1 remains High P0 under F03 and F05. W005 and W021 remain. No migration drift.

[Local artifact and verification](PHASE_22_9_STAGING.md) add evidence for F01, F03, F05 and F10. No additional finding closed. F08 resolved by prior scope, eight partial, four blocked and all seven P0 gates remain. P22-09H needs an approved isolated cPanel target and independent recovery, access and operational verification. Hold at Phase 22.9.

## Historical decision · 22.8

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

PostgreSQL regression passed 280 tests in 615.62 s. Chrome passed 25 scenarios. Separate release gates failed with 69 passed and 2 failed in 206.67 s. No migration drift. W005 and W021 remain.

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md). Stop at Phase 22.8. Next remediation task P22-08-R1 requires separate scope. No production deployment, pilot or commercial approval.

## Historical checkpoint · 22.7

P22-07 · 21 December 2026 · **Local regression complete. Commercial release NOT READY.** [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). PostgreSQL passed 280 tests in 672.06 s, including the five new cases. The separate accounting run passed 24 tests with migration round trip. Chrome passed 25 scenarios. No migration drift. W005 and W021 remain.

P22-07-R1 · Low · Fixed and verified the monthly sales target filter overflow at December 9999. F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7.

## Previous checkpoint · 22.6

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

Current status is in each heading and the linked evidence. Earlier observations below record the initial gap and prior runs.

## Historical checkpoints

P22-05 · F11 High P0 remains open. [Performance measurements](PERFORMANCE_REPORT.md) compare 68ead02 to local changes. No approval for hosting, deployment or external clients. PostgreSQL passed 261 tests in 283.35s, including 56 focused checks also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger import, HTTPS redirect, static assets and log redaction passed locally. No migration drift. HSTS warnings W005 and W021 await domain review.

P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) verified locally. PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. F07 High P0 remains open for finance rules and independent sign-off. All 13 parent items remain open.

P22-03 · F05 MFA implemented and tested locally. [Enrollment and recovery](MFA.md). All 13 parent items remain open.

P22-02 · [Warehouse access](WAREHOUSE_ACCESS.md) implemented and tested locally from 8b2b4d2. F05 remains High P0. All 13 parent findings remain open.

19 December 2026 · P22-01 · Reviewed main at 356da62 · **NOT READY**

All 13 open parent findings were located. Seven High P0 findings block exposure, four Medium P1 findings gate their workflows and two Medium P2 findings depend on advertised scope. No Critical parent was recorded. Zero closures in this review. F04 and F06 retain local acceptance and stay outside this count. W005 and W021 belong to host review. No Phase 19 approval inferred.

The [Phase 21 register](FINAL_KNOWN_ISSUES.md) supplies the original wording and closure evidence. The [Phase 15 tasks](FINAL_FIX_TASKS.md) supply dependencies, owners and detailed criteria. See the [initial audit](FINAL_AUDIT_REPORT.md), [commercial decision](COMMERCIAL_RELEASE_REPORT.md), [security review](SECURITY_AUDIT.md), [performance results](PERFORMANCE_REPORT.md) and [pilot register](pilot/FINDINGS.md). Evidence is from earlier phases unless marked with a Phase 22 task ID. Root causes describe observed coverage gaps where operational causes remain unknown.

## Proposed work order

1. **F05** · Tenant access, trading, corrections, POS, identity
2. **F07** · Books, purchasing, payments, POS and returns
3. **F11** · Inventory API, exports and reporting
4. **F01** · Passenger, deployment, public CMS and recovery
5. **F03** · Export, media and disaster recovery
6. **F02** · Billing, payments, WooCommerce and courier
7. **F09** · Reports, suppliers and inventory
8. **F10** · Scheduled jobs, audit and analytics
9. **F13** · Localization, POS and printing
10. **F14** · Public, tenant and platform UI
11. **F08** · Sales and fulfillment
12. **F12** · HR, CRM and optional industry modules
13. **F15** · Release governance and pilot

Warehouse, MFA, posting controls and performance have local evidence. F11 needs agreed budgets and authorized staging. Hold customer exposure at 22.10. Collect external prerequisites early. F01 must precede hosted F03 and F02 verification. F15 remains last regardless of priority. Work one bounded change at a time and attach regression results before closing any item. Separate authorization is required for deployment and pilot activity.

## Evidence and acceptance

### F05 · High P0 · Partial

**Current retest** · P22-08-R1 redaction passed locally. P22-08-R1A independent review remains pending. See [current handover](HANDOVER.md).

**22.8 review** · P22-08-R1 High P0 also affects this gate. A separate owner export returned information protected on the operator route. Correct the role boundary and verify hosted session and proxy behavior.

**Original finding** — Branch membership alone does not establish warehouse separation. Privileged MFA, revocation and cache behavior require acceptance

- Affected modules — Tenant access, trading, corrections, POS, identity
- Root cause or evidence gap — The original branch-only design omitted staff warehouse assignments. P22-02 adds scoped assignments and checks on linked records.
- Required fix — Start P16-08 with explicit assignments, deny unassigned access, define owner and legacy migration rules and check both transfer ends. Enforce at reads and writes including imports, exports, dashboards and deferred work. Then cover privileged TOTP enrollment, protected secrets, hashed single-use recovery, replay, alternate login and audited reset.
- P22-03 progress — privileged and policy-based verification, pairing, recovery, replay prevention and audited replacement implemented. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. Physical devices, hosted identity review, session and proxy acceptance and independent review remain pending.
- Owner — Security
- Dependencies and remaining blockers — Role matrix and approved access policies. Security lead completes P16-08, user and warehouse matrix, proxy/session checks and independent review
- Acceptance criteria — Test revocation across endpoints, exports, print and background jobs, branch and warehouse assignments, operator MFA and session expiry. Provide separate print authority where required. Apply private no-store to sensitive responses including ledger HTML and API. Verify cache and back-navigation behavior through staging proxy.
- Test evidence — P22-02 · P16-08 passed locally. Final local checks passed 231 PostgreSQL tests in 244.79 seconds, including the 22 focused tests also run separately, and 23 Chrome workflows. See [handover](HANDOVER.md) and tests/test_warehouse_access.py. Privileged MFA was pending at P22-02. Hosted session and cache checks and independent review remain open.

### F07 · High P0 · Partial

**22.8 review** · Retain finance review for VAT, purchase discounts, tender separation, landed costs, returns and recurring approvals.

**Original finding** — Purchase discounts, input VAT, tender separation, landed costs, partial returns and recurring expense approvals need finance acceptance

- Affected modules — Books, purchasing, payments, POS and returns
- Root cause or evidence gap — Variance review covers one control. Independent expectations for taxes, costs and tender postings lack approval.
- Required fix — Agree decimal fixtures. Trace atomic postings to journals, stock, cash, allocations and subledgers. Exercise period locks, reversals and concurrent retries before sign-off.
- Owner — Finance and POS
- Dependencies and remaining blockers — Finance-approved posting and tax rules. Accountant verifies approved fixtures and signed scope, including any exclusions. Existing variance approval alone is insufficient
- Acceptance criteria — Demonstrate independent variance resolution with a signed immutable history. Reconcile purchase discounts, input and output VAT, landed cost, partial returns and distinct tender accounts to finance-approved fixtures. Confirm recurring expense approval before posting. Obtain independent sign-off or formally exclude unsupported workflows.
- Test evidence — P16-02 ran 31 tests. Phase 17 simulated six business cycles. Neither establishes statutory treatment.
- P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) verified locally. PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. F07 High P0 remains open for finance rules and independent sign-off.

### F11 · High P0 · Partial

**22.8 review** · Reused measured Phase 22.5 performance as historical context. Hosted budgets and external credential lifecycle remain open.

**Original finding** — No approved capacity or external API credential lifecycle. Large exports and legacy unpaged inventory responses can consume memory

- Affected modules — Inventory API, exports and reporting
- Root cause or evidence gap — Legacy response shape permits unbounded results. Hosted capacity and external client identity controls lack evidence.
- Required fix — Baseline latency and memory, bound reads and exports, document client revocation and repeat comparable 10, 50 and 100 session runs.
- Owner — API and database
- Dependencies and remaining blockers — API consumers and agreed latency targets. Database and API owners verify agreed latency, memory, worker limits, concurrent posting, access revocation and client authentication
- Acceptance criteria — Document bounded ledger pagination. With 31 rows and size 25 return 25 and 6 distinct rows in stable order. Keep authorized full exports separate. Measure memory and concurrent posting during reports. Reduce lock duration without exposing stale permissions. Verify API schema, authentication and private response headers.
- Test evidence — P16-03 split 31 ledger rows into 25 and 6. Phase 21 local 100-session p95 was 11841.2 ms. No hosted threshold accepted.
- P22-05 · 800 requests per build with zero errors. SQL/request 20.2 → 15.6. At 100 sessions p95 9122.0 → 8312.4 ms. At ten sessions the first pass regressed and repeat measurements overlapped. 40-line preview 170 → 12 SQL statements. Concurrent post during a one-second export pause 1093.65 → 42.15 ms. CSV writer peak traced bytes 21,412,194 → 674,925. Tested access revocation, full exports, contract routing, private headers and ledger paging.
- Remaining work · Agree hosted limits and external API credential lifecycle. Validate temporary storage, large PDF and print workloads, concurrent checkout under load and partial warehouse assignments on authorized staging.

### F01 · High P0 · Blocked

**22.8 review** · Local configuration checks cannot close hosted TLS, mail, approval and monitoring requirements.

**Original finding** — No verified production hosting, proxy, recovery communications, canonical offers or qualified legal review

- Affected modules — Passenger, deployment, public CMS and recovery
- Root cause or evidence gap — Local deployment checks cannot validate host routing, message delivery or professional approval.
- Required fix — Collect host approval and configuration, rehearse deployment and obtain owner and legal sign-off.
- Owner — Release engineering and operations
- Dependencies and remaining blockers — Written staging authorization and approved host. Operations and release owner demonstrate a controlled staging installation, schedules, alerts, policies, support contacts and publication approvals
- Acceptance criteria — Rehearse Python Passenger, PostgreSQL verify-full, static and private aliases, proxy source trust, HSTS decisions, secret rotation and all scheduled commands. Record missed-run recovery, email and SMS receipts. Require approved plans, localized legal policy and support contacts before enrollment. No real customers during rehearsal.
- Test evidence — Recovery verified Passenger, redirects and eight cron commands locally. W005 and W021 remain.

### F03 · High P0 · Blocked

**Current retest** · P22-08-R1 redaction passed locally. P22-08-R1A independent review remains pending. See [current handover](HANDOVER.md).

**22.8 review** · P22-08-R1 High P0 failed. Owner JSON exposed the normalized payment proof and internal approval note. The two expired ticket export checks passed. Review the [114-model inventory](PHASE_22_EXPORT_INVENTORY.csv) and require matched recovery evidence.

**Original finding** — Workspace export is incomplete. Database-only recovery omits matched private media

- Affected modules — Export, media and disaster recovery
- Root cause or evidence gap — Partial workspace export and database restore do not establish a common recovery point for files and records.
- Required fix — Map tenant assets, enforce export scope and rehearse coordinated recovery against agreed loss and time limits.
- Owner — Data operations
- Dependencies and remaining blockers — 01, retention and recovery objectives. Recovery owner proves authorized tenant portability, encrypted off-host restore, matching files, cutoff reconciliation and recovery targets
- Acceptance criteria — Inventory all tenant tables, media and exports. Prove scoped portable export under expiry policy and exclusion of a second tenant. Restore encrypted off-host database and matching private files, verify hashes, stock and journal totals, time recovery and demonstrate rollback without losing new postings.
- Test evidence — Local restore and prior-code reads passed. No matched off-site media drill documented.

### F02 · High P0 · Blocked

**22.8 review** · Provider simulations remain disabled in production. No live settlement or merchant acceptance evidence was supplied.

**Original finding** — No real settlement or verified provider round trips. Native bKash and Nagad adapters absent

- Affected modules — Billing, payments, WooCommerce and courier
- Root cause or evidence gap — Sandbox flows and manual approval cannot verify merchant settlement or missing provider implementations.
- Required fix — Limit offers to supported providers. Verify callbacks, replay, failures and reconciled results with approved credentials.
- Owner — Payments and integrations
- Dependencies and remaining blockers — 01, merchant agreements, test credentials. Integration owner verifies merchant identity, callbacks, statement reconciliation, WooCommerce conflicts and courier results for every included provider. Disable unsupported paths and remove claims
- Acceptance criteria — Separate merchant and SaaS accounts. For each advertised provider demonstrate signed callbacks or verified status lookup, wrong amount rejection, retries, duplicate suppression and one settlement with statement reconciliation. Verify Woo product, variation, inventory conflict and order and courier sync with provider IDs. Keep unsupported adapters disabled and excluded from sales material.
- Test evidence — Manual checkout, sandbox and integration suites exist. Live settlement evidence is absent.

### F09 · Medium P1 · Partial

**22.8 review** · Operational reporting now covers supplier grouping, sales by employee and inventory aging. Dated source reconciliation, expiry categories and independent definitions remain open.

**Original finding** — Margin, due and expense views, supplier grouping, stock aging, dead stock and employee reports incomplete

- Affected modules — Reports, suppliers and inventory
- Root cause or evidence gap — Existing reports do not cover every requested breakdown or cutoff.
- Required fix — Implement agreed views after F07 and check filters against source ledgers.
- Owner — Reporting and inventory
- Dependencies and remaining blockers — 07 for tax and cost definitions. Reporting lead checks dated calculations and filters against independent source records
- Acceptance criteria — Reconcile filtered expense, margin and due cards, supplier group statements, employee sales, aging and dead stock against dated movements. Test damage and expiry reason reports with cutoff and role checks.
- Test evidence — Reporting and simulation suites cover a subset. Missing views have no acceptance record.

### F10 · Medium P1 · Partial

**22.8 review** · Queue health and correlation exist. Verify live alerts, retention and representative capacity.

**Original finding** — Alert delivery, consistent audit outcomes and correlation, job recovery and analytics scale unverified

- Affected modules — Scheduled jobs, audit and analytics
- Root cause or evidence gap — Event coverage varies and churn lacks complete historical evidence.
- Required fix — Standardize redacted audit events, exercise backlog recovery and measure dashboard queries.
- Owner — Operations and platform
- Dependencies and remaining blockers — Event retention and privacy rules. Operations tests alert routing, backlog recovery and data retention. Churn remains an estimate
- Acceptance criteria — Capture actor, scope, object, result and request ID across representative successes and denials without secrets. Show failed-job health and alert recovery. Define churn cohort with historical suspension evidence or label the estimate. Load-test the platform summary.
- Test evidence — Local log redaction and cron checks passed. External alerts and recovery under backlog remain unverified.

### F13 · Medium P1 · Partial

**22.8 review** · 25 Chrome scenarios passed. Real devices and printouts, translation coverage and other browsers remain unverified.

**Original finding** — BDT and Asia/Dhaka scope, partial translated validation, no physical printer, scanner or full browser matrix approval

- Affected modules — Localization, POS and printing
- Root cause or evidence gap — Local Chrome cannot establish physical output or the supported device matrix.
- Required fix — Publish supported scope, finish validation translations and record device results.
- Owner — QA and localization
- Dependencies and remaining blockers — Device list and supported locales. QA records supported languages, devices, label scans and receipt output on actual hardware
- Acceptance criteria — Rehearse POS, validation, receipt and report flows in both languages on Chrome, Edge, Firefox and physical phones. Check keyboard focus, scanner, A4, 58 mm and 80 mm printouts and barcode readability. Document currency and timezone restrictions.
- Test evidence — Recovery passed 23 Chrome workflows. Physical printing and scanning remain pending.

### F14 · Medium P1 · Partial

**22.8 review** · All 1,359 inventory rows matched across 78 source files. Exhaustive action and role coverage remains unverified.

**Original finding** — All conditional controls and mutations have not been exhaustively exercised

- Affected modules — Public, tenant and platform UI
- Root cause or evidence gap — Selected journeys omit combinations of grant, state and device.
- Required fix — Build a role and state inventory, assert database effects and record negative paths.
- Owner — QA and product
- Dependencies and remaining blockers — 05 and representative fixture matrix. QA verifies role, data-state and device matrix with database and audit evidence
- Acceptance criteria — Record every menu, button, POST form, JS action, filter, destructive confirmation and conditional state by role. Exercise maintenance, disabled controls, CSRF rejection, stale submissions, onboarding handoffs, price visibility, pagination, empty and populated states. Reconcile each mutation with database and audit evidence.
- Test evidence — Chrome evidence is selective. No exhaustive control matrix found.

### F08 · Medium P2 · Resolved by scope

**22.8 review** · Scope closure reaffirmed for orders and invoicing only. The owner excluded shipment and delivery. Reopen before advertising fulfillment.

**Original finding** — Invoicing is not proof of shipment. Packing, dispatch, fees and tracking are incomplete

- Affected modules — Sales and fulfillment
- Root cause or evidence gap — Invoice linkage tracks billing only.
- Scope decision — Owner retained orders and invoices and excluded shipment and delivery. The following shipment criteria apply only if scope reopens.
- Owner — Sales operations
- Dependencies and remaining blockers — 02 for remote tracking. Sales owner verifies dispatch through cancellation and fee reconciliation or excludes fulfillment
- Acceptance criteria — Demonstrate address, packing, dispatch, failure, cancellation, tracking and reconciled fees. A saved cart linked to an invoice alone must never mark a shipment delivered.
- Test evidence — Invoiced label and production simulation gate. No delivery claim or live dispatch.

### F12 · Medium P2 · Partial

**22.8 review** · Workforce, payroll and production have local fixtures. Require independent HR, cost, liability and correction acceptance.

**Original finding** — Employee profiles, targets, attendance and segmentation incomplete. Manufacturing and payroll not accepted

- Affected modules — HR, CRM and optional industry modules
- Root cause or evidence gap — Commission accrual covers only part of employee operations.
- Required fix — Agree scope and validate retained features independently. Record signed exclusions.
- Owner — Product and HR
- Dependencies and remaining blockers — Signed industry scope and finance review. Product and finance owners define supported scope and verify or explicitly exclude extensions
- Acceptance criteria — Separate commissioned member accruals from employee payouts. Verify targets, attendance and customer segmentation if offered. Explicitly defer optional payroll and manufacturing or demonstrate independently reconciled fixtures before advertising.
- Test evidence — tests/test_staff_production.py exercises local payroll and stock reconciliation. Independent acceptance remains pending.

### F15 · High P0 · Blocked

**22.10 review** · Zero observed customer days. [Entry blocked](PHASE_22_10_PILOT.md).

**22.8 review** · Pilot register remains on hold. Local payment export acceptance failed and independent signatures are missing.

**Original finding** — No independent release signatures or real pilot acceptance

- Affected modules — Release governance and pilot
- Root cause or evidence gap — No independent approvals or real customer trading record.
- Required fix — After applicable gates, seek separate approval for 2–5 businesses. Collect daily reconciliations, incidents and exit decisions privately.
- Owner — Release owner
- Dependencies and remaining blockers — 01–14 closed or explicitly excluded from signed scope. Release owner resolves dependencies, obtains distinct pilot authorization and documents customer trading, incidents, reconciliation, exit review and independent approval
- Acceptance criteria — Re-run full regression and release checks on the exact candidate, archive evidence and obtain independent security, accounting and operations approval. Seek separate written approval before controlled pilot. Require pilot incident and reconciliation review before wider release.
- Test evidence — Pilot materials exist. Simulations carry no customer acceptance.

## Warehouse verification

P16-08 now follows the owner-approved [warehouse matrix](WAREHOUSE_ACCESS.md). Rehearse on authorized staging before release. Use two businesses, two branches and two warehouses in one branch. Check allowed and denied list, detail, stock availability, checkout, purchase, return, count, adjustment and transfer paths. Repeat after grant revocation for HTML, APIs, reports, print, exports and queued jobs. Confirm denied writes leave balances, journals and stock unchanged. Preserve subscription and branch checks. See apps/tenants/models.py, apps/trading/views.py, apps/trading/services.py, apps/corrections/services.py and tests/test_tenants.py.

The owner confirmed PostgreSQL only. All Phase 22.8 database checks used disposable local PostgreSQL clusters.
