# SmartHisab ERP controlled pilot plan

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

## Phase 22.10 · Entry on hold

See the [current evaluation](PHASE_22_10_PILOT.md) and blank [Bangla store record](pilot/STORE_RECORD.md). Use only a private copy after approval. PT09 uses synthetic data exclusively. The following earlier proposal is subject to current entry gates.

14 December 2026 · P20-01 · **HOLD — no customer enrollment or live posting authorized**

This is a proposed protocol. No customer has tested this pilot. The inspected application baseline is d65ce49. Record the exact candidate separately before approval. Phase 19 evidence was unavailable in the repository. No intervening sign-off is assumed.

## Who uses what

|When|Responsible person|Working document|
|---|---|---|
|Before any invitation|Release owner and independent reviewers|[Entry and exit gates](pilot/ACCEPTANCE.md) · [Open findings](pilot/FINDINGS.md)|
|Before cutover|Business owner and implementation lead|[Customer onboarding](pilot/ONBOARDING.md) · [Owner guide](pilot/OWNER.md) · [Subscription](pilot/SUBSCRIPTION.md)|
|Opening data|Stock lead and accountant|[Import](pilot/IMPORT.md) · [Inventory](pilot/INVENTORY.md) · [Accounting](pilot/ACCOUNTING.md)|
|Each shift|Cashier and supervisor|[Cashier guide](pilot/CASHIER.md) · [Invoice printing](pilot/PRINTING.md)|
|Each close|Cashier, stock lead, accountant and owner|[Daily verification and worksheet](pilot/DAILY_CLOSE.md)|
|Problems or feedback|Customer and support lead|[Support workflow](pilot/SUPPORT.md) · [Bug template](pilot/BUG_REPORT.md) · [Feedback form](pilot/FEEDBACK.md)|
|Disruption or data concern|Incident lead and recovery operator|[Incident response](pilot/INCIDENT_RESPONSE.md) · [Backup and recovery](pilot/RECOVERY.md)|

## Proposed pilot design

Start with one consenting, single-branch BDT retailer, one warehouse and one register. Add at most two further businesses sequentially after a reviewed close and explicit expansion approval for each. Prefer ordinary stock with documented costs. Require named owner, cashier, stock custodian, independent reviewer, finance reviewer, support lead, incident lead and backup operator with substitutes. Separate requesters from approvers. A missing independent reviewer is a stop condition.

Use Asia/Dhaka and an agreed cutover time. Keep the existing system as the authoritative record during parallel operation. An authorized shadow entry references the original event once. Collect funds, issue the official receipt, adjust physical stock and contact the customer only once through the agreed system. Suppress external dispatch, messaging, automatic collection and storefront sync in the shadow environment. Rehearse refunds, duplicate recovery, payment failures, expiry, cross-tenant denial and destructive recovery only with synthetic fixtures. Never manufacture business events in a real account.

## Sequence and evidence

1. **Today — preparation only.** Assign owners in the restricted pilot record, review [security](SECURITY_AUDIT.md), [capacity](PERFORMANCE_REPORT.md) and the [remediation register](FINAL_FIX_TASKS.md). Use synthetic fixtures for training. Only separately authorized staff may stage or deploy.
2. **Before data access.** Complete the entry gates and record the signed scope, devices, service hours, rollback owner, approved data fields, retention dates and recovery objectives. A blank gate means hold. Keep secrets and real records outside Git and chat.
3. **Opening.** After written pilot authorization, capture signed control totals and a recoverable backup. Complete onboarding and independently recount opening quantities, customer and supplier balances, cash and bank. Log the last legacy document and first shadow reference. Do not proceed on a difference.
4. **Days 1–5 per store, proposed.** Observe every in-scope transaction, review exceptions at midday and complete the worksheet each business day. On day one the supervisor watches opening, first sale and close. On days two and three review genuine credit, purchasing and stock movements if present. On days four and five check repeatability, user feedback and recovery records. A missing scenario remains unobserved. Extend by agreement or retain the limitation.
5. **Exit or withdrawal.** Stop new shadow entries, reconcile every outstanding transaction and document who owns follow-up. Return approved exports securely, revoke temporary access, schedule retention or disposal under the signed policy and obtain owner acknowledgment. A failed pilot returns to the agreed authoritative workflow. No automatic conversion to paid service.

## Scenario register

Record once per business and candidate in a private copy. For each case capture date, role, actual result, status (pass, fail, blocked or unobserved), evidence reference, reviewer and issue ID. Mark synthetic runs explicitly. No scenario below has a customer result yet.

|ID|Action|Expected evidence|
|---|---|---|
|PT01|Verify registration, subscription coverage, setup and staff access|One business, correct defaults, authorized branch, usable shift and denied unauthorized functions|
|PT02|Validate product file and reconcile openings|No duplicate identifier, correct variant and signed opening totals|
|PT03|Order, receive partially, settle supplier invoice|Only received goods enter stock. Supplier open items equal payable control|
|PT04|Cash, split and named credit sale with approved discount and tax|One invoice each, correct change, stock cost, drawer and receivable|
|PT05|Collect a due and review a linked partial return or exchange|Collection reduces due once. Original cost and authorized settlement reconcile|
|PT06|Count stock and review an approved correction|Physical quantity equals movement ledger and valuation equals control|
|PT07|Preview authorized paper size and close shift|Readable document, no duplicate charge, reviewed count and variance|
|PT08|Run daily controls and verify owner support access|Signed worksheet, no unexplained differences and private ticket handling|
|PT09|Synthetic resilience rehearsal|Denied cross-tenant access, safe retry, expiry enforcement and independently verified restoration|

Do not test access boundaries using someone else's real business. Any unexplained financial difference, missing posting, uncertain payment or privacy concern triggers [incident response](pilot/INCIDENT_RESPONSE.md). Passing a local run does not authorize the pilot or a wider launch.
