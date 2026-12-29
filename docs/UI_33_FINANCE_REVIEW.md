# UI-33.20 · F07 finance review worksheet · 27 December 2026

UI-33.28 · [Separate two-day reconciliation](UI_33_FINANCE_CLOSE.md) adds next-day collections, settlements, partial card and wallet refunds, retry checks and historical balances. Both worksheets require independent review.

Local acceptance fixture in BDT. The following expectations are fixed before running the application. The scenario uses existing services on a disposable PostgreSQL database. No provider transactions or real customer records. Rates and amounts are synthetic examples. Accounting and tax treatment require independent approval.

## One trading day

|Step|Independent calculation|Expected effect|
|---|---|---|
|Opening|A 3 × 4, B 2 × 5, bank 1000|Stock 22, equity 1022. Drawer float 25 is separate from posted sales cash.|
|Receive|A 3 × 8 less 25% = 18. B 2 × 7 less 2 = 12. Freight 3 splits 1.80 and 1.20 by discounted value. Input VAT 5% of 30 = 1.50.|Supplier bill 34.50. A 31.80 / 6 = 5.30. B 23.20 / 4 = 5.80.|
|Supplier payment and return|Pay 10 from bank. Return one A at original landed 6.60 plus 0.30 VAT. Carrying cost 5.30.|Payable 17.60, input VAT 1.20, favorable purchase variance 1.30.|
|Exchange|Sell B for 10 cash, exchange for one A at 10 before applying sales VAT.|Cash stays 10. Restore B at 5.80, issue A at 5.30.|
|Wallet sales|Sell A for 10 via bKash, B for 10 via Nagad. Confirm fees 0.20 and 0.30.|Balances 9.80 and 9.70 only after approval.|
|Discounted sale|Two A at 10 less line discount 2 and invoice discount 1. VAT 10% of 17 = 1.70. Collect cash 5 and card 4.|Customer owes 9.70. Card clearing 4 until settlement.|
|Partial return and collection|Return one A at 8.50 plus VAT 0.85 against due. Collect remaining 0.35 cash.|Receivable zero. Sales VAT 0.85. Excess input VAT 0.35.|
|Settlement and expense|Settle card 4 less 0.40. Approve actual utilities 7.25 from bank against estimate 700.|Bank 1000 − 10 + 3.60 − 7.25 = 986.35. Cash ledger 15.35, drawer 40.35.|
|Close|A 2 × 5.30, B 3 × 5.80. Net sold 3 A and 1 B.|Stock 28. Cost 21.70. Sales 38.50. Gross 16.80. Net 16.80 + 1.30 − 0.50 − 0.40 − 7.25 = 9.95.|

Assets 986.35 + 15.35 + 9.80 + 9.70 + 28 + 1.20 = 1050.40. Liabilities and equity 17.60 + 0.85 + 1022 + 9.95 = 1050.40. Closing liquid funds 1021.20. Require exact decimal agreement with stock movements, ledger, open items and reports. Investigate any difference before sign-off.

## Journal expectations

Each JournalTransfer records one matched pair. A balanced trial alone cannot detect an omitted voucher or two offsetting errors. Compare nonzero account balances directly, group posted pairs by document and check the full set of 15 per-document debit amounts. No journal is expected for a purchase order, waiting wallet or pending expense.

|Posting|Debit turnover in BDT|
|---|---:|
|Opening stock and bank|22.00 and 1000.00|
|Purchase, payment, return via clearing|34.50, 10.00 and 13.80|
|Cash sale of B, exchange return, replacement sale|25.80, 15.80 and 25.30|
|bKash sale, Nagad sale|25.30 and 25.80|
|Split sale, return via clearing, collection|38.30, 24.00 and 0.35|
|Card settlement and approved utilities|4.00 and 7.25|

Expected total debits and credits 1272.20 each. Closing debit and credit balances 1080.25 each. Distinguish gross journal turnover from sales revenue and cash received. Dashboard received purchases include input VAT and freight less returns (34.50 − 6.90 = 27.60). Recognized sales exclude VAT.

## Independent review record

Use python scripts/check_postgres.py --finance-review with PostgreSQL tools on PATH. Inspect tests/test_finance_review.py and recompute the worksheet independently before comparing actuals. Preserve the exact candidate hash, version, scope and redacted signed evidence externally. Do not include real invoices, credentials or private customer details.

- Accountant, date, commit, independent calculation reference ____________________
- Review VAT basis, rate grouping, discounts, freight and rounding residuals ____________________
- Review original return cost, carrying variance, partial refunds and exchange links ____________________
- Verify cash float, independent variance decision history, card settlement and merchant fees ____________________
- Verify approval controls, settlement allocations, reversals, locked periods and reconciliation ____________________
- Exceptions, follow-up owner, retest evidence and signed decision ____________________

Unsigned worksheets cannot close F07. This exercise does not establish tax compliance, merchant verification, host readiness or pilot acceptance.

## Coverage pointers

|Suite|Controls exercised|
|---|---|
|test_finance_review|One linked day, fixed account balances, vouchers, posting event count, full movement sums, fees, drawer close and report checks|
|test_purchase_vat|Per-line discounts, fractional units, VAT residuals, rate history, reversals, failed posting rollback and scope|
|test_accounting and test_accounting_controls|Statements, subledger controls, fiscal periods and locks, concurrent close, bank reconciliation, allocations, seal validation and exact reversals|
|test_corrections and test_pos|Replay, stock contention, discounts, inclusive tax, exchange rollback, original return cost and residuals|
|test_cards and test_shop_wallets|Pending funds, verified settlement, fees, refund caps, mixed payments, concurrent verification and tenant controls|
|test_recurring and test_variance_review|Unposted drafts, approval, rejection, variance reviewer separation, immutable history and concurrent decisions|

The day fixture uses tests/test_pos.counter stock and drawer setup. It does not infer a ledger cash receipt from the physical opening float. Expected numbers are independent of application pricing and reporting functions. The voucher check compares the multiset of per-document totals, alongside line-level and balance assertions. It does not independently certify every possible posting combination.

## Observed local results

Initial run 86 passed and one new assertion failed because it compared the rate table with the VAT position. Corrected the table selection and asserted both. Added voucher and dashboard checks. No application code or financial expectations changed. Final run passed 87 of 87 in 73.13 s. Django system check clear, no migration drift. Runs overlap.

|Metric (BDT)|Expected|Observed|
|---|---:|---:|
|Recognized sales|38.50|38.50|
|Net purchases on dashboard|27.60|27.60|
|Cost of goods sold|21.70|21.70|
|Gross margin|16.80|16.80|
|Net profit|9.95|9.95|
|Stock|28.00|28.00|
|Customer due|0.00|0.00|
|Supplier due|17.60|17.60|
|Excess input VAT|0.35|0.35|
|Cash, bank and wallets|1021.20|1021.20|
|Assets and claims, each|1050.40|1050.40|
|Trial turnover, each side|1272.20|1272.20|
|Closing trial totals, each side|1080.25|1080.25|

No unexplained variance in this fixture. No live payment, browser, hosted or independent accounting review conducted in this phase.
