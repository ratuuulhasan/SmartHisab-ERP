# System architecture

P14-10 · Website discovery lives in apps.website.seo. Middleware applies the default indexing restriction around Django responses. The public page renderer explicitly opts eligible content into discovery. The first production allowed host determines the canonical HTTPS origin. Existing service guards remain authoritative.

P14-08 · signup.demo owns the ephemeral simulation. signup.acquisition and sales_views operate on platform inquiries. The existing public CMS supplies the outer page layout and branding. Only the operator dashboard queries the verified trial cohort. No payment or tenant permissions are added to demo sessions.

P14-07 · subscriptions.portal coordinates owner preferences, plan comparison and cancellation through existing services. The coverage policy resolves effective access at request time. subscriptions.reminders uses PostgreSQL for notice deduplication and email claims and Django mail for delivery outside transactions.

P14-06 · Subscription gateways use bounded standard-library HTTPS calls outside atomic reservation and reconciliation transactions. The protected invoice supplies the tenant scope. The existing manual settlement service remains the real payment path.

P14-05 · Existing subscriptions.billing owns invoice issue and locked settlement. Customer and operator views share immutable records. Evidence normalization precedes the business lock. No external provider event or new worker is required.

P14-04 · apps.onboarding coordinates tenant, industry and POS services in an atomic step. Signup and setup share industry templates. Operational data remains in the owning modules. See [setup flow](ONBOARDING.md).

Phase 14.3 adds apps.signup to the modular monolith. Public offer selectors use explicit approvals and the existing subscription editions and prices. A session holds a random application identifier. Verification rechecks published terms and subscription availability under PostgreSQL locks before calling the tenant and subscription services. Provider calls run outside financial and provisioning transactions. No payment is posted during trial activation.

The website application reads platform-owned public defaults through catalog.py and overlays locale-specific published revisions in services.py. The editor uses the subscriptions platform guard and audit service. Entry locks serialize edits. Public rendering and marketing labels cannot modify tenant permissions, pricing, payment verification or trial policy. Static and application-served PNG paths remain separate.

A single Django deployment serves public:home at /, workspace:home at /app/ and platform:dashboard at /platform/. Existing business module routes retain their paths and authorization checks. The public layout reads presentation settings only. DRF under /api/v1/ shares domain services with Django forms. Store data in PostgreSQL. An external scheduler invokes bounded database-backed jobs. Local Bootstrap grid, HTMX, vanilla JS and Chart.js require no server-side JS runtime.

## Request and posting boundaries
Authentication yields an identity. Context resolution validates the active membership, business status and branch assignment. A selector starts from authorized rows before applying search, pagination or related joins. Forms and serializers scope related choices. A command service checks grants and entitlements again, checks related ownership and enforces invariants inside the transaction. Views translate domain outcomes into HTML or API responses.

For stock or financial commands the service opens one atomic transaction, claims the command key, locks relevant records in the documented order, snapshots prices/cost/tax, posts movements, allocations and a balanced journal, writes audit and outbox, then commits. Failure rolls everything back. The job runner delivers external effects after commit. Platform billing has separate models, permissions and reports.

## Planned source layout
config/settings separates base, development, testing and production. apps/authentication owns custom User. apps/tenants, businesses, branches and users own context and grants. subscriptions and platform_admin serve the operator. Product, inventory, purchasing, sales, POS, payments and accounting apps expose services for mutations and selectors for reads. Dedicated apps own CRM, integrations, exports, support, audit and jobs. Each app keeps migrations, tests and its own API serializers and views. Shared templates, static, locale, private storage and scripts have separate roots. Establish application directories with their first working components.

## Phase 01 service conventions
The session stores selected business and branch IDs. Read handlers obtain a fresh TenantContext through apps.tenants.context.resolve. The business selector for switching starts from active memberships. A successful business switch clears the branch. A role grants independent actions within assigned branches. Business ownership supplies administrative authority only after an active membership check. Platform flags confer no tenant grants.

Tenant mutations accept the actor, session, expected scope, typed form values and optional target key. The service locks the authorized business, reloads membership, compares expected business and branch, resolves targets from scoped selectors and writes the change and audit event in one transaction. The GET form and service each check access. Keep Django views and future API actions on the same service. A tenant-wide admin action requires owner authority; future delegated access administration needs a separate non-escalation policy.

## Background execution
Persist event, tenant, dedupe key, attempts, available time, lease expiry and last sanitized error. Workers lease bounded batches with row locks and skip locked rows on PostgreSQL. Commit claims before network I/O. Recover expired leases, back off on transient failure, surface exhausted retries. Recheck tenant status and current permission before releasing exports. A timed-out payment enters reconciliation before further capture attempts.

## Dependencies
Phase 00 adds no application dependencies or vendored assets. Phase 01 selects patched Django 5.2, DRF, psycopg and test tooling. Later phases review Bootstrap, HTMX, Chart.js, OpenPyXL, ReportLab, Pillow, python-barcode and qrcode at first use, including bundled fonts and transitive notices. Record exact pins, upstream license and compatibility evidence in the inventory before distribution. [Django database support](https://docs.djangoproject.com/en/5.2/ref/databases/) · [Python compatibility](https://docs.djangoproject.com/en/5.2/faq/install/)
