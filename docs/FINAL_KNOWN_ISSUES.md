# Final known issues for 1.0.0-rc.3

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. The original F03 and F05 gates remain open.

## Pre-fix status

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

## Prior decision

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

## Original 13 findings

14 December 2026 · Internal assessment · Baseline ca4a576

The [remediation register](FINAL_FIX_TASKS.md) defines the full acceptance criteria. Thirteen parent findings remain open. Seven are High priority P0 gates. A missing external record means verification is pending. It does not establish that the control failed or passed.

|ID|Severity|Outstanding issue|Evidence needed to close|
|---|---|---|---|
|F01|High P0|No verified production hosting, proxy, recovery communications, canonical offers or qualified legal review|Operations and release owner demonstrate a controlled staging installation, schedules, alerts, policies, support contacts and publication approvals|
|F02|High P0|No real settlement or verified provider round trips. Native bKash and Nagad adapters absent|Integration owner verifies merchant identity, callbacks, statement reconciliation, WooCommerce conflicts and courier results for every included provider. Disable unsupported paths and remove claims|
|F03|High P0|Workspace export is incomplete. Database-only recovery omits matched private media|Recovery owner proves authorized tenant portability, encrypted off-host restore, matching files, cutoff reconciliation and recovery targets|
|F05|High P0|Branch membership alone does not establish warehouse separation. Privileged MFA, revocation and cache behavior require acceptance|Security lead completes P16-08, user and warehouse matrix, proxy/session checks and independent review|
|F07|High P0|Purchase discounts, input VAT, tender separation, landed costs, partial returns and recurring expense approvals need finance acceptance|Accountant verifies approved fixtures and signed scope, including any exclusions. Existing variance approval alone is insufficient|
|F08|Medium P2|Invoicing is not proof of shipment. Packing, dispatch, fees and tracking are incomplete|Sales owner verifies dispatch through cancellation and fee reconciliation or excludes fulfillment|
|F09|Medium P1|Margin, due and expense views, supplier grouping, stock aging, dead stock and employee reports incomplete|Reporting lead checks dated calculations and filters against independent source records|
|F10|Medium P1|Alert delivery, consistent audit outcomes and correlation, job recovery and analytics scale unverified|Operations tests alert routing, backlog recovery and data retention. Churn remains an estimate|
|F11|High P0|No approved capacity or external API credential lifecycle. Large exports and legacy unpaged inventory responses can consume memory|Database and API owners verify agreed latency, memory, worker limits, concurrent posting, access revocation and client authentication|
|F12|Medium P2|Employee profiles, targets, attendance and segmentation incomplete. Manufacturing and payroll not accepted|Product and finance owners define supported scope and verify or explicitly exclude extensions|
|F13|Medium P1|BDT and Asia/Dhaka scope, partial translated validation, no physical printer, scanner or full browser matrix approval|QA records supported languages, devices, label scans and receipt output on actual hardware|
|F14|Medium P1|All conditional controls and mutations have not been exhaustively exercised|QA verifies role, data-state and device matrix with database and audit evidence|
|F15|High P0|No independent release signatures or real pilot acceptance|Release owner resolves dependencies, obtains distinct pilot authorization and documents customer trading, incidents, reconciliation, exit review and independent approval|

## Changes since the initial audit

F04 and F06 passed local acceptance for usage and owner-assigned group pricing. The stale ledger page defect, receipt permission, private cache headers, invoiced label, shift review, churn caveat and log sanitization have specific fixes. Their broader parent gates remain as listed. See [security](SECURITY_AUDIT.md), [performance](PERFORMANCE_REPORT.md) and [pilot findings](pilot/FINDINGS.md).

Low residual configuration warnings W005 and W021 concern HSTS subdomain scope and preload. Require a domain-owner decision and HTTPS coverage review. Do not suppress the warnings solely to get a clean check.

No Phase 19 approval was found. The [issue history](KNOWN_ISSUES.md) includes older observations superseded by later work. This list and the [commercial review](COMMERCIAL_RELEASE_REPORT.md) govern the present decision.
