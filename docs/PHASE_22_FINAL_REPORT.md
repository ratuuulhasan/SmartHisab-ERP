# Phase 22 report · 22.10 pilot and release decision

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap.

[Current release checklist](RELEASE_CHECKLIST.md) assesses all 30 areas. Nine have local evidence, 19 are partial and two blocked. These counts are separate from the original issue register. Next P22-08-R1A needs independent export and access review. P22-09H needs an authorized staging target. Keep P22-10P blocked until all [entry conditions](pilot/ACCEPTANCE.md) and business-specific approvals are recorded. Stop within Phase 22.

## Historical evidence before remediation

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

See [30-area commercial checklist](RELEASE_CHECKLIST.md).

## Earlier stage

P22-09 · 21 December 2026 · **Local staging preparation verified. Hosted staging blocked. Commercial release NOT READY.** The owner confirmed there is no cPanel staging host and requested local work only. No remote deployment, customer data, pilot or production changes.

PostgreSQL regression passed 280 tests in 290.14 s and Chrome passed 25 scenarios. Release gates separately returned 69 passed and 2 failed in 96.59 s. P22-08-R1 remains High P0 under F03 and F05. W005 and W021 remain. No migration drift.

See [22.9 staging report](PHASE_22_9_STAGING.md). No change to the 13 parent dispositions. The payment export issue remains open. Stop at Phase 22.9.

## Historical decision · 22.8

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

**Decision** · Hold customer exposure. The payment export failed a local privacy requirement. Independent operational, security, accounting, legal, provider and pilot evidence remains outstanding. P22-08-R1 is one child finding under F03 and F05 and does not change the original denominator.

## Actual verification

|Run|Observed result|
|---|---|
|PostgreSQL audit and rollback|280 passed in 615.62 s. No migration drift. Upgrade checks, eight scheduled commands, prior-build reads and restored private JPEG digest passed. Restored sales 25, profit 21, stock 8 and zero customer and supplier dues.|
|Local production configuration|Passenger import, HTTPS redirect, static files, invalid configuration rejection and error log redaction passed. HSTS subdomain and preload warnings W005 and W021 remain for domain-owner review.|
|Chrome|25 workflows passed including mobile registration, onboarding, bilingual POS, returns, MFA, ticket replies and manual payment approval.|
|Release gates|**Failed** · 69 passed, 2 failed in 206.67 s. Both failures are independently reproducible in tests/phase22_acceptance.py.|

## P22-08-R1 · High P0 · Failed owner export privacy checks

The [security contract](SECURITY.md) restricts payment proof to audited platform access. [Manual checkout](MANUAL_CHECKOUT.md) distinguishes owner-visible rejection reasons from verification. tests/test_manual_checkout.py checks that an approval note stays out of the owner billing page. The export in apps/subscriptions/portability.py selects both evidence and reason for every payment status.

With an isolated synthetic bank payment and a separate approving operator, the direct platform proof route denied the owner with HTTP 403 and the owner billing page omitted the approval note. The same owner's JSON v2 export returned HTTP 200 and contained both the normalized image and the internal approval note. Both confidentiality assertions failed. The download used no-store and was scoped to the selected business. The observed problem concerns role boundaries within a business. No cross-business disclosure or real customer incident was established.

The two expiry checks passed. With expired read disabled and export disabled the request was denied. With export enabled the owner received only the selected business's support reply and matching attachment despite owning a second business. This is independent of the payment proof issue.

**Required remediation before exposure** · Remove platform-only evidence and internal approval notes from the owner projection. Preserve authorized public rejection reasons and invoice and receipt data. Confirm proof access remains operator-only, audited and uncached. Retest pending, rejected and approved states, multiple tenants, expired policy combinations and streamed downloads. Require all release checks to pass and independent security review. Only synthetic test records were used. No change to application behavior in this audit.

### Export inventory

[Model inventory](PHASE_22_EXPORT_INVENTORY.csv) compares all 114 models from project Django apps with the JSON v2 tables projection. Django compiled all 88 scoped projections offline with 569 selected field names. There are 21 explicit lookup overrides and 67 default business lookups. Of 26 excluded models, four have a direct business field (FactorPolicy, Application, Event and SupportGrant). Review exclusions with operations and privacy owners. Sensitive authentication and platform data should remain protected. The inventory describes concrete field names and contains no records. It does not certify populated data for every model or provide a restore mechanism.

## Decision by original finding

The rows below use the [original thirteen](FINAL_KNOWN_ISSUES.md) and [remediation criteria](FINAL_FIX_TASKS.md). Partial means demonstrated locally with acceptance still missing. Blocked means an external dependency also prevents closure. A blocked item can have a failing local check. F08 closes only by the owner's documented scope decision.

|Finding|Result|Evidence examined|Required for acceptance|
|---|---|---|---|
|F01 · High P0|Blocked|Production requires verified PostgreSQL TLS, trusted proxy addresses and enrollment approval. tests/test_release_gates.py checks offer and localized policy changes. The local Passenger rehearsal exercises configuration and redirects.|Obtain authorized hosting, proxy and cache review, domain decisions, secret rotation, mail and SMS receipts, alerts, approved plans and qualified policy review.|
|F02 · High P0|Blocked|tests/test_manual_checkout.py covers independent manual approval and duplicate protection. tests/test_subscription_sandbox.py covers mismatch, signatures, retries and no real settlement. apps/subscriptions/gateways.py provides SSLCommerz and aamarPay sandbox paths and bKash and Nagad fixtures. Production disables simulated connections.|Keep unverified offerings disabled. Require provider-approved callbacks, amounts, refunds and statement reconciliation, WooCommerce conflict and stock evidence and evidence for every other provider in scope.|
|F03 · High P0|Blocked|Owner export scopes data, rechecks entitlement and records an export event. The restored PostgreSQL fixture includes a matched private JPEG. See the independent acceptance results below.|Resolve the private payment review data discrepancy. Approve export exclusions and retention. Demonstrate encrypted offsite recovery of matched data, cutoff and intervening postings, recovery point and time objectives.|
|F05 · High P0|Partial|tests/test_warehouse_access.py and tests/test_mfa.py cover both transfer ends, cross-business grants, replay, queued work, MFA enforcement, recovery and revocation. Receipt tests separate print permission. F03 also affects the platform and owner boundary.|Recheck private data across all formats, then verify session expiry, grant withdrawal, back navigation, device recovery and shared caches through an approved proxy with independent security review.|
|F07 · High P0|Partial|tests/test_accounting_controls.py covers journal seals, allocation history, period locks, exact reversals, tax, landed cost, split tender and refunds. tests/test_business_simulation.py reconciles six synthetic sectors.|Obtain signed examples for purchase discounts, input and output VAT, tender separation, landed costs, returns, variance resolution and recurring expense approval or explicit exclusions.|
|F11 · High P0|Partial|tests/test_reporting.py covers concurrent writes during ledger reads, spooled exports, access recheck and pagination. DRF defaults to session authentication. [Prior local measurements](PERFORMANCE_REPORT.md) recorded 8.312 s p95 at 100 sessions in 22.5.|Agree worker, latency, memory and temporary storage budgets. Verify hosted concurrency, partial warehouse grants, large downloads and external client issuance, expiry and revocation. No new load measurement in this review.|
|F09 · Medium P1|Partial|tests/test_operational_reports.py checks gross margin 6, expenses 3, profit 3, customer due 8, supplier due 9, group and employee totals, aging, inactivity, losses and filtered outputs. Aging measures last inbound.|Confirm report definitions and dated source totals independently. Verify expiry-specific dispositions and roles across formats.|
|F10 · Medium P1|Partial|config/operations.py and config/safe_logging.py record selected request context. job_health flags queue exceptions. Tests cover synthetic backlog recovery and compare query counts at 1 and 501 businesses.|Demonstrate live alert routing and recovery, retention, redaction and representative load. Keep churn labelled as an estimate.|
|F13 · Medium P1|Partial|Chrome exercises Bangla and English, mobile layout, keyboard navigation, software decoding and receipt output. Scope remains BDT and Asia/Dhaka.|Verify translation completeness, Edge and Firefox, real phones, scanners and physical A4, 58 mm and 80 mm prints.|
|F14 · Medium P1|Partial|Recomputed [control inventory](CONTROL_INVENTORY.csv) in memory. All 1,359 rows across 78 files matched, including 247 anchors, 94 buttons and 76 forms. These are source matches.|Record expected and persisted effects, denials and audit events for the remaining role, branch, subscription, locale, device and data-state combinations.|
|F08 · Medium P2|Resolved by scope|Orders and invoices retained. templates/pos/station.html displays Invoiced. tests/test_receipt_access.py checks the label and tests/test_release_gates.py checks suppression of simulated courier actions.|No shipment, delivery, tracking or fee claims. Reopen before expanding scope.|
|F12 · Medium P2|Partial|tests/test_staff_production.py and tests/test_phase22_regression.py cover attendance, targets, consent filters, segregated monthly payroll, duplicate final approvals, rollback and last-material races. In the payroll retry fixture 105.50 bank plus 5.25 liability equals 110.75 gross.|Obtain independent HR and finance sign-off on all retained functions, including deductions, commissions, corrections and single-warehouse weighted-average production.|
|F15 · High P0|Blocked|[Pilot register](pilot/FINDINGS.md) has no real trading days or customer acceptance. No independent release signatures were supplied.|Resolve applicable gates, obtain separate pilot authorization, collect daily reconciliation, incident and exit evidence from 2–5 businesses, then obtain independent release decisions.|

F04 usage and F06 customer pricing remain outside the original 13. Their regression coverage includes tests/test_sale_units.py and tests/test_customer_pricing.py. No new scope exclusion was inferred.

## Repeatability

The release gate failed twice on the same two assertions. The four-case diagnostic run passed both expiry cases and failed both payment confidentiality cases. The complete release gate repeated those findings and passed the other 67 cases. The operator summary fixture recorded 501 synthetic businesses, 10 queries and 97.1 ms in one run. No host capacity claim follows from this measurement.

## Protocol and limits

The worktree was clean at 607f1fa. Matched every Phase 21 ID, severity, original description and Phase 15 acceptance clause to the tracker. Compared the Django model registry to the explicit export projections, recomputed the control inventory, reviewed implementation paths and checked the pilot register. No customer database or production host was used. The only executable changes were additional acceptance checks and their inclusion in the release gate. The ordinary suite excludes the standalone acceptance file. Check both exit statuses.

Use the project environment with CHROME_BIN set and run each command independently. Record the build and preserve any failures. The commands use disposable PostgreSQL databases.

```powershell
python scripts/check_postgres.py --audit --rollback
python scripts/check_browser.py
python scripts/check_postgres.py --release-gates
```

Do not add counts across suites. The gate command overlaps ordinary regression. Do not take the simulated transactions as approval from customers, providers or accountants. The restore check covers a local dump, a private image hash and selected prior-build reads. No destructive production rollback or hosting trial was performed.

Stop at Phase 22.8. Next remediation task P22-08-R1 requires separate scope. No production deployment, pilot or commercial approval.

---

## Historical checkpoints through 22.7

Earlier counts and next steps below describe the listed builds only.

P22-07 · 21 December 2026 · **Local regression complete. Commercial release NOT READY.** [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). PostgreSQL passed 280 tests in 672.06 s, including the five new cases. The separate accounting run passed 24 tests with migration round trip. Chrome passed 25 scenarios. No migration drift. W005 and W021 remain.

F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7.

## Previous checkpoint · 22.6

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

## Historical report through 22.5

19 December 2026 · **NOT READY** · Local controls and performance measured through P22-05

[Issue tracker](PHASE_22_ISSUE_TRACKER.md) covers all 13 outstanding findings. Zero resolved and 13 unresolved. Four of those 13 are classified as externally blocked for closure (F01, F02, F03, F15). Nine remain open for work, some also require policy decisions or independent review. All seven P0 gates remain.

- Verification scope — compared IDs, original text, priorities and acceptance criteria with both registers and inspected tenant migrations, selectors and tests. P22-02 added [warehouse enforcement](WAREHOUSE_ACCESS.md) and tenants.0005. Final local checks passed 231 PostgreSQL tests in 244.79 seconds, including the 22 focused tests also run separately, and 23 Chrome workflows.
- Security — local tests cover explicit assignments, same-branch denials, cross-tenant isolation and revocation. P22-03 added [MFA](MFA.md) and authentication.0002_mfa. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. Hosted proxy and session checks, recovery operations and independent review remain open. W005 and W021 require domain review.
- Accounting — P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) verified locally. PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. F07 High P0 remains open for finance rules and independent sign-off.
- Historical regression — [P21-R01](HANDOVER.md) recorded 223 PostgreSQL tests and 23 Chrome workflows passed. These results predate Phase 22.
- Performance — [P22-05 measurements](PERFORMANCE_REPORT.md) show SQL/request down 22.8% and 100-session p95 down 8.9% in one local run. Ten-session results varied. F11 remains open. PostgreSQL passed 261 tests in 283.35s, including 56 focused checks also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger import, HTTPS redirect, static assets and log redaction passed locally. No migration drift. HSTS warnings W005 and W021 await domain review.
- Staging — BLOCKED pending authorized infrastructure and operational evidence. No deployment.
- Pilot — PENDING. Use the [pilot plan](PILOT_TEST_PLAN.md) only after approval for 2–5 businesses. No customer acceptance documented.

Stop at 22.5. Update this report with fresh results after authorized remediation. No release, staging or pilot approval.
