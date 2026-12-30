# UI-33.38 · Payroll, commission and material cost

30 December 2026 · F12 partial. Baseline d1d1970. Local synthetic BDT fixtures only. No payments sent. Pilot HOLD. Commercial release NOT READY.

Run `python scripts/check_postgres.py --workforce-review` in the QA environment with PostgreSQL tools on PATH. The command uses a temporary loopback database. The local archive digest matched `6b196a38547545e42f61e4e10096fef98aa01cb901b55f0dbd35a54bbf2bc765`. Packaged source paths were unchanged from c5dbdc5. Tests ran from the checkout.

## Independent checks to repeat

Use separate test shops. Record the participant role, candidate digest, test revision, date, expected and observed balances, variance and decision in a restricted record. Do not store employee details or payroll documents in Git.

### বেতন ও কমিশন

একই কর্মীর বেতন ও কমিশন আলাদাভাবে মিলিয়ে দেখুন। প্রথম অনুমোদনের পর ব্যাংক বা নগদ থেকে টাকা কমবে না। দ্বিতীয় অনুমোদনের আগে প্রথম ব্যক্তির অনুমতি সরিয়ে নিলে বেতন পোস্ট হবে না।

|Check|Expected and observed locally|
|---|---|
|Salary and allowance|100 + 15 = 115 payroll expense. Withhold 7 as a separate liability. Net 108 on either Cash or Bank.|
|Seller accrual|Sale 10 less cost 4 earns commission 1 at 10%. Bank opens at 200 and closes at 92 after salary. Commission payable stays 1. Combined profit 10 − 4 − 1 − 115 = −110.|
|Review controls|Preparer and payee cannot approve. First approval leaves the ledger unchanged. Losing the first reviewer's grant blocks the second vote and leaves payment empty. Competing final approvals in the separate 50 fixture produce one payment.|
|Corrections|Rejection permits resubmission. Locked period blocks payment. Verify handling of a mistake after posting separately.|
|Workforce and CRM|Attendance recorded. Sale 10 against target 42 leaves 32. Segment minimum 10 includes the customer, 11 excludes them. SMS consent filter and insufficient permissions tested.|

### উৎপাদন ও বিক্রির খরচ

একই গুদামে দুইটি উপকরণ থেকে দুইটি পণ্য তৈরি করুন। তৈরির সময় মজুতের মোট মূল্য অপরিবর্তিত থাকবে। একটি পণ্য বিক্রির পর বাকি কাঁচামাল ও তৈরি পণ্যের মূল্য আলাদা করে মিলিয়ে দেখুন।

- Material A starts at 3 × 4 and receives 2 × 9. Weighted average is 30 / 5 = 6. B starts at 2 × 5.
- For two finished units use 2.5 A costing 15 and 1 B costing 5. Finished stock receives 20. Posting the same request again returns the same run. Net production clearing is zero and stock reconciles at 40.
- Sell one finished unit for 20. Cost 10, profit 10. Remaining A 15, B 5 and finished stock 10 match stock and ledger at 30. Separate tests cover insufficient stock and revoked warehouse access.

## Evidence and limits

42 passed in 35.02 s including nine staff and production cases and related engagement, accounting and operational report checks. No failures or skips. Django checks and pip check passed, no migration drift, disposable database stopped. No runtime defect reproduced.

The [original scope](PHASE_22_6_EVIDENCE.md) requires independent acceptance. Review the deductions liability, commission settlement, payroll and production corrections before offering these workflows. No automatic remittance, statutory payroll certification or live bank transfer was tested. Manufacturing covers one warehouse and untracked materials at weighted average. Overhead, work in progress and tracked ingredients are outside this exercise. Keep F12 open in the [pilot review](UI_33_PILOT_ENTRY.md).
