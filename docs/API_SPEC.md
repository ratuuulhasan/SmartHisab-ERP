# API contract

UI-33.19 · GET /billing/<business>/export/ retains format_version 2. Four additive tables cover expense schedules and drafts, product thresholds and wallet decision history. Read by table and column names. See [projection semantics and omissions](UI_33_OWNER_PORTABILITY.md).

UI-33-14 · POS checkout and collection accept optional nonnegative decimal `card` in BDT, separate from `bank`. Omit wallet fields for card payments. Sales return or exchange payout `card` requires owner POST with `card_verified` true after independent approval. Session-only `/pos/<business>/<branch>/cards/` accepts payment (receipt PK), fee and verified checkbox. Idempotent per receipt. No card credentials. [Guide](UI_33_CARDS.md).

UI-33-06 · POST /api/v1/corrections/<business>/<branch>/requests/ accepts optional loss_kind damage or expiry only for kind adjust. Supply reason, key, warehouse and lines with negative qty and no unit_cost. For tracked lines provide tracking with one SKU | code | positive quantity per line. Omit loss_kind for legacy adjustments. Existing review and post actions unchanged. The losses report adds Loss type before Quantity and a third cost summary table.

UI-33-05 · POS checkout and collect accept wallet (bkash or nagad), wallet_amount, wallet_fee and wallet_reference together. Keep the same key on retry. HTTP 202 with status pending, request ID and url means wait for approval. Rejected replay returns status rejected without receipt. Approved replay returns the existing receipt. pos-wallets is a session and CSRF protected review page. Owner POST requires payment, decision and verified=on for approve. No external processor call.

UI-32.5 · Sandbox-only GET /api/v1/subscriptions/sandbox/bkash/return/ accepts one paymentID, status and signature each. Only the stored binding can wake reconciliation. A valid return redirects to a neutral page. Invalid, expired or conflicting callbacks are denied. No return creates coverage. [Contract](UI_32_GATEWAYS.md).

UI-32.4 · GET /platform/health/ is a non-cacheable platform-superuser HTML view. It returns aggregate counts and labels only. No public probe, tenant API or web mutations. job_health --record and record_recovery are local management commands.

UI-32.3 · Authenticated owner HTML GET/POST /books/{business}/{branch}/monthly-expenses/ via Money. CSRF-protected actions create, approve, reject and stop. Branch, ownership, entitlement, next due date and posting key are server-controlled. No new REST endpoint.

UI-32-02 · GET /api/v1/books/{business}/{branch}/reports/tax/ keeps the first three tables (output activity, output ledger, input activity). Appended tables show Selected period, Including opening balances and VAT by recorded rate. Each position lists net sales tax, net input VAT, estimated payable and excess input VAT in BDT. Rates are percentage strings sorted numerically. The optional Unallocated row contains signed differences between the journal and known rate buckets. The four amount columns are sales tax, sales returns, purchase VAT and purchase returns including reversals. Existing scope, filters and export grants apply.

UI-32 · POST /api/v1/trade/{business}/{branch}/receive/ accepts optional lines[].discount (BDT per received line, 2 decimals) or lines[].discount_percent and one vat_rate on the request (percentages 0–100, up to 4 decimals). Zero means no adjustment. Reject conflicting nonzero discounts and discounts above gross. Total includes VAT on discounted goods and untaxed landed cost. Keep the original key on retry.

UI-26 · GET /api/v1/pos/{business}/{branch}/items/ keeps the existing fields and adds choices (ordered pairs of attribute name and option name). Optional thumbnail is a private GET /catalogue/{business}/image/{id}/?size=pos returning an aspect-preserving JPEG up to 240 × 180. Optional on_hand is a decimal string in the variant's base unit at the current register warehouse, never an availability guarantee. Missing fields must not be interpreted as zero. The lookup returns up to 40 rows and is private and non-cacheable. Product detail accepts an optional warehouse query parameter within the active branch. No POST changes.

## P22-06

Books adds suppliers, employees, aging, inactive and losses report selectors. See openapi.json and [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) for scope. The owner download adds format_version 2 and allowlisted tables to legacy JSON. Operations forms under /operations/ use authenticated session and CSRF. They are internal HTML workflows.

P22-05 · Books report responses are private and no-store. The legacy inventory route still returns complete JSON when page is absent. Use page=1 and follow next for bounded responses. Large bodies may be sent from a temporary file. Export is separately authorized and rechecked before release. See [performance evidence](PERFORMANCE_REPORT.md).

P22-03 · POST /api/v1/auth/login/ returns 200 for password sign-in (including staff and superusers without a factor or active business requirement) or 202 with mfa_required and a browser URL for enrolled or policy-required accounts. A 202 grants no account access. Keep the server session and read the refreshed CSRF cookie. If already enrolled, POST a JSON object containing a string code to /api/v1/auth/mfa/ with X-CSRFToken. Success returns 200 with id and recovered. Refresh cookies after login. A 403 rejects verification, 409 requires interactive pairing in the same browser session and 429 means throttled. Never send codes in URLs. See [MFA](MFA.md) and [OpenAPI](openapi.json).

P22-02 · `/api/v1/warehouses/` lists only assigned locations in the active branch for staff with the listing grant. Operational commands require their own grant and scoped object lookup, including replay. Hidden locations and references return 404. Whole-branch financial operations require all warehouse assignments and may return 403. Owner workspace export includes `warehouse_access` with `assignment__membership_id`, `branch_id` and `warehouse_id`. See [scope rules](WAREHOUSE_ACCESS.md).

P18-01 · GET /api/v1/books/{business}/{branch}/reports/inventory/?page=1 opts into the same 25-row page metadata and errors as ledger. Results sort by warehouse then SKU. Inventory clients omitting page retain the earlier full response. Use paging for interactive screens. Exports still require separate permission.

P16-06 · Successful checkout and collection return can_print and a navigation url. Without receipt access the URL leads to the POS station showing the posted invoice number. Re-check permission on every receipt request. Invoicing a saved order makes no shipping assertion.

P16-05 · GET /api/v1/pos/<business>/<branch>/items/ accepts an optional in-business customer ID for quantity-one prices. Preview and checkout accept customer at cart level. Only variant, qty and discount belong on each line. Use the preview price for actual quantity.

P16-03 · GET /api/v1/books/{business}/{branch}/reports/ledger/ returns a one-based page of 25 rows sorted by business date, document and journal pair. Use page=2 with unchanged filters. Top-level count, page, page_size, next and previous accompany tables. Links are page numbers or null. Invalid page numbers return 400 and out-of-range pages return 404. Running balances include earlier pages. Each request sees its own snapshot. For an entire statement use the separate authorized export. Other financial table shapes are unchanged.

P14-10 · GET or HEAD /robots.txt and /sitemap.xml are anonymous. Regular public CMS routes accept lang=en or lang=bn for a single response. Do not put identifiers or tracking values into canonical URLs. All responses without an explicit public page designation receive X-Robots-Tag noindex, nofollow, noarchive.

P14-09 HTML · GET /help/?q= and /faq/?q= search public content. POST /billing/<business>/ticket/ creates a ticket. GET or POST /billing/<business>/tickets/<ticket>/ and /platform/ticket/<ticket>/ read, reply or close. Append file/<reply>/ to either detail URL for a scoped download. Platform superusers use /platform/support/ with category, priority and status filters, /platform/analytics/ and the CSRF-protected /platform/analytics/refund/ form. No public finance API.

P14-08 · Public HTML GET /demo/ and CSRF POST /demo/session/ accept start, sell, reset and end. Subsequent actions require store and version, with stale 409, unavailable 410 and throttled 429 responses. /demo/request/ and /contact/sales/ handle inquiries. /platform/sales/ manages codes and inquiries, leads/<uuid>/ appends a follow-up and codes/<id>/disable/ requires POST.

P14-07 · GET /api/v1/subscriptions/current/ includes package, readable features, plan limits, workspace write status, grace_until and scheduled terms. The existing renewal POST accepts a sellable published price and request UUID for any next-term change. Selected-owner HTML routes /billing/<business>/preferences/ and /billing/<business>/cancellation/ use CSRF-protected POST. Filter history with status and page.

P14-06 · Owner POST /billing/<business>/sandbox/<invoice>/<provider>/ starts one test attempt. Platform GET /platform/sandbox/ and POST /platform/sandbox/retry/<attempt>/ require a superuser. See [signed event contract](SUBSCRIPTION_SANDBOX.md) for POST /api/v1/subscriptions/sandbox/<provider>/ and informational returns.

P14-05 · POST /api/v1/subscriptions/renew/ also returns subtotal, setup_fee and discount as decimal strings. Owner HTML routes under /billing/<business>/ include receipt/<invoice>/ for multipart submission and documents/<invoice>/invoice/ or documents/<invoice>/receipt/ for private downloads. The JSON v2 owner export omits payment evidence and evidence_hash. Payment reason is the public rejection message on rejected rows and an empty string otherwise. Platform operators review at /platform/verify/<payment>/ and inspect normalized PNGs at /platform/proof/<payment>/. CSRF applies to browser writes.

P14-04 · Session route workspace:setup at /app/setup/<business>/ serves private HTML. GET reads progress. CSRF-protected POST accepts action (save, skip, resume or revisit), version, step, branch and step fields or revisit target. Success redirects. Invalid or stale input returns 400, access denial 403, mismatched business 404.

14.3 session HTML endpoints use CSRF for writes. GET /pricing/ projects explicitly listed editions. Platform-only /platform/offers/ lists editions and /platform/offers/{edition_id}/ supports GET and POST. GET /signup/?plan={offer_id} selects an offer. POST /signup/ accepts owner, shop, sector, email, phone, offer, terms_id and accepted. POST /signup/verify/ accepts email_code, conditional phone_code, password and confirm with the initiating session. Success redirects to /signup/complete/ then requires sign-in. Rate limits return 429. No client-controlled business, trial length, payment status or price is accepted.

14.2 uses session HTML routes. GET /platform/website/?language=en lists the library. GET /platform/website/{language}/{kind}/{slug}/ opens an editor. POST to the same path with CSRF, version and action save, publish, discard or withdraw. Upload images as multipart on save. Publish legal pages and testimonials with approved=yes only after review. Validation or stale edits return 400, successful changes redirect. The operator-only /platform/website/preview/{pk}/ serves draft PNGs. Public GET/HEAD /website/images/{pk}/ returns published PNGs only. /blog/?category={slug}&page={number} lists articles and /blog/{slug}/ shows a published post in the active language. No new REST write surface.

Public GET/HEAD /features/{feature}/ accepts point-of-sale, inventory or accounting. Unknown features return 404. These informational routes have no tenant parameter and never change the active workspace. Each industry guide links to its associated guides in both full-page and HTMX responses.

Phase 14.1 adds HTML GET and HEAD only. The public namespace serves /, /features/, /solutions/, /solutions/{industry}/, /pricing/, /demo/, /trial/, /about/, /contact/, /faq/, /help/, /blog/, /privacy/, /terms/, /refund/ and /retention/. Unknown industry slugs return 404. HTMX selects #description from the same industry route. Language selection uses existing CSRF-protected POST /language/. Existing /accounts/ endpoints and /api/v1/ are unchanged. Workspace selection moves from / to /app/. Platform URLs retain /platform/ and use the platform namespace.

POST `/api/v1/engagement/{business}/{branch}/{operation}/` uses the browser session, CSRF and verified active membership. The HTML workflow uses the same service and field validation. Wallet and scheduling commands require a UUID key. Record IDs, codes and consent evidence belong in the request body.

|Operation|Body fields|
|---|---|
|group, lead|group takes name; lead takes name, stage and optional existing lead ID and contact ID|
|profile|contact, optional group, enrolled, email, phone, email_consent, sms_consent, evidence; include current revision on update|
|follow, done|lead, due date, note; complete by followup ID|
|reward, promotion|points_per_hundred and point_value; promotion takes code, optional group, starts, ends, percent, active|
|commission|member and percent, with zero disabling future accrual|
|issue, claim, redeem|issue takes key, amount, tender (Cash or Bank); claim takes key, profile, code, amount; redeem takes key, profile, points|
|template, schedule|name, channel (sms or email), body; schedule takes key, template, profile, due datetime|
|publish, listing|title, active, prices; listing takes variant, public title, category and visible|

GET `/shop/{uuid}/` exposes explicitly published items with optional category and page parameters. A signed unsubscribe link requires a confirming POST. Public links and private action responses use cache restrictions.

Phase 08 adds dashboard and inventory report kinds to the existing books API. selected_branch must identify a visible branch. Use all_branches only for owner consolidation. The HTML page uses independent page_0, page_1 and subsequent table page parameters. The session download route is `/books/{business}/{branch}/reports/{kind}/export/{fmt}/`, with csv, xlsx, pdf or print and the same date and branch filters. A download rechecks the export policy and includes the full selection.

### Financial books

Session endpoints under `/api/v1/books/{business}/{branch}/` require the accounting entitlement and `books.view`. GET `reports/{kind}/` returns titled tables, column headings and row cells. Dates use ISO format and BDT amounts are serialized as strings. Supply start/end for the reporting interval, account or contact for the general ledger, and contact for subledgers. Owners can request all_branches. Balance sheet, bank and inventory use the end date. Profit and loss and cash flow use the full interval.

POST `actions/{operation}/` accepts the fields in openapi.json. Posting and reconciliation take a caller-generated UUID key. An identical replay returns the existing ID. Changed content with the same key gives HTTP 409. Accounting setup requires the owner. Bank reconciliation requires books.bank. Other vouchers require books.post. Send the CSRF header for session writes.

### Returns and stock control

Use `/api/v1/corrections/{business}/{branch}/` with session authentication and CSRF. GET eligible/{id}/ returns the remaining quantities from a sale or purchase receipt. GET count-sheet/{id}/ takes a warehouse ID and issues the required physical count cutoff_token. POST requests/ takes key, kind, warehouse, reason and lines. Returns identify the original source and payout method. Exchanges include replacement cart lines and any extra cash/bank. Transfers identify a destination warehouse. Count lines contain observed quantities, and adjustment lines contain signed changes.

POST requests/{id}/{action}/ with a UUID key to approve, reject, cancel, post, dispatch, receive or recall. Supply shift on post for a cash refund or exchange. An identical replay returns its original action, state and document. Conflicting reuse returns 409. The destination branch confirms receipt. POS checkout also accepts credit for a named customer's store credit; purchase payment accepts Supplier credit.

### Point of sale

The session API under `/api/v1/pos/{business}/{branch}/` requires the selected branch, POS entitlement and action grants. Use GET items/ with q or barcode, POST preview/ for server pricing, then POST checkout/ with the reviewed expected total, current shift, tender amounts and UUID. Supply the UUID as key or Idempotency-Key. A sale or identical replay returns HTTP 200 with document id, number, total, original due and receipt URL. Key reuse for different content returns 409. The same rule applies to collect/. POST save/ stores held carts, quotations or orders and GET draft/{id}/ restores a cashier's own draft. Include its revision when updating or delivering it. Register, tax, open and close operations use CSRF-protected POST requests. See openapi.json for the operation schemas.

### Stock and purchasing

Session clients POST JSON to `/api/v1/trade/{business}/{branch}/{operation}/` with CSRF. The path must match the selected session scope. Each operation requires its own grant, the purchasing entitlement, a UUID `key` and an ISO business `date`. The published OpenAPI schemas list the accepted fields. Order and opening lines use the product's stock unit. Receiving takes quantities against an immutable order and optional same-supplier freight. A payment identifies its payable source, amount and Cash or Bank control account.

Success and an identical replay return HTTP 200 with the document ID, operation, currency, total, journal pair IDs and movement IDs. Reusing a key for different content returns 409. Exceeding remaining quantity, open payable or available credit returns 400. Business and branch IDs in URLs never establish authorization.

Phase 03 serves products under the active session business. GET products/ accepts q, kind, category, brand, status, group, quantity and page, with 25 products per page. GET products/barcode/?code=... requires an active product. Both return decimal price strings and omit cost for callers without product.cost. POST products/ creates the product and first variant together. Use tenant-local IDs for unit, category, brand and options, and newline-delimited SKU,quantity pairs for combo components. PATCH products/{id}/ accepts name, brand, category and active. Send business_id on both writes and branch_id when a branch is selected.
Phase 02 adds two owner-only session operations under /api/v1/subscriptions/. GET current/ resolves the active business, term, state, end time and export permission. POST renew/ accepts business_id, price_id, a UUID key and optional coupon. Repeating an identical request returns the original invoice. A different payload under the same key is rejected. A quote remains open until verified, withdrawn or voided. Operator administration and support use CSRF-protected Django forms.

Phase 01 implements eight browser-session operations. The [OpenAPI contract](openapi.json) covers login, logout, current identity, business/branch selection and authorized location lists. Obtain the CSRF cookie from the login page and submit its value on unsafe requests. A branch switch includes both business_id and branch_id to detect stale tabs. The framework may reject CSRF before request processing. The remaining routes below are roadmap contracts.
Base /api/v1/. JSON uses decimal strings, ISO dates and offset-aware timestamps. Version incompatible changes separately. Browser sessions require CSRF for unsafe methods. External clients use individually revocable, scoped, expiring credentials over TLS. Hash credentials at rest. Resolve active business and permitted branches server-side on every request. No endpoints implemented in Phase 00.

|Method and relative route|Input and outcome|
|---|---|
|POST auth/login/, auth/logout/ · GET auth/me/|Credentials/session; login and logout rotate or invalidate session. me returns authorized context.|
|GET businesses/, branches/ · POST businesses/switch/, branches/switch/|Select membership or assigned branch; reject invalid context without modifying session.|
|GET dashboard/summary/|Date range and permitted branches; aggregate posted sources, suppress restricted margins.|
|GET/POST products/ · GET/PATCH products/{id}/ · GET products/barcode/|Scoped variants and validated fields; barcode query value resolves within active tenant.|
|GET inventory/stock/, inventory/movements/|Warehouse, variant and as-of filters; signed quantity/value and source references.|
|POST purchases/, sales/ · POST purchases/{id}/post/, sales/{id}/post/|Create draft then post validated revision; return number and immutable posting references.|
|POST pos/hold/, pos/holds/{id}/resume/, pos/checkout/|Hold scoped cart, resume with revision, checkout with shift, server prices and tenders.|
|POST returns/sales/, returns/purchases/, exchanges/|Original line IDs, qty, disposition, reason, settlement; reject excess eligibility.|
|POST transfers/, transfers/{id}/approve/, transfers/{id}/dispatch/, transfers/{id}/receive/, transfers/{id}/cancel/|Validate role, both locations as required, state and quantities.|
|POST adjustments/, adjustments/{id}/approve/, payments/, fund-transfers/|Validate related objects and open accounts, finalize once.|
|GET contacts/, accounts/, accounting/ledger/ · POST accounting/journals/{id}/reverse/|Scoped search, authorized dates; reversal requires reason and open period.|
|GET reports/profit-loss/, reports/balance-sheet/, reports/stock/|Explicit scope and cutoff returned with results.|
|GET subscriptions/current/ · POST subscriptions/renew/|Effective terms or new renewal invoice. Payment confirmation is separate.|
|POST imports/, imports/{id}/apply/, exports/ · GET jobs/{id}/|Validate uploads, asynchronous processing and authorized result download.|
|POST webhooks/payment/{connection}/, webhooks/woo/{connection}/|Connection UUID selects a branch-scoped secret. Verify the raw body and enqueue a durable job. See INTEGRATIONS.md and openapi.json.|
|GET/POST platform/plans/, platform/businesses/, platform/support-grants/|Separate platform permissions, audited modifications.|

## Example checkout
POST pos/checkout/ requires Idempotency-Key and a body such as:
```json
{"shift_id":7,"warehouse_id":3,"customer_id":42,"lines":[{"variant_id":9,"quantity":"2.000000"}],"tenders":[{"account_id":5,"amount":"200.00"}]}
```
First success: HTTP 201 with sale_id, invoice_number, currency, total, paid, due and receipt_url. Identical replay: HTTP 200 with the same receipt. A competing request with different content: 409 idempotency_conflict. A failed stock check returns 409 insufficient_stock without creating a receipt. Use idempotency for posting, payment and externally retried actions.

Lists return count, next, previous and results, with stable ID tie-break sorting, bounded page size and allowlisted filters. Errors use {code, detail, fields, request_id}; use 400 for invalid fields, 401 for absent external credentials, 403 for forbidden actions/CSRF, 404 for inaccessible objects, 409 for state conflicts and 429 for throttled requests. Implement OpenAPI schemas, examples and contract tests alongside each endpoint.

## Phase 11 industry commands

The published industry action route, payload examples and trace input formats are described in [Industry operations](INDUSTRY.md). The same services enforce access, workflow transitions and idempotency for the HTML workspace and the session API.

## UI-10 branch overview

GET /api/v1/books/{business}/{branch}/reports/overview/ requires ISO start and end, up to 366 days ending no later than today. Selected active branch only. The existing report snapshot and post-read grant checks apply. Only full-branch accounting readers can request it. Reject alternate scopes. Values use decimal strings. Result includes values, currency, today, daily rows [date, sales, purchases, profit] for the last 30 days ending on end, recent posted journal records and an optional today comparison. Optional panels are omitted without access. Receipts require POS and are cashier-scoped for staff. Print paths require print permission. Owner ranking requires catalogue and POS. Contact links require purchasing and trade view. Stock requires catalogue, purchasing, warehouse and corresponding grants. Expiry additionally needs enabled trace stock and its grant.

GET and CSRF POST /books/{business}/{branch}/stock-alerts/?warehouse={id} are owner settings. Filter by q and page. POST product, previous and minimum, or clear=yes to remove that setting. Success redirects back. Invalid values return 400 and stale changes 409. The server re-resolves ownership and write entitlements under the business lock.
