# UI-33.14 · Card settlement

Decision and dependencies before implementation. Distinct card amount fields on immutable POS receipts and return settlements default to zero for legacy records. Extend PostgreSQL receipt and settlement total guards. Reserve Card clearing (1040 asset) and Card fees (5330 expense). Reject chart collisions on upgrade. Keep prior combined bank amounts unchanged.

A sale or collection debits Card clearing against Receivables immediately. Owner-only manual deposit per receipt posts Bank net and Card fees against Card clearing gross. Reuse the locked business context, source document, journal pairs, posting event and audit. No external requests or sensitive card data. One settlement per source, no repeated bank credit. Owner verifies refunds from Bank with existing correction approval and original payment caps. A bank refund does not reduce the gross processor receivable. Keep mobile approvals separate.

Acceptance includes migration drift, amount and period guards, checkout replay, collection, duplicate deposit, branch and owner restrictions, fee accounting, original refund caps, wallet compatibility, receipts and responsive setup.

## Operator guide

1. Confirm the card terminal has collected the money. In POS choose All by card or enter just the card part alongside cash, bank or credit. The card field also appears when collecting invoice dues. Never enter a PAN, PIN, CVV or payment credentials. The amount posts immediately. A wallet component must be recorded separately because the entire wallet request awaits approval.
2. The owner opens Card deposits from POS or Money in the receiving branch. Check the receipt against the statement and enter the actual charge, including zero if free. Confirm the checkbox and record the deposit once. Settled lists gross, fee and net by receipt. Example: BDT 1,000 with a BDT 15 fee clears 1,000, adds 985 to Bank and records 15 of expense. Card clearing is an asset outside cash flow until settlement.
3. For a refund choose Card refund from Bank. Use the existing independent approval step. The owner must verify the real refund and post it. Only the refund portion after invoice dues and exchanges is paid out. The bank credit is capped at card payments on that sale and its POS collections less prior card refunds. Match against the bank statement separately. Do not use this workflow if the processor nets refunds against a future deposit.

## Scope and deployment

Both POS and accounting access are required for new card tenders. Settlement is per receipt and in full, on the current open business day. No batch importer, partial deposit, chargeback process, card terminal connection or external bank verification. Existing returns support one payout method per return. A mixed refund that requires multiple channels may require separate eligible partial returns. Do not override a rejected allocation. Check carefully before submitting because generic journal reversal does not support a posted card deposit.

Before upgrading take a verified backup, pause writers and check names and codes for collisions. Run `python manage.py migrate --plan` then `python manage.py migrate` to apply pos 0006, corrections 0003 and accounting 0007 together. Run `python manage.py collectstatic --noinput` and restart the application. Keep the prior build and backup. Do not downgrade after card activity. Reconcile postings and use a forward fix. The migration refuses removal when card evidence exists.

## Local results

UI-33-14 · 2026-12-26 · 25.3 manual card and wallet controls verified locally. Disposable PostgreSQL 73 passed in 66.00s including concurrent confirmation and schema round trip. Chrome 72 checkpoints including separate card and bank controls. Django clean, no migration drift. Inventory 1587 controls, 148 routes, 121 models. 11 original partials open. Release NOT READY. Run `python scripts/check_postgres.py --cards` and `python scripts/check_postgres.py --browser` separately. The first backend run preceded the queue template and had one failure. Subsequent runs passed 67 then 73 checks. The disposable upgrade test preserved a BDT 10 combined Bank payment and BDT 5 refund with zero card balances. Two concurrent confirmations of BDT 10 with fee 0.50 produced one deposit of BDT 9.50. Receipt checks cover HTML for all three paper sizes. No physical printing, real store data, live payment, hosting or customer acceptance was tested.
