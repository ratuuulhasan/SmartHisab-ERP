# Subscription gateway verification · P14-06

**UI-33.17 · First release** · Use production settings with ENABLE_PROVIDER_SIMULATIONS false. Leave test credentials unset. Use manual platform verification for subscription payments. Keep WooCommerce and courier disabled and out of published content. Provider examples below apply only to isolated tests. See [scope and evidence](UI_33_RELEASE_ROADMAP.md).

## Boundary

This is an opt-in BDT sandbox for a single designated test business. The separate Phase 10 payment simulation handles merchant POS receipts. No sandbox result issues real coverage, marks a subscription invoice paid, creates a manual receipt or changes revenue. Continue using [manual verification](MANUAL_CHECKOUT.md) for real transfers.

## Provider contracts reviewed 2026-12-13

- [SSLCommerz v4](https://developer.sslcommerz.com/doc/v4/) covers the hosted session and transaction lookup. The [IPN instructions](https://developer.sslcommerz.com/docs.html) describe the legacy checksum. The application accepts only HTTPS sandbox redirects to the expected host and payment page. The signed form wakes a query. It cannot establish payment. The query must return a single matching low-risk BDT transaction with VALID or VALIDATED status and a bank transaction ID.
- [aamarPay JSON initiation](https://aamarpay.readme.io/reference/initiate-payment-json) and [transaction search](https://aamarpay.readme.io/reference/search-transaction) guide the second sandbox adapter. Require matching merchant and reference, successful status code 2, currency, decimal amount and provider transaction ID. Poll by default. The optional signed relay below is a SmartHisab protocol. No native aamarPay signature contract has been confirmed.
- [UI-32.5 bKash v2](UI_32_GATEWAYS.md) adds an opt-in protocol adapter for a dedicated non-debug sandbox. The DEBUG test harness retains both normalized fixtures via SUBSCRIPTION_TEST_RESULTS. Nagad has no native protocol enabled. No wallet has merchant or production acceptance.

## Isolated acceptance setup

1. Back up PostgreSQL. Apply subscriptions.0008_sandbox_reconciliation with `python manage.py migrate --noinput`. Keep sandbox variables empty on commercial installations.
2. Use a dedicated test database, DEBUG disabled, HTTPS origin without trailing slash in SUBSCRIPTION_SANDBOX_ORIGIN and the test business numeric identifier in SUBSCRIPTION_SANDBOX_BUSINESS. Configure SSL_SANDBOX_STORE and SSL_SANDBOX_SECRET for SSLCommerz or AAMAR_SANDBOX_STORE and AAMAR_SANDBOX_SECRET for aamarPay. Store only sandbox credentials in the host secret environment. Synthetic contact fields may require provider approval. Never supply real customer contact details for testing.
3. As the active owner, select the test business, request an open BDT subscription invoice without pending manual evidence and select a sandbox provider. The merchant reference is random. The provider receives the invoice total and synthetic contact details. A second request for the same provider and invoice reuses the existing attempt without repeating initiation. A lost redirect requires reconciliation. Use a new test invoice for another initiation.
4. Schedule `python manage.py reconcile_subscription_sandbox --limit 10` every minute from the cPanel virtual environment. Inspect /platform/sandbox/ as an active superuser. Review failed, cancelled or uncertain attempts before querying again. The button repeats a lookup only. An unexpected result requires investigation with the provider.
5. Compare test account activity to the displayed invoice, merchant reference, amount and currency. Record signed delivery, duplicate and stale events, uncertain initiation, failed and cancelled payment, high risk, mismatches, statement reconciliation and credentials rotation. Hosted checks remain pending. Before commercial activation obtain provider acceptance and independent review of settlement, reversals, refunds and fees.

## Notification contract

POST to /api/v1/subscriptions/sandbox/<provider>/ with sslcommerz or aamarpay. Enforce a 32 KiB body cap at the proxy. The SSLCommerz form uses verify_key and verify_sign and requires signed store, reference, amount, currency, bank transaction and status fields. Deduplication and independent lookup compensate for the lack of a signed timestamp. Browser returns at /api/v1/subscriptions/sandbox/return/ are informational only.

An optional trusted sandbox relay can POST a UTF-8 JSON object with just event and reference. Use a distinct random secret of at least 32 bytes per provider in SSL_SANDBOX_RELAY_KEY or AAMAR_SANDBOX_RELAY_KEY. Send the Unix second in X-SmartHisab-Time. X-SmartHisab-Signature is lowercase hex HMAC-SHA256 over the ASCII timestamp, a period and the exact request bytes. Clock tolerance is 300 seconds. Exact duplicate events return 202 without rerunning the query. Conflicting event identifiers return 409. Invalid signatures return 403. Keep web server and proxy logs free of query credentials, payloads and session URLs.

## Recovery

The first poll is due after two minutes or earlier on notification. An atomic lease uses PostgreSQL skip-locked claims. No database lock spans the network request. Unavailable results retry after 2, 4, 8 and 16 minutes before review. Expired leases are reclaimed. On configuration or invoice changes stop automatic processing for that attempt. Transaction hashes are unique per provider. The database retains event hashes, references and audit events without raw card data.

To disable, stop the sandbox cron, remove credentials and the designated business setting and reload Passenger. Preserve the additive tables and reconcile outstanding attempts before rollback. Follow [recovery procedures](RECOVERY.md). No live mode is implemented.
