# Security boundaries

UI-33-11 · Customer history is private, GET only and never cached. Filter choices use the same authorized sources as the combined page. No free-form evidence, campaign body, contact destination, follow-up note or payment identifier appears in the projection. [Access rules](UI_33_TIMELINE.md).

UI-26 · POS lookup never grants catalogue or stock rights. Require product.view and catalogue read for a private photo and recheck on every request. Quantities require purchasing read, trade.view and assigned warehouses. Scope POS stock to the user's open register. Reject non-assigned warehouse selectors for authorized product stock viewers. Do not expose valuation, all-location counts, private photo bytes or links via the public catalogue.

AUTH-01 · Role alone no longer requires MFA in any environment. Preserve enrolled devices and active membership policies. Password compromise now suffices for an unenrolled operator without a policy. Require independent risk review before release. Bind staff and superuser flags to each login session and require fresh login on change. Existing privileged sessions without that snapshot must sign in again.

P22-03 · [MFA security and key custody](MFA.md) covers staff, superusers, enrolled users and active member policies. Share verification between browser and API. Never log pairing secrets or codes.

P22-02 · Use TenantContext.locations() and documents() for row scope after membership, operation and subscription checks. Use require_full_branch() where partial aggregates would misstate branch-wide results. Recheck linked objects and idempotent retries. [Warehouse matrix](WAREHOUSE_ACCESS.md).

P21-01 · See [security handling](SECURITY_POLICY.md) and [support escalation](SUPPORT_POLICY.md). Both documents require operator approval before publication.

P18-01 · Production warnings and errors use allowlisted JSON on stderr. Configure restricted alert collection and redact proxy paths, callbacks and private credentials outside Django. See [audit](SECURITY_AUDIT.md).

P16-06 · Viewing any printable POS receipt requires pos.sell and pos.print, a readable POS subscription, the selected business and branch, and the original cashier or owner. The sales history still shows invoice numbers and totals for the cashier. Sales can be issued without print access. The migration preserves prior seller access, so review existing roles and remove pos.print where necessary. Revocation affects subsequent requests. Previously saved or physically printed copies cannot be recalled.

P16-01 · The outer indexing middleware applies private, no-cache and no-store on all non-public pages including ledger API results and error responses. Verify the proxy retains these directives on staging.

P14-10 · Apply ownership, branch permissions and entitlement checks regardless of search headers. Indexing is opt-in. Crawlers can read the noindex response on login and restricted routes. Production self-service creation stays pending outside verified enrollment. Check source IP handling, private file routing and TLS on the actual host. Keep unsubscribe paths out of logs.

P14-09 · Attachments require selected active ownership or the active platform superuser route. Bind ticket and reply together, normalize to PNG, prevent caching, audit downloads and conceal author addresses. A summary grant confers no ticket privileges. Owner billing support remains available on expiry. Keep guides public and ticket content private.

P14-08 · A session-held capability, server expiry and row locks isolate simulated sales. Demo reset never grants an ERP identity or extends expiry. Superuser authorization protects platform sales notes and contacts. Separate contact and tracking consent. Never match an inquiry by email alone or accept client-provided lead ownership.

P14-07 · Restrict preferences, history and cancellation requests to the active selected owner. Bind reminders to coverage, recheck active membership and preferences before delivery and address only the owner account. Keep email content minimal and review ambiguous sends. Historical coverage and browser-supplied plan labels cannot grant access.

P14-06 · Restrict sandbox to a designated business, authenticated owner and fixed HTTPS provider hosts. Authenticate notification bytes before processing, bind references to the merchant and invoice and recheck scope at reconciliation. Require separate relay secrets and prevent credential logging. See [provider limitations](SUBSCRIPTION_SANDBOX.md).

P14-05 · Active selected owners submit only through configured methods. The independent superuser compares to an external statement. Serve normalized proof only through the audited platform guard with no-store. Owner exports exclude proof bytes, hashes and approval notes. Emit a reason only for a rejected payment and an empty string for other states. PostgreSQL limits verified references, invoice settlements and evidence hashes. Never log evidence or enter credentials in review notes.

P14-04 · Resolve current membership, owner, active tenant, saved locations and subscription writes on the server. Require the corresponding feature to save or revisit optional tasks. Compare the submitted branch and version under lock. Persist setup audit events atomically.

The registration challenge belongs to the initiating Django session. Rate-limit by source and hashed contact keys. Use eight-digit random channel-specific codes with keyed digests, a 15-minute validity window and five failed code comparisons. Require a second code when SMS verification is enabled. Never accept an application ID or tenant ID from the verification form. Validation and provisioning failures must not create an active identity. Completion does not establish an authenticated session. Keep development mail private, exclude codes and phone numbers from operational logs and expire pending applications via cron.

The CMS uses active superuser checks at the route and write service, CSRF, row locks, version checks and platform-only audit events with revision identifiers. No draft-preview query parameter on a public route can grant access. Public image reads require a currently published revision. Validate plain text, HTTPS links, contrast and bounded decoded images, then use Django escaping and server-encoded PNG responses. Disable shared caching. Reject scriptable uploads. Require the host to enforce upload limits before request parsing.

Public informational guides ignore business identifiers and read no tenant data. A guide link has no effect on grants, session selection or subscription state. Test both anonymous and authenticated public navigation, including requests naming another business, and verify the private catalogue still denies that business.
Threats include a cashier escalating branch privileges, leaked export URLs, replayed payment callbacks, stale support sessions and data exposure through shared projections. Deny by default. Establish tenant scope before all lookups, including form options, related object fields, report aggregations and async results. Cache keys carry business, branch and permission context. Platform staff use separate permissions; Django admin tenant models require scoped querysets, relation choices and actions or stay unregistered.

|Boundary|Control and required proof|
|---|---|
|Session and reset|Django password hashing, generic reset responses, one-time expiring token, session rotation, inactivity policy and optional privileged MFA. Rate limit by identity and source using shared state. Test revocation and enumeration resistance.|
|Support|Business or designated authority grants named staff a purpose, scoped actions, start/end and revocation. Record real actor and effective scope on each action. Expiry applies to active sessions and queued work.|
|Browser|Template escaping, safe HTMX fragments, CSRF, secure HttpOnly cookies, SameSite, HTTPS redirect, explicit hosts/origins, clickjacking protection and DEBUG off. Trust proxy headers only from configured hosting proxy.|
|Tenant and branch|Reload membership, entitlement and assignment each operation; related IDs constrained in DB. Lists, searches, hints, direct downloads and admin must pass two-tenant tests.|
|Files|Private storage outside the web root, opaque names, allowlisted format, signature/size and image decode validation. Authorize download at access time. Public catalogue exposes explicitly published projections only.|
|External events|Verify provider signature on raw body, timestamp/window where supported, dedupe by provider account/event and reconcile amount, currency and invoice. Reject unverifiable events.|
|Jobs and imports|Store actor and scope, reauthorize execution and result access. Limit file rows, expanded archive size and retry attempts. Neutralize formula-like text including leading whitespace/control characters on export.|
|Audit and secrets|Log action, outcome and correlation IDs. Redact bodies, customer details, tokens, cookies, reset links and payment data. Separate protected configuration, rotate secrets and restrict log/backup readers.|
|Deployment|Least-privilege PostgreSQL role, scoped migration authority, TLS, private media, verified backups, dependency review and production deployment checks.|

Security acceptance requires tests for list/detail/create/update, foreign references, branch filters, exports, private files, jobs, admin, support expiry and invalid webhook replay. Use controlled fixtures and no production data. Record findings and fixes before release.
