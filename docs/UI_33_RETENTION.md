# UI-33.10 · Subscription retention

Operator-only read model on /platform/analytics/. Use existing Coverage, business status events and verified subscription receipts. No migration, new permission, service writes or tenant ledgers. Keep the original trailing 30-day estimates separate.

Compare the prior month close with this month close (now for the current month). A previously active paid customer no longer active paid at close is lost, including grace, suspension, cancellation or expiry. A prior paid customer inactive at opening but active at close is returning. A customer active at both boundaries remains retained despite any intervening lapse. Count distinct renewing businesses by verified receipt date, including plan changes. Check Dhaka midnight, prepayments, duplicate renewals, suspension, cancellation, reactivation, partial months, missing history, permissions and empty denominators.

## Reading the report

Open Platform Admin → Subscription analytics → Monthly retention. The six rows include the current partial month. A business is counted once per category, regardless of its number of branches or users. The comparison uses Asia/Dhaka calendar dates. A change exactly at midnight on the first belongs to the new month. Closed months use the instant immediately before the next month begins. Today’s endpoint is the report timestamp.

| Column | Definition |
|---|---|
| Opening | Active paid immediately before this month began |
| Retained | Active paid at both ends |
| Lost | Opening minus retained, including suspension, cancellation, expiry and grace |
| New active | Active paid at close without any paid term starting before this month |
| Returned | Active paid at close with an earlier paid term but inactive at opening |
| Closing | Retained + new active + returned |
| First payment | First verified subscription receipt in the month |
| Renewed | At least one additional verified receipt in the month, including plan changes, one count per business |
| Suspended and cancelled | Subsets of lost by access status at close, even if coverage also ran out |

Retention and churn percentages use opening businesses only. Zero opening leaves both rates blank. New and returned customers do not offset losses. An account that joins and leaves between endpoints may appear in first payments without entering closing. Prepayments can precede activation. A business with two payments in its first month counts once in each receipt column. Verified payment history excludes rejected, pending and sandbox activity. Refunds affect the cash report only.

## Historical evidence and limitations

Use the latest coverage by start time and primary key at each cutoff. Reconstruct business access from business.activate, business.suspend and business.cancel events in timestamp and primary key order, starting from the normal active default. This avoids relying on delayed subscription jobs. Current flags take precedence for the current close. A warning counts paid-history businesses whose current access disagrees with the recorded state. Missing events that cancel one another cannot be detected. These are reconstructed figures, not certified historical snapshots. The trailing 30-day report still counts renewal payments rather than distinct renewing businesses.

## Verification

Run python scripts/check_postgres.py --retention, python scripts/check_browser.py and python -m scripts.ui_inventory --check. Use disposable PostgreSQL and synthetic accounts only. No live billing change or external requests.

UI-33-10 · 2026-12-26 · I.3 monthly retention verified locally. PostgreSQL 56 passed in 82.84s. Four queries for the monthly calculation in the fixture. Django check clean, no migration drift. Chrome 69 checkpoints including bilingual retention tables. Inventory 1551 controls, 146 routes, 121 models. Historical accuracy depends on recorded events. Release NOT READY.
