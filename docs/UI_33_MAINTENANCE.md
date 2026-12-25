# UI-33.2 · 06.3 maintenance controls

The platform settings switch pauses new shop writes at authorization time. It is not a database freeze. The existing platform, billing and support permissions remain in effect. No change to account status, trial dates, entitlements or customer data retention. A website notice alone has no effect on these checks.

## Operator steps

1. Sign in as the authorized platform operator. Check the queue and existing unconfirmed payment attempts. Inform shops before the pause.
2. In platform settings turn on maintenance and save. In a separate shop session confirm the banner, the read-only subscription indicator and that sales history opens. The dashboard hides sale, receipt of purchases, product creation and expense shortcuts. Direct writes must still be rejected on the server.
3. For a deployment requiring zero writes, separately stop incoming traffic and cron, drain requests and workers and follow the backup and rollback runbook. The toggle cannot interrupt an already authorized transaction, prevent every system write or guarantee delivery of third-party callbacks.
4. Restore normal traffic only after deployment checks. Turn off maintenance, check the write indicator on an eligible account and monitor pending jobs at the next cron tick. Compare payment references and review uncertain delivery, stale leases, failed callbacks and unpaid invoices before any manual retry. Never resubmit a payment based only on a browser redirect.

## Scope and exceptions

|Path|During maintenance|Local evidence|
|---|---|---|
|POS checkout, purchase receipt, expense entry|Permission denied before posting. Reads still require grants. A rejected checkout may be retried with its original idempotency key.|tests/test_maintenance.py checks document, journal and stock movement counts and replay.|
|Branches, signup, demo|Branch mutation and creation of a new trial or demo are guarded. Switching context does not grant write access.|tests/test_platform_workflows.py, test_signup.py, test_acquisition.py|
|Catalogue staging and commit, corrections and onboarding|Existing write guards in apps/catalogue/imports.py, apps/corrections/services.py and apps/onboarding/services.py. Some write controls may remain visible on deep links.|Source review, no claim of exhaustive route coverage.|
|Recurring expenses|Skip generation. Resume through the normal draft workflow. No payment or automatic posting.|tests/test_maintenance.py|
|Shop messages and integration workers|Pause claims and refresh. A maintenance denial during preflight restores the pending job without spending a retry. A message with uncertain provider acceptance needs review. Existing consent and authorization checks still apply on resume.|tests/test_maintenance.py, test_engagement.py, test_integrations.py|
|Shop integration simulations|Signed payment evidence may be queued once under current branch, operator and write entitlement rules. Settlement mapping waits. Signed WooCommerce callbacks get 503 with Retry-After. Check upstream retries after resumption.|Local simulation only. No live merchant settlement.|
|Subscription sandbox|New sandbox initiation and operator requeue remain guarded. Signed wakeups and lookup of earlier payments can continue. Native bKash callbacks record the outcome. Its worker waits because it can execute a payment. No automatic subscription activation from sandbox results.|tests/test_subscription_sandbox.py, test_bkash.py|
|Platform recovery, billing and support|Operator can restore settings. Shop users cannot change the switch. Existing billing, support, authentication, suppression of unwanted messages, security logs, housekeeping and subscription lifecycle schedules keep their existing rules.|Operator and billing access tested. No blanket pause of background system jobs.|

## Reproduce

Run python scripts/check_postgres.py --maintenance with local PostgreSQL binaries and python scripts/check_browser.py with Chrome configured. Use disposable test databases. No new migrations or packages. Live providers, provider retry guarantees, hosted cron and real pilot operation require separate acceptance.

PostgreSQL 94 passed in 116.42s. Django checks clean and no migration drift. Chrome 62 regression checkpoints passed. Maintenance assertions were exercised by Django tests.
