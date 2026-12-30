# UI-33.36 · Independent accounting and report review

30 December 2026 · Review baseline 777d3fd. F07 High P0 and F09 Medium P1 remain partial. Pilot HOLD. Commercial release NOT READY.

## হিসাবরক্ষকের জন্য

শুধু আলাদা পরীক্ষার দোকান ব্যবহার করুন। বিক্রির টাকা আর হাতে পাওয়া টাকা আলাদা করে লিখুন। প্রতিদিনের শেষে পণ্য গুনে মজুত, পাওনা, দেনা ও নগদ মিলিয়ে দেখুন। পরদিন টাকা আদায় বা পণ্য ফেরতের পর আগের দিনের রিপোর্ট আবার খুলুন। কোনো অমিল হলে কারণ ও সংশোধনের প্রমাণ ছাড়া অনুমোদন দেবেন না।

## Reproduce

Use the QA environment, PostgreSQL tools on PATH and `python scripts/check_postgres.py --finance-review`. The runner starts a disposable local cluster. All figures are synthetic BDT. Recalculate from the source steps before reading expected totals. Record the exact test revision, candidate digest, environment, business dates in Asia/Dhaka, reviewer role, independent expectation, observed amount, difference, explanation and retest reference privately. Do not commit transaction records or signed worksheets.

### F07 · Separate one-day shop

Recreate [the purchase, exchange, split tender and expense exercise](UI_33_FINANCE_REVIEW.md). Verify discounted items before input VAT, landed stock cost including freight, the original return amount versus carrying cost and the approved expense of 7.25 instead of the estimate of 700. Check actual tender fees and drawer float separately.

- Sales 38.50 less cost 21.70 plus purchase variance 1.30 less fees 0.90 and utilities 7.25 gives profit 9.95.
- Input VAT 1.50 less 0.30 returned, output VAT 1.70 less 0.85 returned. Difference 0.35 in excess input VAT.
- Inventory 28.00, customer due zero, supplier payable 17.60. Assets and claims each 1050.40. Closing trial debits and credits each 1080.25. Review tax treatment independently.

### F07 and F09 · Separate two-day shop

Follow [the two-day source steps](UI_33_FINANCE_CLOSE.md). Record daily activity separately from cumulative closing balances. After all day-two retries, compare the original day-one close again.

|Measure|Day one|Day two|
|---|---:|---:|
|Employee net sales for that day|30.00|−10.00|
|Supplier group opening|0.00|10.50|
|Supplier credits / debits|10.50 / 0|0 / 10.50|
|Supplier closing|10.50|0|
|Customer closing|7.00|0|
|A units × cost|1 × 4|1.5 × 4|
|B units × cost|3 × 5|3.5 × 5|
|Closing inventory|19.00|23.50|
|Daily profit|16.80|−6.00|
|Assets and claims each|149.30|132.80|

At the second close, cash 5 + bank 92.10 + bKash 4.80 + Nagad 6.90 = 108.80. Add inventory 23.50 and input VAT 0.50 to get 132.80. Equity 122 plus cumulative profit 10.80 gives the same amount. Card clearing is zero. Closing trial totals each equal 142.00.

## Definitions requiring reviewer acceptance

- Employee reports attribute returns to the original salesperson on the return date. Supplier reports use the current group for historical entries. A later group change can reclassify prior amounts.
- Stock age measures days since the latest positive movement per warehouse and SKU. Both returns reset age to zero on day two. The last sale stays on day one. Both SKUs qualify for the day-three no-sales report at age one if no further activity occurs. This measure does not give the age of each remaining unit.
- Dashboard expiry shows up to ten eligible positive balances through today plus 30 days, including overdue batches. Review a separate expired write-off of two units at weighted average 6 each. The 12 loss must appear once under expired stock. Check damage and count shortages separately from expiry warnings.
- Review posting locks, exact reversals, retry behavior and unexplained differences against the original journal and movement records. Keep F07 and F09 decisions separate in the private [pilot evidence register](UI_33_PILOT_ENTRY.md). No provider settlement, live accounting, statutory approval or customer acceptance is established here.

## Local verification

The isolated PostgreSQL finance run passed 94 tests in 77.82 seconds with no failures or skips. Both close scenarios matched, including the added dated operational rows, supplier movements and inactivity boundary. The run also included supplier grouping, expiry window, four stock loss cases, period and reversal controls, concurrent approvals and last-unit checkout. No discrepancy was reproduced in these cases. Django and pip checks passed, no migration drift was detected and the disposable server stopped.

Candidate SHA-256 `6b196a38547545e42f61e4e10096fef98aa01cb901b55f0dbd35a54bbf2bc765` matched the local archive. The packaged source paths had no changes since c5dbdc5. Tests ran from the checkout. No independent sign-off was supplied.
