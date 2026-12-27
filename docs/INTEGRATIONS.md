# Phase 10 integration operations

**UI-33.17 · First release** · Use production settings with ENABLE_PROVIDER_SIMULATIONS false. Leave test credentials unset. Use manual platform verification for subscription payments. Keep WooCommerce and courier disabled and out of published content. Provider examples below apply only to isolated tests. See [scope and evidence](UI_33_RELEASE_ROADMAP.md).

Subscription billing has separate [Phase 14.6 sandbox instructions](SUBSCRIPTION_SANDBOX.md). Do not reuse tenant integration webhook secrets for it.

## Environment and ownership

The branch Integrations page requires active membership, the integrations feature and integrations.manage. Connection setup is explicit. One branch can have one woo, payment and courier simulation each. Each connection owns its mappings, jobs and simulated provider objects. Enabling a connection assigns the current operator for incoming events and scheduled refresh. The worker rechecks the operator or submitting user's active branch access, feature and permission before processing.

Outbound transports run locally. No provider SDK or package was added. Real subscriptions, sales journals, stock movements, shipping labels and provider accounts are unaffected by simulation. Continue to use the existing consent-checked engagement job for SMS and SMTP. It supports mock delivery, Django SMTP and deployment-supplied SMS adapters. Delivery history distinguishes simulated, sent, suppressed and uncertain messages. An uncertain delivery requires an operator to confirm acceptance with the provider before any resend.

## Messaging reconciliation

For an uncertain SMS or email, connect messaging in the branch console. Verify the provider outcome independently, choose message-accepted or message-failed, and enter the engagement delivery ID and an opaque evidence or ticket reference. Store sensitive correspondence separately. The service requires both messaging.send and integrations.manage, records the operator and evidence reference, and does not resend the message. Repeating the same decision preserves a single evidence record.

## WooCommerce

[Local verification and external prerequisites](UI_33_WOO.md). A variable parent without a mapped variation goes to review. Obtain a corrected order revision from the source. Replaying the incomplete line alone cannot resolve the missing choice.

1. Connect woo from the branch workspace. Choose publish and enter the ERP product ID. The worker maps the product and its variations, including SKU, options, effective branch unit price and whole-unit stock summed across branch warehouses. Services are virtual. Combo items and fractional stock require review. Each product is published explicitly once.
2. Run `python manage.py run_integration_jobs --refresh --limit 100` from cron. A five-minute slot deduplicates refresh requests for mapped products. Run the same command without --refresh to drain due jobs between refreshes. Jobs for a connection run in submission order, with pending retries holding later work.
3. For a registered WooCommerce customer, choose customer and enter the ERP customer ID and WooCommerce ID. Guest orders do not require this mapping. The signed order endpoint imports the order number, revision, status, currency, total and item quantities. It links mapped lines to ERP products/variations and the registered customer. Billing addresses and raw bodies are discarded. Orders appear in Recent mappings. This is an order intake record. Fulfilment and cash posting require their own authorized workflows.
4. An unknown item or customer puts the job in review. Create the missing mapping and retry the job. An older conflicting revision remains in review. Where publication detects remote edits, open the mapping to compare both versions. Accepting the reviewed baseline authorizes a later retry to publish current ERP values. If either version changes during review, reload the comparison.

The WooCommerce v3 product, variation and order representations guided the mock. The application has not connected to a WooCommerce installation. [WooCommerce REST API](https://woocommerce.github.io/woocommerce-rest-api-docs/) · [WooCommerce webhook setup](https://woocommerce.com/document/webhooks/)

## Payments and shipping

Connect payment and choose payment with the ERP **receipt ID**. The server reads the current outstanding BDT amount in minor units. A signed test payment_intent.succeeded event must match the stored provider reference, currency, requested amount and current outstanding amount. A matching event creates a settlement mapping for reconciliation. Review mismatches before initiating an actual collection through authorized accounting workflows. The simulation supports one outstanding request per receipt. It does not capture funds or automate platform subscription billing. [Stripe PaymentIntent](https://docs.stripe.com/api/payment_intents/object) · [Stripe webhooks](https://docs.stripe.com/webhooks)

Connect courier and choose shipment with the receipt ID. The local shipment stores its reference, test tracking code and status. Reconcile compares the simulated provider state and imports supported tracking status changes with matching identifiers. Open the shipment mapping to inspect tracking. Rate shopping, label buying, printing, pickup and carrier acceptance require a provider implementation and test account. The local adapter uses EasyPost's shipment and tracking concepts. [EasyPost shipment](https://docs.easypost.com/docs/shipments) · [EasyPost tracker](https://docs.easypost.com/docs/trackers)

## Signed events and retries

Set INTEGRATION_WEBHOOK_<UUID_WITHOUT_HYPHENS_IN_UPPERCASE> in the host environment separately for each connection. Generate an independent high-entropy secret per connection and configure the same secret on the test sender. The database stores no webhook secrets. POST the original body to /api/v1/webhooks/woo/{connection}/ or /api/v1/webhooks/payment/{connection}/. The Woo handler verifies base64 HMAC-SHA256 of the original bytes. The payment handler verifies the Stripe-Signature timestamp and v1 signature over timestamp, a period and the original bytes with a five-minute tolerance. Synchronize host clocks. Cap request bodies at 256 KiB at the reverse proxy as well.

An HTTP 202 identifies the durable job, including on replay. Woo deduplicates exact bodies and guards order revisions. Payment event IDs are connection-scoped and conflicting reused IDs receive 409. Test-only payment events with invalid signatures, amount mismatches or unknown references cannot create a matched settlement. A known retryable failure backs off and enters review after five attempts. An expired worker lease enters review. Select reconcile before retrying an ambiguous operation. Disable a connection to stop processing. Operator decisions to retry or accept a changed baseline are audited.

Provider-hosted tests, webhook provisioning and delivery, credential rotation, cPanel cron timing, fees and bank settlement remain release checks. The test adapters are selected explicitly by the code and setting a webhook secret never enables outbound network access.
