# SmartHisab ERP · Phase 15 independent repository audit

P21-01 · Read [the commercial review](COMMERCIAL_RELEASE_REPORT.md) for current evidence. The matrix below remains the original audit and its dated follow-ups.

P18-01 · 2026-12-14 · Local hardening checks complete. **NOT READY**. [Security review](SECURITY_AUDIT.md) and [load measurements](PERFORMANCE_REPORT.md) record 223 PostgreSQL tests and 23 Chrome workflows passed. Both measured runs completed 800 requests each with zero HTTP errors after fixing benchmark connection retention. Updated 100-client p95 was 5.75 s with ten processing slots. W005 and W021 remain. All 13 open audit items including seven P0 gates carry forward. Next P16-08 requires the warehouse grant matrix and revocation tests.

## Phase 16 · NOT READY · 2026-12-13

F04 and F06 passed local acceptance. 13 of 15 audit items remain open, including seven P0 gates. F05, F07, F08, F10 and F11 have partial fixes. Earlier status and next-step entries below are historical.

218 PostgreSQL tests and 23 Chrome workflows passed after P16-07. No migration drift. The isolated restore ran eight cron commands and prior Phase 12 code read restored invoice and stock. Passenger import, redirect and static checks passed locally. W005 and W021 remain pending domain review. Django check, migrate --check and pip check passed on the local demo environment.

P0 dependencies remain for F01 authorized staging, offers, localized policies and delivery, F02 verified provider settlement and sync, F03 complete tenant portability and encrypted media recovery, F05 warehouse controls, privileged sessions and proxy tests, F07 finance-approved VAT, landed costs, tenders and expense approval, F11 load budgets and external API access, F15 independent sign-off. F08–F10 and F12–F14 retain the sales, reporting, observability, industry, device and control coverage listed in the register.

**Phase 16 follow-up** · P16-07 · Label estimated churn and explain missing suspension history. 218 PostgreSQL tests passed in 206.13s and 23 Chrome workflows passed. No migration. Correlation, job alerts and platform load tests remain open. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-06 · Separate POS receipt permission and distinguish invoicing from delivery. Applied tenants.0004 locally. 218 PostgreSQL tests and 23 Chrome workflows passed. Existing seller rights preserved. Three paper formats enforce revocation. No new shipment workflow. Hosted controls and real printers remain unverified. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-05 · Owner-approved customer group pricing through POS and returns. Applied trading.0004 locally. 46 PostgreSQL tests passed including cross-business rejection, staff denial, minimum, branch, quantity, promotion, stale total and original refund after reassignment. First run had one stale fixture write, corrected without relaxing validation. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-04 · Meter one unit per successful new POS sale across branches per coverage term. 54 PostgreSQL tests passed including contention, failed posting rollback, replay, collections, expiry and changed limits. No migration or historical backfill. Two provisional tests for a discarded sales freeze had fixture errors before the owner defined the billable event. Original billing tests restored. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-03 · Bound ledger API pages and recheck access after nonblocking report reads. 19 PostgreSQL ledger, reporting, accounting and contract tests passed. 31 rows split 25 and 6 with stable balances, full authorized export, 28 HTML queries and zero business row locks. Concurrent posting and revocation passed. No migration. Production load evidence remains open. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-02 · Independent immutable approval for closed shift variances. Local pos.0004 applied. PostgreSQL passed 31 variance, POS, accounting and correction tests including concurrent replay. Only the variance review portion is complete. No automatic financial adjustment. Counts below describe the original baseline.

**Phase 16 follow-up** · P16-01 · Private responses use no-store by default. PostgreSQL passed 26 release, ledger, tenant and hardening checks. No migration. Proxy verification is open. Counts below describe the original baseline.

**NOT READY for a commercial pilot** · 2026-12-13 · Reviewed main at 6269e92

Hold customer onboarding. A local transaction reconciled from receipt to sale and the regression suite passed. Commercial sign-off still lacks verified provider settlement, a production-host recovery rehearsal and several required accounting controls. The ledger API delivered duplicate pages. [Remediation register](FINAL_FIX_TASKS.md) gives dependencies and acceptance tests. No production code, customer data or schema changed during this audit.

## What was counted

[FEATURES](FEATURES.md) defines 40 module rows and 10 website and portal areas. [SRS](SRS.md) defines 35 overlapping FR identifiers. There is no authoritative count of individual features or controls. I grouped each row into three review checks for traceability. These 150 checks are the audit denominator. They are not independent product features, a completion percentage, or a count of tests. A working result applies only to the named behavior on fixtures.

|Scope|Checks|Working W|Partial P|Missing M|Broken B|Untested U|
|---|---:|---:|---:|---:|---:|---:|
|40 catalogue modules|120|79|22|14|1|4|
|10 website and portal areas|30|22|3|1|0|4|
|Total|150|101|25|15|1|8|

Only modules 03, 13, 18, 20, 21, 27, 28 and 31 passed all three sampled checks. The other 32 have at least one gap. Passing three checks does not certify every workflow. P means a working subset or an incomplete control. M means no matching end-to-end workflow located in the reviewed source. B requires observed contradictory behavior. U needs additional evidence. Severity applies to gaps, with the last column mapping each to a task. F01 denotes P15-F01. No confirmed Critical defect in the tested cases. High issues can block release or materially change permissions, financial reporting or recovery. Medium issues affect scope, usability or operational oversight. Low denotes evidence or documentation cleanup.

## Fresh evidence

- Reviewed Git status and history, engineering rules, the functional baseline, business rules, architecture, API contract, deployment and release records. The initial tree was clean. Inventory walked 361 tracked files and parsed 226 Python files including 36 numbered migrations. It found 162 test functions before parametrization. Django registered 103 project models, 135 URL patterns, including 28 API patterns. The 58 OpenAPI paths expand several operation parameters. Those counts do not establish contract parity.
- Ran Django check, migrate --check, migration drift check and pip check. Django 5.2.20 with PostgreSQL 19.0. No unapplied migration or dependency error observed. Django compiled 76 templates including 74 HTML files. All six first-party static JavaScript files passed node --check. Reviewed settings, authorization paths, selection and posting services, API handlers, forms, templates, fixtures and test coverage. Automated inventory across the tree is broader than the manual line review. Vendored code was inventoried without independent source review.
- Fresh python scripts/check_postgres.py --audit --rollback passed **205 tests in 166.39 s** before adding the audit probes. Upgrade fixtures, eight management commands on the restore, prior Phase 12 reads and current reconciliation passed. The restored sample showed sales 25, purchases 0, profit 21, inventory 8 BDT in five queries. Passenger import, HTTPS redirect, invalid settings rejection and 43 collected assets passed locally. Deployment checks raised security.W005 and W021.
- python scripts/check_browser.py with CHROME_BIN passed **23 Chrome workflows** using disposable data. Included mobile navigation, language switching, trial enrollment, setup, renewal, mock checkout, labels, purchasing, held/split sales, printing, reports, CRM, integrated screens, returns, support, CMS and operator payment review.
- Independent [Phase 15 probes](../tests/test_phase15_audit.py) passed **3 tests in 25.58 s** with PYTEST_ADDOPTS set to "-s tests/test_phase15_audit.py" for python scripts/check_postgres.py. Remove that variable for a full run. These are separate runs. The observation test records response properties and does not assert that pagination or caching already meets the requirement. No previous pass count was substituted for execution.

## Navigation and page audit

Static HTML contained 234 anchor, 69 form, 87 button, 63 input, 29 select and 41 nav tags. These source counts exclude controls generated at runtime. The onboarding wizard includes its CSRF field through onboarding/token.html. No literal empty hash link or JavaScript void link surfaced in the static check. Targeted review of placeholder and pass markers found exception classes, named-record subclasses and provider protocols. Website preview.html labels its dashboard illustration. Demo shops use synthetic records in signup/demo.py. No evidence of invented production dashboard numbers was found in accounting/reports.py or subscriptions/analytics.py.

|Session|GET responses|Anchor occurrences|Forms|Buttons|
|---|---:|---:|---:|---:|
|English visitor|31|555|40|71|
|Bangla visitor|31|555|40|71|
|Operator|193|2412|531|724|
|Active owner|184|1293|371|545|

All 439 responses were HTTP 200. The crawler followed same-site HTML anchors from seeded roots, resolved form targets and checked rendered POST token presence. Counts include repeated navigation across pages and sessions. Every reachable anchor passing a GET is weaker evidence than an actual authorized state change. No unresolved target or missing HTML POST token was reported. JavaScript requests, conditional records, external URLs, every possible filter and submitting every control were not exhaustively tested. **Medium F14** covers remaining state-by-state interaction evidence.

Public page coverage includes /, /features/ and point-of-sale, inventory and accounting guides, /solutions/ and shoe store, clothing, super shop, cosmetics, electronics and wholesale, pricing, trial, demo, about, contact, FAQ, help, blog, privacy, terms, refund and retention. Dynamic post publishing and withdrawal, signup/verify/complete, login/reset, demo request, sales contact, language changes, robots and sitemap have separate route or workflow coverage. An unpublished legal page returning 200 displays a notice. No reviewed policy content was supplied. Checkout is tied to a selected business. No independent anonymous paid activation was verified.

Platform review covered the dashboard, onboarding, plans, offers, coupons, status changes, CMS, notices, sandbox queue, sales leads, support, analytics, payment proof and refunds. Owner review included workspace switching, branch selection, billing and the 12 report kinds in accounting/reports.py. Existing tests exercise scoped variants, expired plans, stale forms, CSRF and reconciliation. Browser evidence is Chrome only. No physical device or independent accessibility certification.

## Catalogue evidence

Application paths are relative to apps/ unless prefixed templates/. Test names abbreviate tests/test_NAME.py. Chrome refers to scripts/browser_smoke.mjs. Each task covers the corresponding gaps in that row.

|Catalogue module|Check 1|Check 2|Check 3|Evidence|Severity and task|
|---|---|---|---|---|---|
|01 Platform dashboard|W Current paid and expired totals|W Collections and refunds by currency|M Health indicators|subscriptions/analytics.py · support_analytics|Medium F10|
|02 Business administration|W Onboarding and status changes|W Cancellation request|P Owner export excludes transactions|subscriptions/views.export · platform_workflows|High F03|
|03 Subscriptions|W Trial and grace cutoff|W Scheduled renewal and plan change|W Expired export policy|subscriptions/policy.py · subscription_portal|—|
|04 Packages|W Published price cycles|W Resource limits under contention|P Usage counter has no billable producer|subscriptions/policy.meter · subscriptions|High F04|
|05 SaaS billing|W Coupon invoice and manual approval replay|W Confirmed external refund tracking|P Sandbox lookup only for automatic checkout|subscriptions/billing.py · manual_checkout, subscription_sandbox|High F02|
|06 Support|W Queue and two-sided replies|W Tenant-bound image downloads|P Notices exist, maintenance coverage incomplete|subscriptions/support.py · support_analytics|Medium F14|
|07 Platform settings|W Brand and normalized media publication|W Maintenance blocks registration|P Provider secrets configured outside UI|website/services.py · cms, signup|High F02|
|08 Monitoring|W Login throttling|P Events lack consistent outcome and correlation|M Unified error and health console|authentication/views.py, subscriptions/models.Event · identity|Medium F10|
|09 Business dashboard|W Filtered net sales and purchases|W Profit and stock summary|P Separate expense, due and margin cards absent|accounting/reports.report · reporting|Medium F09|
|10 Locations|W Scoped branches and warehouses|W Register invoice prefix|P Warehouse visibility inherited from branch|tenants/context.py · tenants, onboarding|High F05|
|11 Users|W Membership revocation|W Password setup and login|P Receipt printing shares POS access|pos/views.receipt · identity, tenants|High F05|
|12 Contacts|W Customer credit and supplier due|W Opening AR and AP reconciliation|M Supplier grouping workflow|trading/views.py · trading, accounting|Medium F09|
|13 Products|W Variant, option and SKU rules|W Service and combo constraints|W Images and unit conversions|catalogue/services.py · catalogue|—|
|14 Prices|W Branch and quantity rules|W Catalogue price groups|P Checkout uses quantity without a customer price group|catalogue/selectors.py, pos/pricing.price_cart · pos|High F06|
|15 Labels|W Bulk label preview|W A4 barcode and thermal QR decoding|U Physical label hardware|catalogue/views.py · catalogue, Chrome|Medium F13|
|16 Inventory|W Weighted cost and stock roll-forward|W FEFO, expiry and serial custody|M Stock aging report|trading/services.py, industry · industry, phase15_audit|Medium F09|
|17 Purchasing|W PO, partial receipt and freight|W Supplier payments and returns|M Explicit purchase discount and input tax capture|trading/services.py · trading, corrections|High F07|
|18 POS|W Barcode search and held cart|W Split and due checkout replay|W Concurrent last-unit sale|pos/services.py · pos, Chrome|—|
|19 Sales|W Saved quote to order to sale|W Invoice and collection|M Shipment history after invoicing|pos/operations.py · pos|Medium F08|
|20 Returns|W Partial return and residual tax|W Quarantine, credit and refunds|W Atomic exchange and competing returns|corrections/returns.py · corrections|—|
|21 Transfers|W Approval and dispatch|W Transit and receipt reconciliation|W Recall race|corrections/services.py · corrections|—|
|22 Adjustments|W Physical count cutoff|W Adjustment approval|P Damage and expiry controls split across workflows|corrections, industry · corrections, industry|Medium F09|
|23 Shifts|W Opening and expected drawer totals|W Count and variance recorded|M Independent variance approval|pos/operations.operate · pos|High F07|
|24 Delivery|M Address and dispatch workflow|M Packing and delivery charges|P Courier tracking via mock adapter|pos/models.py, integrations/adapters.py · integrations|Medium F08|
|25 Payment accounts|W Cash and bank transfers|W Bank statement matching|P Card tender shares bank control, no distinct mobile wallet control|accounting/chart.py · accounting|High F07|
|26 Expenses and income|W Expense and income entries|W Classified financial results|M Recurring expense approval scheduler|accounting/services.py · accounting|High F07|
|27 Books|W Balanced journal and reversal|W Period locks under contention|W Contact control reconciliation|accounting/services.py · accounting|—|
|28 Statements|W Trial balance and profit|W Balance sheet and cash flow|W Bank reconciliation|accounting/reports.py · accounting, phase15_audit|—|
|29 Tax|W Inclusive and exclusive sale calculations|W Output tax and return rounding|M Input VAT and tax group reporting|pos/pricing.py, accounting/reports.py · pos, corrections|High F07|
|30 CRM|W Scoped lead and follow-up|W Consent and group profile|P Limited customer timeline and segmentation|engagement/views.py · engagement, Chrome|Medium F12|
|31 Loyalty|W Member points and promotions|W Gift card claim contention|W Wallet and return credit|engagement/benefits.py · engagement, corrections|—|
|32 Messaging|W Consent recheck and retry|W Owner reminder window deduplication|U Hosted bulk delivery and mailbox results|engagement/notifications.py · engagement, subscription_portal|High F01|
|33 WooCommerce|P Product and variation mock sync|P Mock order mapping and conflicts|U Live store round trip|integrations/adapters.py · integrations|High F02|
|34 Catalogue|W Opt-in public projection|W QR and private field exclusion|P Category and price controls need full combination tests|engagement/views.public · engagement, Chrome|Medium F14|
|35 Employees|W Commission and return adjustment|P Member record substitutes for employee profile|M Targets and attendance|engagement/models.py · engagement|Medium F12|
|36 Adapters|W Local signed event deduplication|P Merchant payment and courier mocks|U Provider acceptance and scoped live credentials|integrations, subscriptions/reconciliation.py · integrations, subscription_sandbox|High F02|
|37 Reports|W Stock and financial statement filters|M Dead stock and employee sales reports|B Ledger API ignores page selection|accounting/views.api_report · reporting, phase15_audit|Medium F09, High F11|
|38 Settings|W Onboarding defaults and invoice setup|P Currency and timezone restricted|P English POS and incomplete translated validation|onboarding, templates/pos/station.html · onboarding|Medium F13|
|39 Data operations|W Product import validation and replay|W CSV, workbook and PDF export authorization|P Database restore exercised without complete private media recovery|catalogue/imports.py, accounting/exports.py · reporting|High F03|
|40 Extensions|W KOT, modifiers and settlement|W Warranty, serial and repair cases|M Optional manufacturing extension|industry/models.py · industry|Medium F12|

## Website and commercial journey

|Phase 14 area|Check 1|Check 2|Check 3|Evidence|Severity and task|
|---|---|---|---|---|---|
|A Public site|W Home, feature index and three guides|W Solutions index and six industries|W About, contact, FAQ and help rendering|website/views.py · website, Chrome|—|
|B Publication|W Draft, publish and withdraw|W Blog and category filtering|U Independently approved legal content|website/services.py · cms|High F01|
|C Signup|W Pricing visibility and terms gate|W Verification and concurrent provisioning|U Hosted email and SMS delivery|signup/services.py · signup|High F01|
|D Setup|W Resume, skip and revisit|W Stale selection and plan denial|P Some tasks link out to existing modules|onboarding/services.py · onboarding|Medium F14|
|E Manual checkout|W Invoice and fee snapshot|W Proof, independent approval and receipt|U Real settlement reconciliation|subscriptions/billing.py · manual_checkout|High F02|
|F Gateway|W Signed wakeup and no paid grant|P SSLCommerz and aamarPay local protocol tests|M Native bKash and Nagad adapters|subscriptions/gateways.py · subscription_sandbox|High F02|
|G Owner portal|W Invoice history and preferences|W Scheduled changes and cancellation|W Isolated support ticket access|subscriptions/portal.py · subscription_portal, support_analytics|—|
|H Acquisition|W Demo isolation and expiry|W Referral consent and conversion|W Demo inquiry and follow-up|signup/demo.py, acquisition.py · acquisition, Chrome|—|
|I Support and analytics|W Searchable guides and FAQs|W Private images and scoped downloads|P Churn uses coverage history without historical suspension states|subscriptions/analytics.py · support_analytics|Medium F10|
|J Release|W Canonicals, sitemap and private noindex|W Local Passenger and restore drill|U Actual cPanel, proxy, backup and cron|website/seo.py · phase14_release, check_release|High F01|

## Accounting, database and performance findings

The independent purchase and sale fixture began with item A at 3 × 4 and B at 2 × 5 BDT. Receiving two A at 7 plus 1.50 freight gave A a carrying value of 27.50 across five units. Selling two for 20 consumed 11. The same checkout key returned the original receipt. A closed at 3 units and 16.50. Combined inventory and stock control both closed at 26.50. Cash 5 and bank 6 left AR 9 and AP 15.50. Profit was 9, cash movement 11, assets 46.50 and liabilities plus equity 46.50. Re-read persisted balances and summed movements matched. No unexplained imbalance in this fixture. Separate test_corrections and test_accounting cases cover original-price returns, competing quantities, transfers, bank statements, period locks and reversals.

- **High F07**. Shift close saves expected, counted and closed directly in pos/operations.py. test_sale_replay_posted_invariants_and_collection closes at 33 against 34 expected. No independent approval record was located. Do not treat the difference as resolved. Purchase commands accept freight but lack separate supplier discount and input VAT capture. The tax report targets Output tax. Cash and Bank are the two TENDER controls. No tax compliance conclusion is supported.
- **High F06**. Catalogue group pricing is selectable in catalogue/selectors.py. POS price_cart passes quantity without a selected price group. A customer selection alone does not establish the advertised group rate. Test the commercial pricing policy before selling tier-based plans.
- **High F11**. With 31 distinct posted journal entries, HTML showed 25 rows. API requests with page=1 and page=2 returned identical 31-row data. accounting/views.api_report constructs all rows. This contradicts the bounded-list objective in API_SPEC.md. The specific endpoint does not define a working second page. A consumer appending pages can double count. This is a delivery defect, with no duplicate posting observed.
- **High F11**. One ledger HTML request issued 23 queries including one business FOR UPDATE. accounting/views.books and api_report use lock=True within transactions. tenants/context.resolve also locks the business on writes. Large unbounded reports may delay the same business's checkout. The test measures a lock and query count, not actual production latency or a deadlock.
- **Medium F10**. subscriptions/analytics.snapshot constructs a dictionary of current terms, iterates businesses and builds paid sets. Churn uses historical coverage without historical suspension state. Measure memory at deployment scale and label estimates. Recorded refunds represent external events, without money movement.
- **High F03**. No migration drift or database corruption observed. The owner JSON export in subscriptions/views.export includes business settings, locations, roles and memberships, excluding full ledgers and transaction history. Synthetic PostgreSQL recovery does not establish private media recovery, encryption, recovery objectives or a rollback of every release.

## Security, release and support findings

- **High F05**. The ledger HTML and API responses had no Cache-Control header in the isolated client. A noindex directive does not enforce cache privacy. Shared cache leakage was not demonstrated. Require private no-store and verify actual proxy and shared-device behavior. Branch-scoped warehouse access and cashier printing lack independently demonstrated per-warehouse and separate print controls. Confirm role requirements and privileged MFA before pilot.
- **High F04**. subscriptions/policy.meter enforces explicit calls. Catalogue images emit storage_bytes. No production caller emitting usage_units was found. A capped package can promise a limit that activity never consumes.
- **High F02**. integrations/adapters.PROVIDERS selects WooCommerceMock, PaymentMock and CourierMock. Subscription sandbox tests deliberately isolate results from coverage. bKash and Nagad use doubles. Signed event tests and manual approval do not verify merchant credentials, hosted payments, real shipment delivery or live statement matching.
- **High F01**. Local demo counts were zero visible offers and zero published terms, privacy, retention or refund pages. Mail uses the file backend. Verify actual staging configuration independently. HTTPS subdomain and preload warnings require a domain-owner decision. No production deployment, hosted TLS, real cron schedule or off-host recovery was tested.
- **Medium F10**. subscriptions.models.Event carries business, actor, action, detail and time. Consistent outcome and correlation are absent. **High F11**. DRF defaults to authenticated sessions. The separate external-client credential lifecycle remains unverified. **Medium F13**. BDT and Asia/Dhaka assumptions and English POS text constrain locale claims.
- **High F15**. No successful cross-tenant access was observed in the tested role, branch, private file, support, API, export or job scenarios. This does not certify every record or integration. Require independent security, accounting, privacy and operational reviews. No current supply-chain advisory refresh or independent license opinion is claimed from pip check.

## SRS cross-reference

|Requirements|Evidence and outstanding scope|
|---|---|
|FR-001–004|Identity, tenant, branch and grant tests. See modules 10–11 and F05.|
|FR-005–007|Modules 03–04, 13–15. Usage producer, POS pricing and hardware remain open.|
|FR-008–012|Modules 16–22. Purchase, custody, replay and adjustment tests passed within fixtures.|
|FR-013–017|Modules 12, 23, 25–29. AR/AP, reversal and statements reconciled. Variance approval remains missing.|
|FR-018–020|Modules 30–34, 36, 39. CRM and product imports tested. Provider acceptance remains external.|
|FR-021–025|Modules 01–08, 18, 38–39. Audit, recovery, localization and device gaps remain.|
|FR-026–030|Website rows A–E cover public routes, CMS, registration, onboarding and manual checkout.|
|FR-031–035|Website rows F–J cover gateways, owner portal, acquisition, support, analytics and discovery.|

Stop at Phase 15. No production fixes, provider transactions, deployment or Phase 16 work. The next decision is remediation scope and the staging prerequisites in P15-F01.
