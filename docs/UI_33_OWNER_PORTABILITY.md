# UI-33.19 · Owner data portability · 27 December 2026

## Scope and acceptance contract

Use the existing GET /billing/<business>/export/ snapshot. Add four tables to format_version 2 without changing existing keys. Consumers must tolerate additional table names. No new model, migration, role, public endpoint, posting operation or changes to access policy. Use explicit columns and the existing business_id filter in apps/subscriptions/portability.py. Continue requiring selected active ownership and current export entitlement before preparation and again before release.

- accounting.ExpenseSchedule includes the branch, category, label, estimate, dates and active flag. Preserve inactive schedules. The estimate is not an expense posting.
- accounting.ExpenseDraft links the schedule and due date to the decision and optional document. A null decision time means pending. A rejected draft has no posting. Use the linked trading.Document for actual expense value. Exclude the idempotency key.
- trading.StockThreshold identifies warehouse, product and minimum in stock units. Preserve explicit zero and fractional quantities. An absent row means no configured threshold.
- pos.WalletRequest includes request and shift IDs, operation, provider, status, creation and decision times and document link. Only approval links a posting. Omit the raw payload, key, digest, reviewer ID and request reference. Do not infer money received from a request. Existing accounting.WalletEntry remains the source for posted references, amounts and fees. No subscription payment fields change.

Require exact column tests, both buffered and spooled downloads, tenant switching, decimal precision, all decision states, no secret markers, retained access rechecks, expiry policy and unchanged prior projections. Keep the download private. The file still contains business and personal information and is not a recovery backup.

## মালিক যেভাবে তথ্য নামাবেন

১. সঠিক দোকান বেছে নিয়ে সাবস্ক্রিপশন ও সহায়তা পাতায় যান।
২. “ব্যবসার তথ্য ও বাতিলের আবেদন” অংশে “ব্যবসার তথ্য নামান” চাপুন। এক্সপোর্টের অনুমতি থাকলেই লিংকটি দেখা যাবে।
৩. ফাইলে এই ব্যবসার সব শাখার তথ্য থাকতে পারে। নিরাপদে রাখুন। সহায়তা চাইতে পুরো ফাইল পাঠাবেন না।
৪. নিয়মিত খরচের আনুমানিক অঙ্ক বা যাচাইয়ের অপেক্ষায় থাকা ওয়ালেটের অনুরোধকে জমা বা খরচ হিসেবে গণনা করবেন না।

## Review and deployment

The [field inventory](UI_33_EXPORT_FIELDS.csv) now includes 93 projected models out of 121. Compare against 4f7eba2. Only the four named projections should differ. The remaining 28 models include authentication, platform and internal records. Do not infer that they should all be exported. See the [independent review checklist](UI_33_EXPORT_REVIEW.md).

Ship the Python and template changes together after approval. Verify downstream JSON readers tolerate new tables. Reverting to the previous code removes the four tables on future downloads without changing the database. It cannot recall previously downloaded files. No remote rollout performed.

## Local verification

- python scripts/check_postgres.py --export-review on isolated PostgreSQL. Initial 80 passed in 83.33 s. Final run including both expiry policies and bilingual notice checks passed 82 in 84.58 s. Runs overlap. Django system check clean and no migration changes detected.
- tests/test_owner_portability.py covers three decision states in two delivery modes, inactive schedules, zero and fractional limits, expense estimate versus posted total, wallet links, fee, excluded fields and switching to a second business. Existing suites cover denial on membership loss, warehouse access, payment proof, reports, subscriptions and posting.
- python -m scripts.ui_inventory --check passed. Compared the previous and current CSV by raw rows and verified the four intended changes and local document links. No browser, staging, device or independent review in this run. P22-08-R1A remains open.
