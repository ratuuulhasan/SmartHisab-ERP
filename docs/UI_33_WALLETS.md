# UI-33.5 · Shop wallet posting design

UI-33-05 · 2026-12-26 · Manual bKash and Nagad shop ledger verified locally for 25.3. PostgreSQL 66 passed in 160.60s including duplicate requests, cashier restrictions, owner approval, fee, refund and withdrawal checks. Django check clean, no migration drift. Chrome 63 checkpoints including wallet input validation and Cash reset. Inventory 1537 controls, 146 routes and 121 models. Card remains under Bank. Live merchant settlement and hosting unverified. Release NOT READY.

Owner-selected policy. One bKash or Nagad component per checkout or due collection can accompany existing tenders. The cashier submits a transaction ID and actual fee. Approval is a separate owner action. The whole payment waits, including any cash component. No receipt, stock movement, customer balance, wallet balance, usage or journal is created while the request waits. These are shop books. They cannot initiate or verify a provider payment or change subscription coverage.

Reserve distinct system account names and codes after checking historical custom accounts. Keep the existing Cash and Bank semantics. A new immutable tenant-owned wallet record links one posted document to its wallet, reference and amount. PostgreSQL must enforce document ownership and uniqueness of normalized references per business and provider. Extend receipt and return sum guards without changing existing values. Abort upgrades on account collisions.

Existing POS permissions govern collection. Existing correction approvals govern refunds. Credit the original wallet only up to its remaining amount on that sale including collections, after applying customer due and exchange credit. Prevent another tender from bypassing the wallet limit. Use the existing branch lock, atomic posting, periods and idempotency keys. Record the actual fee on the payment as a separate expense leg. Withdraw the available balance to cash or bank without charging the fee again. Transfers require books.post, full branch and accounting entitlement. Include wallet assets in cash flow but keep them outside bank statement matching and cash drawer totals.

Verify migration checks, split and duplicate checkout, cross-tenant scope, partial refunds, transfer fees, insufficient balances, reversals, financial reports and controls on disposable PostgreSQL.


## Shop procedure

1. In POS choose bKash or Nagad for a sale or due collection. Enter the gross amount, actual charge (zero if none) and transaction ID. Never collect a PIN or OTP. Keep the original shift open.
2. The owner opens POS → Review wallet payments → Pending in the same branch, checks the real merchant statement and confirms the amount, fee and ID before approving. Reject incorrect requests and resubmit with a fresh key. Rejection does not undo an external transfer.
3. Check Decisions and receipts before handing over goods. Stock is not reserved. Approval rechecks current permissions, business rules and stock. If posting fails after funds arrive, reconcile manually before attempting a new payment. Resolve pending requests before closing the shift.
4. In Money compare branch balances with provider records. A gross payment of BDT 100 with a fee of 2 adds 98 to the wallet and records 2 in expenses. A withdrawal to Cash or Bank requires its own reference. The fee is not deducted twice.
5. For an approved sales return record the actual refund ID when posting. Refunds reduce the wallet asset and do not reverse the provider fee. Both unrefunded gross payment and available branch balance limit the payout. Reconcile insufficient funds externally. No wallet top-up, automated disbursement or provider verification is included.

## Upgrade and recovery

Use a verified backup and rehearse on an isolated PostgreSQL copy. Review python manage.py migrate --plan and apply python manage.py migrate before restarting Passenger. Investigate custom account collisions with codes 1020, 1030 or 5320 before proceeding. Development enables the workflow. Other environments require SHOP_WALLETS_ENABLED=1. Resolve all pending requests before disabling it. Preserve evidence and use a forward fix after postings. Never roll back by deleting wallet records. No live database was upgraded here.

## Reproduction

Run python scripts/check_postgres.py --shop-wallets and python scripts/check_browser.py with PostgreSQL tools in PATH and CHROME_BIN configured. Run python -m scripts.ui_inventory --check for static references. Browser checks exercise the payment inputs and reset to Cash. The approval and posting assertions run through Django and PostgreSQL.
