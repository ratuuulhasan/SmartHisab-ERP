# Phase 22.10 · Pilot entry evaluation

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. The entry decision remains HOLD. The findings below record the exact 96919af baseline.

## Initial assessment

21 December 2026 · P22-10 · Assessed revision 96919af · **Pilot HOLD · Commercial release NOT READY**

The entry review is complete. Real customer testing is blocked. No customer was contacted, enrolled or charged by this work. No real customer records were used. The [pilot findings register](pilot/FINDINGS.md) contains no accepted participant, signed daily close, customer feedback or independent exit decision. Zero observed customer trading days. Incident frequency, acceptance rate and real customer satisfaction are unknown. No invitations, deployment, expansion or release are authorized by this report.

## Entry decision

|Gate|Assessment|Required evidence and responsible reviewer|
|---|---|---|
|F01 environment and policies|Blocked|Operations needs an approved cPanel host, TLS, proxy and private routing proof, monitored schedules, working contact channels and professionally reviewed policies. The owner confirmed no host at 22.9.|
|F02 settlement|Blocked|Payments lead must reconcile each included service and independently confirm disabled exclusions. The simulated payment approvals used no real money.|
|F03 recovery and portability|Failed|Data operations must resolve P22-08-R1, verify allowed export content and prove encrypted offsite restoration including file and cutoff reconciliation within agreed objectives.|
|F05 access|Failed|The direct proof route denied the business owner but the export carried the payment image and internal approval note. Security must retest every status, both download paths, permissions, cache and revocation. No cross-business disclosure was established.|
|F07 finance|Blocked|Finance must sign independent opening balances, weighted costs, discounts, VAT, payment accounts, corrections, variance and period policy examples.|
|F11 capacity|Blocked|Database and API owners must establish worker, memory, latency and credential limits and demonstrate expected load with actual hosted cron.|
|F15 governance|Blocked|Release owner needs evidence for retained scope, independent security, finance and operations signatures, then separate pilot authorization.|
|Participant readiness|Unverified|No business-specific consent, approved data fields, devices, staffed roster, secure contact sheet, fallback or incident rehearsal evidence supplied.|

The existing twelve unresolved parents include all seven P0 gates. The two failed assertions are one child issue under F03 and F05. F08 remains limited to orders and invoicing. Eligibility requires independent resolution of the remaining [scope findings](PHASE_22_ISSUE_TRACKER.md). A narrower pilot cannot waive the privacy issue.

## Scenario evaluation

The customer column records evidence for the proposed pilot only. PT09 is deliberately restricted to synthetic data. Keep its safety drill separate even during an approved pilot.

|ID|Local evidence and limitation|Real customer status|
|---|---|---|
|PT01|Registration, verification, trial, staff access and branch switching exercised. No signed setup or live email receipt.|Unobserved|
|PT02|Import review, variants, opening balances and duplicate checks exercised. No approved customer file or signed count.|Unobserved|
|PT03|Chrome exercised supplier order, partial receipt, freight and payment. Simulation reconciled supplier due.|Unobserved|
|PT04|Cash, credit, split payments, change, discounts and tax exercised. No physical drawer count.|Unobserved|
|PT05|Due collection, linked returns, exchange and original inventory costs exercised. No actual bank settlement.|Unobserved|
|PT06|Adjustments, movements, transfers and valuation reconciled locally. Physical custody and recount require witnesses.|Unobserved|
|PT07|Chrome produced 58 mm, 80 mm and A4 output and closed a shift. Physical print quality and reviewer sign-off pending.|Unobserved|
|PT08|Synthetic reports, support tickets and replies exercised. A signed daily worksheet and staffed escalation remain missing.|Unobserved|
|PT09|Local access denials, retries, expiry and restore evidence exist. Export confidentiality failed. Independent hosted recovery pending.|Synthetic only, no approved drill|

## Synthetic reconciliation

One PostgreSQL simulation test ran six isolated sectors in 93.36 seconds. The test checks account totals against independently calculated fixture expectations, compares movements to balances by warehouse and variant, and checks party balances, profit and the balance sheet. It also checks each store's receipts against the other simulated businesses. Values are BDT except counts and units.

|Sector|Journals|Pairs|Units|Stock|Profit|Output tax|Assets|Cash|Bank|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|shoe|17|36|15|75.00|22|5.80|187.80|38.80|64.00|
|clothing|17|36|15|75.00|22|5.80|187.80|38.80|64.00|
|super shop|19|41|16|80.00|27|6.80|203.80|49.80|64.00|
|cosmetics|19|41|16|80.00|27|6.80|203.80|49.80|64.00|
|electronics|21|46|15|75.00|32|7.80|209.80|60.80|64.00|
|wholesale|17|36|15|75.00|22|5.80|187.80|38.80|64.00|

All 110 posting journals and 236 debit and credit pairs reconciled in these fixtures. Each business ended with customer due 10 and supplier due zero. For example, the shoe fixture's cash 38.80, bank 64, stock 75 and receivables 10 sum to assets 187.80. The test code in tests/test_business_simulation.py uses ten units at 4 and ten at 6 for an average of 5. These internal examples do not constitute independent financial approval.

## Handoff before any future invitation

1. Resolve P22-08-R1 in a separately authorized change. Rebuild the package, verify all release gates and obtain independent review. Reassess against the new digest. The previous archive contains the defect.
2. Obtain an approved staging target and complete [host verification](PHASE_22_9_STAGING.md), [deployment checks](PRODUCTION_DEPLOYMENT_CHECKLIST.md) and the [commercial checklist](RELEASE_CHECKLIST.md). Rehearse safe stop, restoration and revocation using synthetic transactions.
3. Require a signed [entry decision](pilot/ACCEPTANCE.md) and separate written permission before any customer activity. Use a restricted copy of the [Bangla store record](pilot/STORE_RECORD.md) for each candidate and store. Never commit completed records.
4. Follow the [pilot sequence](PILOT_TEST_PLAN.md) with one supervised store first. The proposed Phase 20 rollout permits up to two further stores sequentially. The F15 target is 2–5 businesses. Two or three satisfy both proposals if separately authorized. No count, dates or participants are approved. Five consecutive reconciled trading days per store remains a proposal.
5. Keep the existing system authoritative. Use a one-to-one shadow reference, collect funds and issue official receipts once. Verify source totals independently, review every [daily close](pilot/DAILY_CLOSE.md) and pause on any unexplained difference, duplicate, privacy concern or uncertain payment. Follow [incident response](pilot/INCIDENT_RESPONSE.md). Do not induce real failures.
6. On exit or withdrawal, account for unresolved transactions, revoke temporary access, complete authorized return and retention actions, and collect separate owner and independent reviews. Require a fresh decision for any expansion.

## Baseline execution evidence

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain. The eight cron commands, restored JPEG, prior-code reads, Passenger import, HTTPS redirect and redacted logs passed locally. pip check, all 17 applicable runtime pins and the 322-member staging archive checksum and CRC passed. The archive still includes the payment defect. Do not deploy it.

Reproduce using the project virtual environment and CHROME_BIN with disposable PostgreSQL. Run the commands independently. The simulation is included in the broader regression and the release gate overlaps that suite.

```powershell
python scripts/check_postgres.py --simulation
python scripts/check_postgres.py --release-gates
python scripts/check_postgres.py --audit --rollback
python scripts/check_browser.py
```

This records pre-remediation evidence. See [current status](PROJECT_STATUS.md) for subsequent retests. No pilot approval.
