# UI-33.28 · Two-day accounting reconciliation

29 December 2026 · F07 · Starting revision afa5edf · Synthetic BDT amounts, Asia/Dhaka, disposable PostgreSQL. No real transactions. This extends the [single-day worksheet](UI_33_FINANCE_REVIEW.md) with a separate business fixture. Never combine their amounts.

## Expected values fixed before comparing results

Opening equity is 122. Bank opens at 100 and inventory at 22 (three A at 4 and two B at 5). A till float of 25 is used only for counting the first drawer. All sales prices are 10 per unit. There is no sales tax in this fixture. The single-day exercise separately covers output VAT, discounts, freight, exchanges and recurring expenses.

1. Receive two B at 5 on supplier credit. Recoverable VAT at 5% gives 0.50 input VAT, 10 inventory and 10.50 payable.
2. Sell two A for 5 cash, 8 card clearing and 7 on credit. Sell one B for 10 via approved bKash with 0.20 fee. Count 30 in the drawer. Revenue 30 less cost 13 and fee 0.20 leaves profit 16.80.
3. On the next business date open a drawer at zero. Collect the 7 due through Nagad. Until approved the debt stays open. After approval Nagad holds 6.90 and the fee is 0.10. Deposit the 8 card amount less 0.40 fee. Pay the supplier 10.50 from bank.
4. Return half an A for 5 from bank with verified card refund and half a B for 5 from the original bKash wallet. Restore costs of 2 and 2.50 respectively. Fees are retained. No physical cash moves on day two. The result for day two alone is −10 + 4.50 − 0.10 − 0.40 = −6.
5. Replay the same card settlement, supplier payment and both return requests. Expect the original records each time. Re-read day one's dashboard and historical statements after all corrections.

|Measure|First close|Second close, cumulative|
|---|---:|---:|
|Net sales|30.00|20.00|
|Cost of goods sold|13.00|8.50|
|Fees|0.20|0.70|
|Net income|16.80|10.80|
|Stock at cost|19.00|23.50|
|Customer receivable|7.00|0.00|
|Supplier payable|10.50|0.00|
|Card clearing|8.00|0.00|
|Cash ledger|5.00|5.00|
|Bank|100.00|92.10|
|bKash|9.80|4.80|
|Nagad|0.00|6.90|
|Recoverable VAT|0.50|0.50|
|Assets and claims, each side|149.30|132.80|
|Trial closing debit and credit, each side|162.50|142.00|

Second close cross-checks. Bank = 100 + 7.60 − 10.50 − 5. Inventory = 1.5 A × 4 + 3.5 B × 5. Cash, bank and wallets total 108.80. Assets = 108.80 + 23.50 + 0.50. Equity plus retained result = 122 + 10.80. Trial closing balances additionally include 8.50 cost and 0.70 fees on the debit side. Closing trial totals differ from journal turnover.

## Reproduce

Use the project virtual environment with PostgreSQL tools on PATH. Run `python scripts/check_postgres.py --finance-review`. Inspect `tests/test_finance_review.py`, especially `test_following_day_refunds_and_settlements`. Ledger totals are reconstructed from persisted debit and credit pairs independently of the report functions. Compare movements and balances, control accounts and open items, dated dashboard totals, profit, cash, trial and balance sheet. The second day uses a simulated clock.

## Acceptance boundary

Local synthetic checks cannot demonstrate bank clearance, provider settlement, accounting policy approval or tax compliance. An independent accountant should recompute both worksheets, verify source documents, statement matches, tax basis, fees, returns, period controls, reversals and any exceptions. Use the reviewer section of the single-day worksheet and retain dated redacted references outside Git. F07 remains partial. Pilot HOLD and commercial release NOT READY.

## Observed results

The final focused run of `test_following_day_refunds_and_settlements` passed in 84.47 seconds, 87 deselected. No Django check issues or migration drift. The checks included the following persisted values.

|Comparison|Expected|Observed|
|---|---:|---:|
|First close profit re-read after day two|16.80|16.80|
|First close AR and AP|7.00 / 10.50|7.00 / 10.50|
|First close assets and claims|149.30|149.30|
|Second day change in earnings|−6.00|−6.00|
|Both days net earnings|10.80|10.80|
|Final A and B quantities|1.5 / 3.5|1.5 / 3.5|
|Final A and B carrying values|6.00 / 17.50|6.00 / 17.50|
|Bank and posted cash|92.10 / 5.00|92.10 / 5.00|
|bKash and Nagad|4.80 / 6.90|4.80 / 6.90|
|Final AR, AP and pending card|0 / 0 / 0|0 / 0 / 0|
|Final assets and claims|132.80|132.80|
|Trial closing total per side by date|162.50 / 142.00|162.50 / 142.00|

The prior dashboard matched in full. Both dates had zero AR, AP and inventory control differences. Identical card deposit, supplier payment and return retries reused the original records. Cash drawers closed at 30 and 0. The second-day collection remained due until approval.

The broader `--finance-review` run passed 88 cases in 250.18 seconds including the original single-day case and the initial two-day checks. The focused run above additionally verified dated trial totals, open items, inventory control and exact item quantities added after the broader run started. The runs overlap. Both terminated cleanly. No production database was accessed.
