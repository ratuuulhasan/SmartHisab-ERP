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
