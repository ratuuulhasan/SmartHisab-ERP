# Phase 22.6 review and operating notes

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

## Historical review

> **Superseded export guidance.** **P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

21 December 2026 · Base b8d4ea9 · **NOT READY**

Recovered the uncommitted 22.6 work on top of 22.5. The interrupted draft had registration, portability, integration, reporting and localization changes and unfinished workforce and production work. Continued with F12, database guards, concurrency, regressions and verification. Earlier 22.2 through 22.5 evidence remains historical. The [tracker](PHASE_22_ISSUE_TRACKER.md) preserves original findings and required sign-offs.

One resolution by approved scope, eight partial implementations and four blocked closures leave 12 unresolved including seven High P0. No independent release or real pilot acceptance is recorded.

## Verification

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

The earlier focused set passed 65 tests in 159.50 seconds before final database guards and concurrency cases. The full run includes those later changes. Synthetic payroll fixtures exercise Cash and Bank with 115 gross, 108 net, 7 liability and a 115 expense. Concurrent final reviews create a single 50 payment. Production moves 10 of material value and reconciles stock and ledger at 22 with zero variance. Restored sale 25 less cost 4 produced profit 21, closing stock 8 and zero dues. These local examples need independent acceptance.

## Evidence by original finding

|ID|State|Implementation evidence and remaining requirement|
|---|---|---|
|F05|Partial|WarehouseAccess and MFA controls from 22.2–3. config/operations.py restricts forwarded HTTPS to configured peer IPs. Verify hosted isolation, session revocation and cache policy independently.|
|F07|Partial|accounting.0003 seals journals and reversal pairs. See [accounting controls](ACCOUNTING_CONTROLS.md). Finance must reconcile discounts, input VAT, landed costs, tenders, returns and recurring approvals.|
|F11|Partial|[22.5 results](PERFORMANCE_REPORT.md) reduced cart queries from 170 to 12. At 100 sessions p95 remained 8.312 s. Obtain approved budgets, hosted measurements and external client credential controls before exposure.|
|F01|Blocked|apps/signup/readiness.py binds production enrollment to reviewed offers and published content. Hosting, mailbox, legal, domain and staging evidence still absent.|
|F03|Blocked|apps/subscriptions/portability.py scopes JSON and byte exports. scripts/audit_restore.py checks restored private image digest. Require coordinated offsite restore, cutoff, export completeness review and agreed recovery objectives.|
|F02|Blocked|Production disables simulated provider connections and execution. Require approved merchants, settlement, refunds, signature and reconciliation evidence. SSLCommerz and aamarPay sandbox work and bKash and Nagad fixtures cannot certify live operation.|
|F09|Partial|apps/accounting/operations_reports.py and dashboard calculations cover supplier groups, aging, inactivity, losses, employee sales, gross margin, expenses and dues. Need finance approval of definitions and structured expiry classifications.|
|F10|Partial|Request correlation, trusted proxy gate, job_health, synthetic queue recovery and operator query budget in tests/test_operational_reports.py. Prove alert delivery, retention, redaction, overload and recovery on approved infrastructure.|
|F13|Partial|POS labels, errors and receipts localized. scripts/browser_smoke.mjs exercises Bangla barcode feedback and English switching. BDT and Asia/Dhaka only. Complete translations, device, printer, scanner and browser acceptance outstanding.|
|F14|Partial|[Source inventory](CONTROL_INVENTORY.csv) enumerates 1,359 candidate controls and conditions across 78 files. Exhaustive state and mutation acceptance remains open.|
|F08|Resolved by scope|Owner retained orders and invoices and excluded shipment and delivery. Billing ends at invoiced. Simulated courier actions stay disabled in production. Reopen before advertising dispatch, fees, delivery or tracking.|
|F12|Partial|Owner retained all six areas. See operations below and tests/test_staff_production.py. Independent HR, inventory and finance acceptance and correction procedures outstanding.|
|F15|Blocked|Require preceding gates, independent signatures and authorized acceptance from 2–5 actual businesses. No pilot run here.|

## Enrollment, export and operations

Production operators must configure the canonical host, mail and proxy securely. If DJANGO_TRUST_PROXY_HTTPS=1 set DJANGO_TRUSTED_PROXY_IPS to the comma-separated actual proxy peer addresses. Require the proxy to overwrite forwarded protocol and reject direct backend traffic. Test forged headers from an untrusted peer and normal HTTPS from the proxy. W005 and W021 require domain review.

Keep DJANGO_ENROLLMENT_APPROVAL unset until reviewed English and Bangla terms, privacy, refunds, retention and contact pages with working support email and eligible priced trial offers are published. Run `python manage.py enrollment_review` on the intended database. Only after professional and operator approval configure the exact fingerprint outside Git and reload. Changes require re-review. Confirm public comparison, registration and verification gates. A fingerprint alone cannot establish legal review.

Owner GET `/billing/{pk}/export/` rechecks membership and policy. JSON v2 keeps legacy keys and adds an explicit table list with scoped relationships and encoded files with SHA-256 digests. Treat as sensitive payroll, contact and document data. Protect downloads and temporary storage. Exclusions include authentication and OTP material, gift card hashes, public tokens, unverified registrations, raw integration payloads, staged imports and internal platform records. Use coordinated backups for recovery.

Run `python manage.py job_health --minutes 30` from a monitored scheduler. Route nonzero exits to an operator. Check delayed and review queues, confirm provider state before retrying and retain the request ID with the investigation. config/safe_logging.py and config/operations.py record selected identifiers and outcomes without bodies. No external alert destination was configured.

## Reports and controls

Use the existing books report routes with suppliers, employees, aging, inactive and losses. Supplier statements use current group and dated movements with opening balance. Employee sales follow original actor net of returns. Commission accrual requires its own permission and plan access. Aging measures days since last receipt. Inactive stock has positive balance, old receipts and no sales since the start date. Losses include negative corrections and damaged or scrapped returns. Gross margin subtracts COGS from net sales. Expenses exclude COGS. Dues are cumulative through cutoff.

Regenerate the source list with `python scripts/control_inventory.py`. For each applicable control record role, business, branch, warehouse, entitlement, resource state, language, viewport, action, expected outcome, persisted effect and audit ID. Compare anonymous and member, permitted and denied, enabled and expired, valid, invalid and duplicate requests. Browser tests sample real paths, Django tests exercise service and access decisions. Neither establishes every combination.

## Workforce and manufacturing

Use the workspace links at `/operations/{business}/{branch}/{op}/`. Plans must explicitly enable features. Existing plan entitlements remain unchanged. Branch-wide actions require complete branch access. Manufacturing checks the selected warehouse. Use fresh request keys for distinct actions.

- workforce.manage with workforce supports staff profiles for members, attendance and monthly targets against net sales. CRM segmentation requires crm.manage and books.view plus CRM and accounting access. Filter enrolled consenting customers by group and minimum sales since a date. No messages are sent.
- payroll.prepare and payroll.approve require payroll, workforce and accounting. Enter salary plus allowances less deductions for a month. Commission stays separate. A preparer and two distinct reviewers must be independent of the payee. The first approval records a vote. Final review rechecks permission and posts on the decision date in an open period. Rejection allows resubmission. Debit payroll expense 5310 for gross, credit Cash or Bank for net and deductions payable 2230 for withheld amounts. Treating deductions as liabilities is an accounting assumption requiring review. No automatic remittance, statutory calculation, bank transfer or final payroll reversal workflow.
- manufacturing.post requires manufacturing, purchasing and accounting. Save an immutable bill of materials with input SKU and quantity per output unit. Use one warehouse and active untracked simple or variable items. Lock balances in order. Consume each material at its weighted average with money rounding and receive the summed cost into finished stock. Production clearing 1320 must net to zero. No overhead, WIP or tracked ingredients.

## Upgrade and rollback

Back up PostgreSQL and matched private storage. Check custom codes 5310, 2230 and 1320 before migrating. Apply trading.0006_supplier_group and industry.0003_staff_and_production followed by industry.0004_operation_guards through Django migrate. Check migration status and plans before granting access. The guards depend on the existing immutable ledger function. Test on an isolated copy first. For rollback freeze writes, reconcile post-cutoff activity, restore matched code, database and files to an isolated target and verify totals and access before switching. An older build reading sample records cannot prove a lossless downgrade. Never drop newly posted operations to roll back.
