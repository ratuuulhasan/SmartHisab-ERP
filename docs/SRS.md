# Software requirements specification

FR-035 · Publish discoverable English and Bangla website URLs with CMS metadata. Keep private, unapproved and interactive pages outside search indexing. Require verified public trial enrollment in production. Rehearse PostgreSQL recovery, scheduled jobs and Passenger startup before seeking hosted acceptance.

FR-034 · Selected owners and active platform superusers can exchange private support messages and images. Visitors search published localized guides and FAQs. Operators can reconcile subscription collections, externally confirmed refunds and recurring estimates by currency.

FR-033 · Visitors can practice synthetic sales in expiring session-scoped shops. Platform staff with superuser authorization can review consented inquiries, manage codes and track verified trial conversion. Marketing consent is optional.

FR-032 · The active owner can review current and prepaid terms, compare next-term upgrades and downgrades, schedule renewal invoices, inspect payment history, select expiry notices, update future billing details and request cancellation. Keep feature and quota checks effective at term boundaries.

FR-031 · Bind sandbox attempts to authorized subscription invoices. Verify provider status independently, deduplicate signed events, reconcile uncertain outcomes and keep test results outside paid coverage.

FR-030 · Owners can obtain a priced subscription invoice, submit a manual payment and download a verified receipt. An independent platform operator checks settlement. Replays cannot extend coverage twice.

FR-029 · Owners can resume twelve setup steps per business after logout, skip optional tasks and return to them. Reuse provisioned resources, validate branch and edition on writes and reject conflicting submissions. See [onboarding](ONBOARDING.md).

FR-028 · Public pricing must match available approved editions. Require published terms, verified contact and validated password before granting a trial. Concurrent completion creates exactly one tenant, owner membership and trial. A failed initialization leaves no partial tenant. Preserve existing operator and member access.

FR-027 · Platform superusers manage public branding, images, bilingual copy, navigation, FAQs, testimonials, notices, articles, categories, policy and SEO fields. Separate draft and live versions must survive concurrent edits without silent overwrites. Only an explicit publication changes the live version. Reject unsafe input and keep draft media private.

FR-026 acceptance includes bilingual standalone POS, inventory and accounting guides, links from all six industry pages and preservation of tenant context. Trial promotion and initial coverage must agree for future and withdrawn editions.

FR-026 · Public visitors can browse product information in English and Bangla without an account. Signing in opens /app/ unless a safe destination was supplied. Only authorized operators enter /platform/. No tenant metrics, invented endorsements or unapproved prices may appear on the homepage.

FR-027 through FR-035 are planned in order for 14.2 through 14.10. See ROADMAP.md for dependencies and acceptance requirements.

SmartHisab sells access to the platform. The platform operator manages subscriptions, while business owners manage their own trading records. A single user may work for multiple businesses with a different role at each. Default language options are Bangla and English, default currency BDT and default reporting timezone Asia/Dhaka. Store timestamps in UTC and interpret business dates in the tenant timezone.

|ID|Requirement and observable acceptance|
|---|---|
|FR-001|Registration, login and reset use one custom identity. Revoking membership terminates access to that business on the next request.|
|FR-002|Every read, write, queued job and download resolves an authorized tenant. A second business cannot discover another's object by changing an identifier.|
|FR-003|A business owns branches and warehouses. Branch-limited users can select and transact only at assigned locations.|
|FR-004|Owners delegate granular view, create, edit, approve, print and export grants. Cashiers need separate authority for cost and margin.|
|FR-005|The operator edits versioned package terms, cycles, trial, grace, features and limits. Concurrent requests cannot exceed a quota.|
|FR-006|Products use configurable variants and units. Validate SKU and nonempty barcode uniqueness within the business.|
|FR-007|Bulk barcode and QR labels identify the selected variant and work in a print preview.|
|FR-008|Each posted stock change has a source and signed quantity and value. Rebuilding from movements matches balances.|
|FR-009|Receive supplier purchases, allocate partial payments, compute landed costs and track supplier due.|
|FR-010|Checkout computes prices and tax on the server. A repeated checkout returns the original receipt.|
|FR-011|Partial returns consume remaining invoice-line entitlement. Exchanges link a return with a replacement.|
|FR-012|Transfers distinguish dispatched and received stock. Counts post approved differences with reasons.|
|FR-013|Contact ledgers reconcile with AR/AP control accounts as of the same cutoff.|
|FR-014|Opening float plus signed shift cash activity reconciles to counted cash and approved variance.|
|FR-015|Post balanced journals once per source event. Correct with linked reversals in open periods.|
|FR-016|Store tax basis, rate and amount at posting. Later rate changes preserve historical invoices.|
|FR-017|Trial balance, P&L, balance sheet and cash flow use posted journals with period and branch filters.|
|FR-018|CRM follow-ups, points, gift cards and campaigns are business-scoped and have auditable redemptions.|
|FR-019|Verify external events, deduplicate and reconcile adapter outcomes before financial posting.|
|FR-020|Dry-run imports report row-specific errors. Authorized exports use the same scoped filters as reports.|
|FR-021|Record actor, business, target, outcome and correlation ID for sensitive actions. Support access expires.|
|FR-022|An isolated restore recovers the database and matching files and passes reconciliation checks.|
|FR-023|Localize navigation, formats, validation and receipts in Bangla and English.|
|FR-024|Core cashier workflows support keyboard, narrow screens, visible focus and printable receipts.|
|FR-025|Separate operator screens cover onboarding, packages, suspension, support, billing and audit.|

## Quality and acceptance
Use paginated queries with measured query counts and indexed tenant/date filters. Establish representative load and agreed latency, backup and recovery targets before release. Transactions must survive retries, worker interruption and concurrent sales. Production requires TLS, a supported PostgreSQL server and migration rehearsal. Test Chrome, Edge, Firefox and mobile layouts. cPanel hosting must support Passenger, Python and cron. See the [test matrix](TESTING.md) and [release gate](RELEASE_CHECKLIST.md).
