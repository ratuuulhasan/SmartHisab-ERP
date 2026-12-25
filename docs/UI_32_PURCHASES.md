# UI-32 · Purchase receipt terms

## Contract before implementation

Keep purchase orders, existing trading URLs, purchase grants, branch and warehouse checks, subscription checks, supplier allocation, PostgreSQL locks, cutoff checks and idempotency. Compute terms on the server only when receiving goods. Old commands must retain the same digest. VAT and discount default to zero. No inference of tax eligibility or statutory rate.

Use an additive nullable trading.Movement.purchase_terms JSON snapshot protected by existing immutable movement guards. No backfill. Reserve Input VAT as a separate asset in the chart. Block conflicting custom accounts before use. Review migration compatibility for custom codes, old software and exports before deployment. Use the existing correction workflow for returns.

## Acceptance

Verify fractional and partial receipts, discount and rounding, stock value excluding recoverable tax, balanced postings, supplier due, payments, original-cost partial returns and reversal. Reject invalid values and operations without partial writes. Cover legacy commands, duplicate and changed keys, foreign warehouse, blocked subscription and period locks. Test browser form and API input and report actual results. Do not claim regulatory acceptance.

## Confirmed rule

For each received line use either a fixed reduction in BDT for the entire received line or a percentage of its gross value. One exclusive recoverable VAT percentage applies to the sum after discounts. Freight is untaxed and capitalized as before. Allocate VAT by differences of rounded cumulative taxable amounts in variant ID order. Store the original basis for partial returns. No bill-level discount, per-item rate, inclusive or nonrecoverable mode.

## Worked receipt and returns

Three items at BDT 10, 20% off, freight 3, VAT 25%. Debit Stock 27 and Input VAT 6, credit Payables 33. The stock value includes allocated freight. Purchase returns retain that freight policy, reverse the corresponding VAT separately and apply purchase variance only to pre-tax cost. Partial allocations use differences between cumulative rounded amounts so the last return clears the remaining paisa. The VAT report separates input activity from output tax. It does not determine eligibility, group by rate or produce a statutory return.

## Upgrade and recovery

Stop old application workers and writes, back up PostgreSQL, inspect migration plan and run python manage.py migrate followed by python manage.py migrate --check. trading.0008_purchase_terms checks reserved Input VAT / 1350 conflicts before adding a nullable snapshot. Resolve conflicts with the accountant before retrying. Old movements remain unchanged. Restart all workers together. Do not reverse the column or use old return code after adjusted receipts exist. For problems freeze posting, preserve journals and backups, fix forward or reconcile any later activity before a reviewed restore. No production migration performed.

## Local verification

UI-32-01 · Verified locally 2026-12-24. python scripts/check_postgres.py --purchase-regression passed 77 tests in 293.65s. After Bangla receipt error guidance and adding a fractional quantity case, python scripts/check_postgres.py --purchase-vat passed 8 in 52.49s including 7 overlapping tests. System check clean, no migration drift. python scripts/check_browser.py passed 58 Chrome checkpoints before the final Bangla error copy change. python -m scripts.ui_inventory --check passed. Restored a seeded demo backup into a separate local PostgreSQL cluster and applied trading.0008_purchase_terms. No pending migrations there. Preview http://127.0.0.1:8014/ returned 200 and protected /app/ and /platform/ redirected to login. No production deployment or statutory approval. Next UI-32-02, define tax groups and legacy handling. Remaining audit findings and commercial gates stay open.

## UI-32.2 · Sales and purchase VAT

Open Reports → Sales and purchase VAT (রিপোর্ট → বিক্রি ও ক্রয়ের ভ্যাট). Choose a branch and dates. The cards show selected-period activity only. The next table includes opening balances. Compare the rate table with the control activity and output ledger. A positive difference is an estimate. The report does not transfer money, alter balances or file a return.

Use each posted line's stored rate and tax. A later product tax change has no effect on earlier bills. For example, sales VAT of 2.50 less returns of 1.00 gives 1.50. With purchase VAT of 1.00 the estimated payable is 0.50. Returns are dated when posted. Reversing a prior receipt adjusts the reversal period using original allocations. Unknown rate differences are Unallocated. Never treat a missing snapshot as evidence of a zero rate. Amounts with no VAT posting and no recorded rate produce no rate row.

The existing books.view and books.export checks, full branch requirement, accounting subscription and owner-only consolidation apply. No schema or posting changes. Deploy with trading.0008_purchase_terms from UI-32.1 already applied. Rollback to UI-32.1 code retains the existing schema and VAT snapshots.

UI-32-02 · 2026-12-25. 29.3 completed locally for recorded VAT rates. PostgreSQL 13 focused tests passed in 116.61s and 41 related accounting/report tests passed in 195.81s (42 deselected). Chrome standalone 59 checkpoints passed including English and Bangla at 320, 390, 768 and 1366 px. Django check, migration drift and UI inventory clean. No schema changes. No statutory, pilot or release approval.

Run python scripts/check_postgres.py --purchase-vat and python scripts/check_postgres.py --purchase-regression with PYTEST_ADDOPTS set to -k "accounting or reporting or operational_reports" for the latter only. Then run python scripts/check_browser.py separately with Chrome configured, and python -m scripts.ui_inventory --check. An initial duplicate export assertion on the receipt form failed with HTTP 404 and was corrected to test exports only at the report. Concurrent Chrome run exceeded 240 seconds after 54 checkpoints. Standalone rerun passed with unchanged timeout. Physical devices and live services remain outside this check.
