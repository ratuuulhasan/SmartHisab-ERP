# UI-32.5 · Subscription sandbox

## Contract before implementation

Keep real billing and manual approvals unchanged. Extend only the designated test business sandbox. Use bKash v2 without agreement, an explicit opt-in, HTTPS, synthetic payer references and fixed provider sandbox hosts. Persist one provider payment ID and hashed callback binding per reserved attempt. A browser return never verifies payment. A server process may execute at most once. Reconcile by querying the original payment, matching the configured merchant scope, frozen invoice reference, payer reference, amount, BDT, sale intent and transaction. Preserve existing duplicate protection, review, operator permissions, audit and recovery. Never issue real coverage or alter revenue from sandbox activity.

Verify mocked protocol calls, replay, incorrect references, uncertain execution, return outcomes, retries, role scope, duplicate transactions and billing invariants. No external credentials or live tests. No published official Nagad protocol verified yet. Keep native Nagad unavailable pending a current merchant guide, product approval and sandbox access.

## Provider references reviewed 2026-12-25

The bKash [one-time checkout flow](https://developer.bka.sh/docs/tokenized-without-agreement), [grant](https://developer.bka.sh/docs/grant-token), [create](https://developer.bka.sh/docs/create-payment-3), [execute](https://developer.bka.sh/docs/execute-payment-4) and [query](https://developer.bka.sh/docs/query-payment) guides define this adapter. It targets the documented sandbox v2 example fields. No wallet number, OTP or PIN is collected. Neither a callback nor the user-facing redirect grants any entitlement.

[Nagad merchant registration](https://nagad.com.bd/bn/forms/?form=be-a-merchant) provides an onboarding path. No current provider-issued Nagad API contract was available for validation. Require the official merchant guide, approved sandbox, return validation and provider test cases before implementing network calls. The local Nagad fixture exercises application rules only.

## Operating boundary

Leave all provider credentials empty on real customer installations. For a later authorized sandbox exercise use a separate test database, DEBUG false, a dedicated numeric SUBSCRIPTION_SANDBOX_BUSINESS and the exact HTTPS SUBSCRIPTION_SANDBOX_ORIGIN without a trailing slash. Only a private environment may supply BKASH_SANDBOX_APP_KEY, BKASH_SANDBOX_APP_SECRET, BKASH_SANDBOX_USERNAME and BKASH_SANDBOX_PASSWORD. The application fixes the provider host and validates the hosted link. Do not log headers, query strings, redirect locations or request bodies in Passenger, proxies or the application. No merchant calls or credentials were used in local tests.

The owner reserves an eligible BDT invoice once. The return path /api/v1/subscriptions/sandbox/bkash/return/ checks the opaque signature from the create response, the scoped payment ID, the time window and the outcome. This binding is not evidence of payment. It only wakes the existing worker. Schedule python manage.py reconcile_subscription_sandbox --limit 10 each minute on an authorized sandbox. Confirm provider timing and field compatibility before relying on this cadence. The worker records an execute claim before calling the provider, then queries for the final result. Timeouts are not proof of failure. Requeues of claimed payments only query. An interrupted claim may require provider review. Never resend Execute for that payment ID.

Review status on the subscription page and /platform/sandbox/. A matched result has no effect on real revenue, invoices, subscriptions or receipts. Existing verified manual payments are separate. For rollout back up PostgreSQL and apply subscriptions.0012_bkash_checkout first. To roll back pause the worker and remove sandbox credentials, review unresolved provider attempts and preserve the binding table. Do not drop evidence or reopen a claimed payment.

## Local evidence

UI-32-05 · 2026-12-25 · F.3 partial. python scripts/check_postgres.py --wallets passed 37 tests in 46.72s on disposable PostgreSQL, including concurrent execution, expired leases, credential changes, replay, mismatches, timeout recovery, normalized Nagad fixture and manual billing. Django system check passed, no migration drift. UI inventory verified. Local mocks only. No merchant, live host, provider, pilot or commercial release verification. Initial run passed 34 tests before three additional safeguards were covered. No external payment request was sent. No hosted browser redirect was tested.
