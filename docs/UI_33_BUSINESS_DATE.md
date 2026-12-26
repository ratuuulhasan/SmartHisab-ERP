# UI-33.13 · Shop currency and daily cutoff

## Existing operating scope

The shop ledger uses BDT. Django stores aware timestamps and uses Asia/Dhaka for the local date. Setup step 5 confirms these fixed choices. It does not convert money, write a separate tenant timezone or rewrite posted transactions. The interface language and the cashier's device timezone do not select the accounting day. A manually dated purchase is still subject to its existing date and period rules. This scope does not change subscription pricing or provider contracts.

## Midnight consistency

The sales day changes at 00:00 in Dhaka. POS and correction services take one business date when checking the open period and use it for the document. During an exchange, the linked replacement receives the return's date internally and checks that period again. No new browser or API date input is accepted for POS. A replay returns the original receipt. A new sale gets a fresh date. A pending wallet request is not a posting and keeps the existing approval workflow.

The initial PostgreSQL run reproduced two failures with 47 passes. The test advanced the UTC clock from 17:59:59 to 18:00:00 after the open-period check. The unpatched sale and return were dated a day later than the date checked. No historical data was inspected or rewritten.

## Verification

Use PostgreSQL tools on PATH and run `python scripts/check_postgres.py --business-date` on the disposable cluster. Run `python scripts/check_postgres.py --browser` with Chrome for setup navigation. Check rejected currencies and timezones, setup progress, BDT receipts, replay across midnight, next-day totals, exchange dates, journals, balances, wallet approval and existing period locks.

The corrected suite including shop wallets passed 58 tests in 80.86s. Daily net sales were BDT 10 before the cutoff and BDT 20 afterward, with no duplicate on replay. The exchange posted both documents to the same checked day. Django system and migration drift checks passed. No migration is needed.

Chrome passed 71 checkpoints including the setup currency and time confirmation at 320, 390, 768 and 1366 CSS pixels. Django tests covered both languages. This is local evidence only.

## Expansion boundary

Any future currency or time zone expansion needs explicit business rules for the ledger currency, rate source, precision, realized differences, reporting cutoffs, periods, existing documents and historical migration. No such conversion is included here.
