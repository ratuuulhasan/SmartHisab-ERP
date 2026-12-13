# Demo and platform sales · P14-08

## Visitor workflow

Open /demo/ while signed out. Signed-in owners can use a private window. Select a shoe store, clothing store, super shop, cosmetics store, electronics store or wholesale shop. Each isolated sample shop starts with two products and ten units of each. A simulated sale reduces the displayed quantity and increases the session total using the server price. Reset restores the initial quantities without extending the original 15-minute deadline. End removes the sample shop. Reload on a stale form and start again after expiry.

DemoBusiness and DemoSale exist only for this simulation. They have no ERP business ID, membership, login, inventory ledger, payment method, tenant subscription or integration connection. The session holds a random capability. Only a keyed hash is stored in the demo table. An ID or version alone cannot authorize access. Anonymous POST requests require CSRF protection. The existing abuse counter restricts demo actions and inquiries separately to 12 per source address per ten minutes with an additional shared source limit. Verify remote address forwarding on the intended host. Do not trust visitor-supplied forwarding headers.

Use /demo/request/ for guided demos and /contact/sales/ for sales inquiries or enterprise quotes. Contact consent covers the submitted request. Tracking consent is optional and separate. Avoid personal information in campaign values, URL parameters, referrals and notes. The system sends no automatic outreach.

## Operator workflow

Active platform superusers open /platform/sales/ to review and filter inquiries, append follow-up notes, change status and create or disable referral codes. Reviewers must reload after a conflicting edit. Sales inquiries belong to the platform. Merchant CRM leads remain branch-scoped and cannot enter the platform queue.

Share direct URLs such as /signup/?ref=PARTNER&campaign=winter or /contact/sales/?ref=PARTNER&campaign=winter after creating the code. Codes are case-insensitive and normalized to uppercase. Campaign names are optional slug labels, not proof of marketing origin. Disabled codes cannot be selected for new submissions. Historical attribution and already submitted registration requests retain their original assignments. Codes grant no discount or account privileges.

URL parameters prefill the submitted form only. No tracking cookie is created. With tracking permission an inquiry can prefill a later registration in that session. Linking additionally requires the same email and an independent signup opt-in. Only verified registrations count. Registration still requires the [approved signup prerequisites](SIGNUP.md).

## Metric definitions

The denominator counts verified website signup applications attached to a business with trial coverage. The numerator counts those applications with at least one verified payment reviewed since verification for a paid subscription invoice with paid coverage in the same business. Early renewals count at verification. Replays and later renewals do not add conversions. Pending proofs, rejected payments, sandbox attempts, demonstration sessions and operator-created trials are excluded. The ratio is undefined for an empty cohort. The overall service count includes unattributed verified trials. Referral and campaign breakdowns use opted-in records only.

## Operations and rollback

Back up PostgreSQL before applying signup.0002_demo_and_acquisition. On cPanel run `python manage.py expire_demos` every five minutes from the virtual environment with absolute paths. Each execution removes up to 500 expired sample stores and their simulated sales. Access expires at request time even if cron is delayed. Monitor backlog and retain the existing expire_signups schedule. No persistent worker is needed.

Confirm the authorized inquiry retention period and privacy notice before production. Cleanup does not remove lead records or sales notes. Verify proxy limits and private response caching on the intended host. For rollback stop the demo cleanup job, preserve the additive schema and new consent records, and follow [database recovery](RECOVERY.md). Reverting the schema can lose attribution and inquiry history.
