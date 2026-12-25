# UI-32.3 · Monthly expense approval

## Contract before implementation

Add tenant-owned monthly schedule and due item records in accounting. Require current branch, active membership, owner approval, books and accounting write access. No new employee grant. Unique branch schedule name, unique schedule due date, server-generated posting key and a unique journal link. No existing records change. Generate drafts only. Scheduled work must check eligibility and never move money. Use the existing atomic expense command for approved paid items. Preserve audit, locked periods, archive checks, branch scope and duplicate protection.

Test short months, catch-up, approval and rejection, schedule stops, concurrent submissions, inactive coverage, wrong tenant, branch and staff, rollback and reversal. Confirm bilingual page rendering, accounting balances, migration and command behavior on disposable PostgreSQL.

## Owner guide

Open Money → Monthly bills for the selected branch. Create an expense category first if the list is empty. Give the bill a distinct name, estimated amount in BDT and first due date today or later. A draft appears immediately if due today. Otherwise the scheduler creates it when due. A bill anchored to the 31st uses February's last day and returns to the 31st in March.

Open Review bill after paying. Enter the actual total, the payment date from the due date through today and Cash or Bank. Confirm that you paid and have not recorded it elsewhere, then approve. Check bill history and the normal expense ledger. Each draft has one posting key. Recording the same payment separately through the general expense screen or a second schedule is not detected. Skip closes just one draft. Stop permanently ends future generation, leaving existing drafts for review. Use a new name if replacing a stopped plan. Reverse posted mistakes in the normal accounting workflow. A reversal never reopens a draft.

টাকার হিসাব → মাসিক বিল খুলুন। দোকান ভাড়া বা বিদ্যুৎ বিলের জন্য নাম, খরচের খাত, আনুমানিক টাকা ও প্রথম তারিখ দিন। টাকা দেওয়ার পর বিল যাচাই করে আসল অঙ্ক, তারিখ ও নগদ বা ব্যাংক বেছে নিন। আগে অন্য কোথাও লিখে থাকলে এবার বাদ দিন। অনুমোদন দিলে খরচ খাতায় উঠবে। ব্যাংকে টাকা পাঠানো হবে না। ভবিষ্যতের বিল বন্ধ করলেও আগের খসড়া থাকবে।

## Operations

Back up PostgreSQL and review python manage.py migrate --plan. Apply accounting.0004_monthly_expenses and accounting.0005_monthly_expense_guards with python manage.py migrate. Check python manage.py migrate --check, restart Passenger and collect static files. Schedule python manage.py schedule_expenses hourly in the configured private environment. The business and schedule rows are locked in that order. Each run catches up at most twelve due months per eligible schedule in Asia/Dhaka. Failures roll back that schedule, report its internal ID and cause a nonzero exit. Check logs, correct the cause and rerun. Suspended or ineligible subscriptions do not post or generate drafts. Eligible schedules resume catch-up on renewal. Review older drafts before recording any expense. An inactive category blocks approval. Stop or replace the schedule and resolve outstanding drafts separately.

For rollback disable the job, preserve both tables and backups, and restore the previously compatible code. Do not drop history or undo a real expense through a database rollback. No live Cron installation, external transfers, payable accruals or automatic posting.

## Local verification

UI-32-03 · 2026-12-25 · 26.3 verified locally for monthly bills. python scripts/check_postgres.py --recurring passed all 10 tests in 65.90s, including concurrent scheduling and approval. No Django check errors or migration drift. python scripts/check_browser.py passed 60 Chrome checkpoints including owner creation, approval of BDT 47.50 against a BDT 50 estimate, and bilingual history. The browser run began before the final database guards. Final guards verified by PostgreSQL tests and an isolated upgrade. python -m scripts.ui_inventory --check passed (1496 controls, 143 routes, 117 models). No live Cron, payment, pilot or release approval.

Restored the seeded local backup on PostgreSQL and applied trading.0008 followed by accounting.0004 and accounting.0005. No migrations pending. Homepage 200, workspace and platform redirect to login. Earlier development check failed when the route existed before the view. Wiring completed and all subsequent checks passed.
