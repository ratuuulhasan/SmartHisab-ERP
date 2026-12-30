# Pilot findings and release decision

UI-33.34 · 30 December 2026 · [Pilot entry review](../UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. No real customer run followed this retest.

## Prior evidence

## Phase 22.10 · HOLD

No customer invitation, enrollment, signed close, incident assessment, owner feedback or exit approval. PT01–PT08 are unobserved. PT09 is synthetic only. See [entry evaluation](../PHASE_22_10_PILOT.md) and [current issue status](../PHASE_22_ISSUE_TRACKER.md). F08 is resolved by agreed scope. Twelve findings remain open.

## Historical Phase 20 evidence

14 December 2026 · P20-01 · **HOLD**

## Customer evidence

No real customer run was conducted in this phase. Zero businesses enrolled by this work, zero observed customer trading days, no owner acceptance, no customer feedback and no customer incident results. PT01–PT09 are unobserved for real customers. There is no pilot success rate to report. No verified pilot defect required application changes.

Use a restricted register for actual findings. Keep this repository free of real records, completed forms, attachments, identifiers, account details and secrets. Record approved anonymized summaries only.

|Finding code|Store alias|Build and case|Observed time|Expected / actual|Impact and severity|Containment|Evidence reference|Owner and due date|Retest and sign-off|
|---|---|---|---|---|---|---|---|---|---|
|____|____|____|____|____|____|____|____|____|____|

## Local evidence only

The Phase 20 rerun on application baseline d65ce49 passed 223 tests in 252.14 seconds and 23 Chrome workflows with synthetic identities. No migration drift. The isolated database restore ran eight cron commands. Prior Phase 12 code read restored stock and invoice records. Production-equivalent Passenger startup, HTTPS redirect, static configuration and log redaction checks passed. W005 and W021 remain for host-level HSTS review. No real printer, customer payment, hosted restore or pilot host was verified.

[Six-store simulation](../BUSINESS_SIMULATION_REPORT.md) and [load measurements](../PERFORMANCE_REPORT.md) are prior evidence. The 100-session local p95 of 5.75 seconds with ten processing slots cannot determine safe hosting capacity.

## Open register

Seven P0 gates remain among thirteen open [Phase 15 items](../FINAL_FIX_TASKS.md). F04 and F06 have local acceptance only. Preserve the [Phase 18 risk assessment](../SECURITY_AUDIT.md).

|Gate|Risk|Accountable role and next evidence|
|---|---|---|
|F01 · High P0|Hosted controls and enrollment|Operations and release owner to demonstrate staging, policies, approved offers, verified communications, routing, cron and alerts|
|F02 · High P0|Providers and settlement|Integration lead to reconcile included providers and prove disabled scope for unsupported operations|
|F03 · High P0|Data portability and recovery|Recovery operator to demonstrate scoped export, encrypted off-host files and database, restore objectives and rollback|
|F05 · High P0|Access control|Security lead to complete P16-08 warehouse matrix and revocation tests, MFA, session and proxy evidence|
|F07 · High P0|Accounting controls|Independent finance reviewer to sign off VAT, discounts, landed costs, tender handling, corrections and expenses|
|F11 · High P0|Capacity and API|Engineering to measure production-like limits, export memory and external credential handling on an authorized host|
|F15 · High P0|Release decision|Release owner to obtain independent reviews and written approval for a named candidate and controlled cohort|
|F08 · Medium|Shipment lifecycle|Sales lead to verify delivery states and fees or exclude them|
|F09 · Medium|Reporting coverage|Finance and stock leads to verify dated margins, aging, dues and exception reports|
|F10 · Medium|Job monitoring and audit|Operations to demonstrate alert recovery, correlation and analytics load|
|F12 · Medium|Specialized scope|Product owner to verify included industry, HR and commission functions or record exclusions|
|F13 · Medium|Device and language coverage|QA to verify actual browsers, phones, scanners, print sizes and bilingual workflows|
|F14 · Medium|Conditional controls|QA to complete role-by-role workflow and mutation evidence|

No gate is waived by preparing these documents. Next decision is the warehouse authorization matrix under P16-08. Return to the [pilot plan](../PILOT_TEST_PLAN.md).
