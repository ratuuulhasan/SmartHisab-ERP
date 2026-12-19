# Phase 22.4 accounting controls

## Posting contract

Keep the tenant lock through document creation, movements, journal pairs and the posting event. PostgreSQL checks the event before insertion and requires a seal by commit. A purchase order carries no journal. Simple vouchers, opening balances and receipts must match the journal amount. A zero-cost stock opening can have no financial legs. Sale and return totals can differ from gross journal turnover because of cost of sales. The guard checks net Stock against signed movement value. Operation-specific tax and settlement calculations remain in services.

Only one reversal may reference a posted source. Mirror debit and credit pairs with the original amounts and multiplicities. Offset quantity, value and freight per variant. Keep the same business, branch, warehouse, contact, currency and total. Use an open date on or after the original. For supplier payments and book allocations, use a day on or after the latest allocation reversal for the item. This conservative rule prevents a later reversal from creating earlier available credit. An existing bank statement stays intact. Match the reversal separately when the bank reflects it.

Lock completed periods in the application timezone (Asia/Dhaka). Close a year only after locked periods cover every day exactly once. Dates inside a closed year remain blocked independently of period lookup. The existing policy permits dates outside configured calendars.

## Reproducible examples

Run `python scripts/check_postgres.py --accounting` with the project environment and local PostgreSQL tools. See `tests/test_accounting_controls.py`. These synthetic BDT amounts test existing rules and require independent finance review.

| Check | Expected result |
|---|---|
| Opening stock and receipt | 3 × 4 + 2 × 5 + 6 + 2 + 1.01 freight = 31.01. Freight splits 0.76 and 0.25. First unit average becomes 4.69. |
| Sale | 20 less 0.10 discount plus 1.99 output tax = 21.89. Cash 8 and Bank 12 leave 1.89 due. |
| One unit returned | 9.95 plus 1.00 tax clears the due and refunds 9.06 to Bank. Net tax 0.99. |
| Reconciliation | Stock 26.32 and profit 5.26. Supplier due 5 after paying 4.01. Bank change −1.07. Net cash and bank change 6.93. Both sides of the balance sheet total 33.25. |
| Separate bank example | Matched deposit 18.27 followed by a reversal leaves −18.27 outstanding until matched on the next statement. |

## Upgrade

Back up and verify a restore on an isolated copy. Check for incomplete documents and duplicate reversals before upgrade. Escalate discrepancies for finance review. Never delete history to make the migration pass.

```sql
SELECT d.id FROM trading_document d
LEFT JOIN trading_postingevent e ON e.document_id = d.id WHERE e.id IS NULL;
SELECT source_id, count(*) FROM trading_document
WHERE operation = 'reverse' GROUP BY source_id HAVING count(*) > 1;
```

Pause writers, allow for index creation, run `python manage.py migrate --noinput`, then `python manage.py migrate --check`. Compare trial balance, stock, receivables, payables and outstanding bank items before reopening. Existing rows are preserved. The index checks historical reversal uniqueness. New triggers do not certify old ledger entries.

If rollback is required, pause writes and inspect `python manage.py migrate accounting 0002 --plan` for dependencies. Only on an approved rollback to the previous code and schema, run `python manage.py migrate accounting 0002` to remove these guards. Verify restored reports before allowing writes. Never unlock a period to correct an entry.

## Remaining F07 evidence

Obtain approved examples for supplier discounts, input VAT, separate tender accounts and recurring expense approvals or signed exclusions. Have an independent accountant reconcile the supported cases. No compliance or release approval follows from local tests.
