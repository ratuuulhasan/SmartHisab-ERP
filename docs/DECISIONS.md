# Decision record

## Phase 03

- D-015. One product owns one initial variant created atomically. Variable products reuse the same attribute axes for subsequent variants. Canonical SKU and barcode uniqueness is per business.
- D-016. The most specific applicable branch wins, then pricing group, quantity threshold and effective start date. A variant's retail price is the fallback.
- D-017. Private product images are re-encoded and metered in the database. Browser printing supplies label output. CSV and Excel previews validate the first variant without persisting rows.
## Phase 02

- D-011. Preserve existing Phase 01 workspaces on a private legacy edition. Fresh workspaces without a configured trial begin pending. The platform owner chooses commercial terms.
- D-012. Store package revisions, calendar-cycle prices and dated coverage separately. Enforce access from actual timestamps and serialize quota checks, settlement and scheduled changes on the business row. The cron projection supplies dashboard counts.
- D-013. Manual verification requires a separate operator and an exact invoice amount/currency. Protect verified references across invoices and retain settled billing history on PostgreSQL. External gateway capture is scheduled for Phase 10.
- D-014. Support grants expose a read-only branch/warehouse count summary to one named active staff account for up to 24 hours. The business owner can revoke access immediately. Each successful access has an audit entry.

|ID|Decision|Consequence|
|---|---|---|
|D-001|Owner confirmed PostgreSQL for production, integration tests and cPanel hosting. SQLite is local-only.|Use Django PostgreSQL backend and psycopg; test constraints, locking, migrations, backup and restore on PostgreSQL.|
|D-002|Django modular monolith with custom User from first migration.|Services shared by HTML, API and jobs enforce explicit scope.|
|D-003|Perpetual weighted-average by warehouse and variant, immutable source-linked postings.|Store quantity and value, use original cost for sale returns and reconcile movements. FIFO requires separate design/tests.|
|D-004|Transactional posting kernel before purchase and sale modules.|Later general accounting screens consume the same journal history.|
|D-005|Cron invokes database-backed jobs; integration side effects follow commit.|Deploy on compatible shared hosting and recover expired leases.|
|D-006|Owner authorized publishing file updates to GitHub origin ratuuulhasan/SmartHisab-ERP.|Verify and push coherent task updates; inspect remote history before publishing, preserve credentials and local artifacts.|
|D-007|Initial rounding, lock order, transfer and reservation policies are specified in BUSINESS_RULES.md.|Test these contracts before exposing posting; record changes with migration/reconciliation impact.|
|D-008|One tenant-defined role per ordinary membership, with multiple action grants and explicit branch assignments. The owner also requires active membership.|Owners alone delegate membership/roles. Platform superusers must separately qualify for tenant access.|
|D-009|Register an email identity with an unknown generated password and send Django's expiring password setup link.|Mailbox possession is required to choose the initial password. Login/reset/register share database-backed throttling.|
|D-010|PostgreSQL composite foreign keys protect cross-tenant role, warehouse and access references; both engines use scoped forms and services.|Four direct-write constraint tests run on PostgreSQL. SQLite skips those four.|
