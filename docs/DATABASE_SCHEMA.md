# Relational design

UI-33-14 · POS Receipt.card and corrections Settlement.card are nonnegative numeric(20,2), zero on historical rows. PostgreSQL guards extend tender totals. `card_settle` references the receipt document, unique by source. [Upgrade](UI_33_CARDS.md).

UI-33-05 · accounting.0006 adds WalletEntry, scoped immutable document evidence and deferred posting checks. pos.0005 adds WalletRequest with fixed terms, scoped shift and document, decision history and a deferred owner check for incoming entries. Verify custom control names and codes before upgrade. See [migration notes](UI_33_WALLETS.md).

UI-32.5 · subscriptions.0012_bkash_checkout adds BkashCheckout, protected one-to-one with SandboxAttempt. Scope is inherited via attempt → invoice → business. Stores a unique provider payment ID, signature digest, return outcome, irreversible execution claim in the service, transaction digest and creation time. No customer wallet, PIN, OTP, access token or merchant secret is stored.

UI-32.4 · subscriptions.0011_platform_health adds HealthSample with unique kind and slot, started and seen timestamps and numeric count. Only fixed labels are written. A ring of 168 UTC hour slots per error or queue type bounds growth. Each latest checkpoint uses its own slot. Older unused slots remain until overwritten, and are excluded outside the time window.

UI-32.3 · accounting.0004 adds ExpenseSchedule (branch, account, unique case-insensitive bill name per business and branch, estimate, first and next due dates, active) and ExpenseDraft (schedule, due date, unique key, decision, unique optional document). accounting.0005 enforces composite tenant references, freezes schedule terms and prevents changing finalized drafts or their identities. No historical backfill.

UI-32 · trading.0008_purchase_terms adds nullable Movement.purchase_terms JSON with decimal strings gross, discount, discount_percent, net, vat_rate, input_vat. Null means no adjustments. No backfill. Input VAT is reserved as asset 1350.

## P22-06 changes

trading.0006 adds supplier grouping. industry.0003 adds Employee, Workday, SalesTarget, Payroll, Recipe and ProductionRun. industry.0004 protects branch relationships, immutable production records and payroll transitions. Review reserved codes and account names before migration. See [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md).

P22-04 · PostgreSQL accounting.0003_posting_controls adds a partial unique index on reversal sources, calendar and seal validation, and a deferred posting-event requirement. See [upgrade checks](ACCOUNTING_CONTROLS.md).

P22-03 · authentication.0002_mfa creates Factor (one per user, nonce, last accepted counter, recovery digests and expiring reset state), FactorPolicy (one per business) and FactorEvent (protected user, action, timestamp and optional operator and case reference). Verify and consume under user then factor row locks.

P22-02 · WarehouseAccess references BranchAccess and Warehouse. PostgreSQL composite foreign keys enforce matching business and branch for both references. The unique assignment and warehouse pair is backfilled once for existing locations. See [warehouse access](WAREHOUSE_ACCESS.md).

Trading 0005 adds trade_branch_date_idx on trading_document (business_id, branch_id, date, id) using PostgreSQL concurrent index creation. No business rows change.

Tenants 0004 appends pos.print once to existing roles with pos.sell. New sellers need an explicit grant. Schema rollback retains the JSON grant, which older code ignores. If reapplying this migration, recheck all role restrictions before allowing access.

Trading 0004 adds an optional protected price group on customer contacts with a composite business foreign key and a customer-role check. Existing contacts keep general pricing.

pos.0004_variance_approval adds one immutable approval per closed shift with a nonzero difference. PostgreSQL enforces the composite business and shift reference, independent reviewer, reason and immutability. No historical approvals are inferred.

P14-10 · No schema changes. The sitemap selects live CMS keys and default public routes. No search tables, customer exports or new token storage.

subscriptions.0010_support_center adds Ticket category and priority, nullable Reply.from_platform for historical messages and optional Reply.attachment bytes. ConfirmedRefund protects the verified Payment and operator references with a unique external reference, positive decimal amount and recording time. Currency and business derive from the payment and invoice. CMS guide uses existing Entry and Revision.

signup.0002_demo_and_acquisition · DemoBusiness has a unique capability hash and expiration index. DemoSale cascades only from its synthetic shop. SalesLead owns versioned operator follow-up history through SalesNote. Referral codes are unique. Consent constraints protect optional Application and SalesLead campaign and referral fields and Application lead linkage. Existing applications remain unattributed.

subscriptions.0009_owner_portal · BillingProfile has a protected business primary key, future invoice label and address, reminder offsets and opt-in. ExpiryNotice references scoped Coverage with a unique coverage and days pair, delivery state and claim timestamp. New Invoice snapshots include billing_address and change_kind. Existing snapshots are preserved.

subscriptions.0008_sandbox_reconciliation · SandboxAttempt inherits ownership through protected Invoice. Unique provider per invoice, random reference, hashed merchant and unique nonempty provider transaction hash. Due time doubles as the lease expiry while checking. SandboxEvent stores unique hashed identity and digest linked to the attempt.

subscriptions.0007_manual_checkout adds setup_fee to Price and Invoice, billed_to and plan_label snapshots, PlatformSettings instructions and Payment method, evidence bytes and hash. A partial unique index covers verified nonempty hashes. Verified Payment and its paid Invoice supply the permanent receipt identity and coverage.

onboarding.0001_initial · Progress uses business as its primary key. Scoped branch and warehouse foreign keys, template, completed and skipped JSON lists, version, update time and inclusive tax flag with decimal rate 0–100. Warehouse requires a branch. The service checks the selected pair. No initial progress backfill.

14.3 · signup.0001_initial. Offer references one immutable subscription edition and stores listing visibility, branch and warehouse names and register prefix. Application has a UUID, owner and contact details, requested sector, offer, protected terms revision, consent timestamp, code digests, expiration, failed attempts and verified business link. PostgreSQL enforces uniqueness of completed email and verified phone, one application per linked business and agreement between verification and business presence. No data migration or automatic publication.

14.2 · website.0001_initial creates Entry unique by language, kind and slug, with an optimistic version counter. Revision stores protected references to Entry and author, creation time, state, validated JSON payload and optional PNG bytes. A check restricts state to draft, published or archived. A conditional unique constraint permits only one draft and one published version per entry. Content changes append revisions. State transitions and platform audit events share a transaction. No tenant tables or initial production records are modified.

14.1 introduces no tables. Public rendering uses singleton PlatformSettings branding and the configured trial edition's sale status, publication time and day count. No business, lead, billing payment or report query is required. CMS persistence belongs to 14.2.

Phase 11 adds industry settings per business and a tracking policy per variant. An identity identifies a batch or an individual unit. Trace links identities to immutable stock movements and documents, including zero-stock entries for damaged returns. PostgreSQL checks document/variant ownership and validates the quantity total at seal time. Service cases link sold identities to the original branch sale and audited case events. Dining tables own kitchen tickets and immutable menu lines. A conditional unique constraint limits occupancy to one active ticket per table. Branch command keys support replay.

Phase 07 adds an AccountDetail per custom trading ControlAccount, unique tenant code and fixed classification. FiscalYear owns contiguous calendar-month Period rows. Memo links the reason to its immutable trading Document. Statement owns signed BankMatch rows; each journal pair can clear once. Composite PostgreSQL foreign keys enforce business ownership. Triggers protect calendar locks, branch and amount matching, statement totals and posted records. Existing ledger pairs and outbox records retain their IDs.

Phase 06 adds corrections_request, corrections_action, corrections_returnline and corrections_settlement. Request stores warehouse, destination, optional original document, reason and immutable proposed lines. Action stores each idempotency key, actor, resulting state and optional posted document. ReturnLine links a returned variant and its allocated net, tax and cost snapshot to its original source. Settlement records refund, credit, original due reduction, drawer and replacement invoice. Receipt.credit holds customer credit or a linked exchange allowance. PostgreSQL guards protect tenant references, source/document consistency, allowed state changes, settlement totals and posted records.

Phase 05 adds pos_register, pos_shift, pos_producttax, pos_savedcart and pos_receipt. The receipt owns the immutable checkout snapshot and references one trading document and one shift. Stock movements, paired journal entries and posting events remain in trading. PostgreSQL enforces open-shift uniqueness, scoped foreign keys, settlement equality, matching cashier and warehouse, and immutable receipts and closed shifts. Migration 0002 requires the Phase 04 ledger functions.

Phase 04 adds trading_contact, trading_controlaccount, trading_document, trading_orderline, trading_balance, trading_movement, trading_journaltransfer and trading_postingevent. Document.source links receipt to order, payment to open item and reversal to the original. JournalTransfer points to one debit and one credit account. Joining its document supplies contact, date, currency, actor and branch. A balance is unique per warehouse/variant. PostgreSQL migration 0002 adds composite ownership references, immutable ledger triggers and sealed-document checks.

Catalogue 0001 creates tenant-owned Category, Brand, Unit, Attribute, Option, Product, Variant, Selection, Component, ProductImage, PriceGroup and PriceRule. A selection links a variant to an attribute option. Components link a combo product to constituent variants and quantities. Price rules reference a variant and optional group and branch. Catalogue 0002 enforces tenant-matching references and canonical identifiers on PostgreSQL. See apps/catalogue/migrations for exact keys and checks.
## Implemented in Phase 01
authentication_user has a normalized unique email identity. authentication_authattempt keeps keyed digests, counters and expiry for throttling. tenants_business records its owner and activation flag. Membership is unique per business/user. An ordinary membership references one tenant role containing an allowlisted set of actions. BranchAccess links a member and branch within that business. Branch and warehouse names are unique within a business. Warehouse references one branch. AccessEvent records business, actor, action, target ID and time. PostgreSQL migration 0002 enforces four composite ownership references. Additional commercial settings, document codes and operational tables below belong to future migrations.

## Target schema
Logical design ahead of migrations. Primary keys are surrogate IDs. Tenant rows carry a required business_id including line items, events and projections. Use protected references for historical data. Where a child stores both business_id and a parent key, enforce matching ownership at write time and with PostgreSQL composite foreign keys to UNIQUE(business_id,id) on the parent. Verify these constraints in migrations and on upgrades. Archive referenced master data. Timestamp and attribute posted records to actor and source.

|Relations|Keys, relationships and constraints|
|---|---|
|users, businesses, business_types, business_settings|Unique normalized login identity. One settings row per business. Business has status, reporting currency, timezone and type.|
|memberships, roles, grants, membership_roles, branch_access|Unique business/user membership, grant by role/action, branch by membership. Platform privileges assigned separately.|
|branches, warehouses|Unique codes per business. Each warehouse belongs to a branch.|
|plans, plan_versions, prices, features, entitlements, subscriptions|Price unique by version/currency/cycle. Subscription terms reference immutable version. Serialize changes per business.|
|subscription_invoices, subscription_payments, coupons, usages|Invoice snapshots amount and period. Unique gateway/provider transaction per merchant. Lock quota counter for check-and-increment.|
|contacts, groups, addresses, credit_limits|Customer/supplier flags, credit currency and limit. Outstanding balances derive from posted allocations and subledger.|
|categories, brands, units, conversions, attributes, values|Business-owned codes. Conversion factors positive. Reject cycles and incompatible dimensions.|
|products, variants, variant_values, combo_lines, images, prices|One sellable variant even for simple goods. Unique normalized SKU and populated barcode per tenant. Unique attribute combination per product. Price effective period, branch, group and quantity tier.|
|batches, serials, movements, stock_balances|Batch identifies variant/lot/expiry. Serial or IMEI unique within tenant. Each movement records warehouse, variant, signed base qty and value, source line/event, lot/serial and time. Unique projection per warehouse/variant with lot and serial detail reconciling to it.|
|purchase_orders, purchases, sale_orders, quotations, sales and line tables|Header owns branch, warehouse, contact, currency, date, status and assigned series/number. Lines snapshot unit conversion, unit price, discount, tax and cost. Unique posted number per tenant/series.|
|returns, return_lines, exchanges|Original posted line required. Lock origin line on every return; save qty, disposition and refund/credit allocation. Link replacement sale and original return.|
|transfers, transfer_lines, counts, adjustments|Source/destination belong to same tenant. Compare source and target, track dispatch/receipt source events individually. Count captures book qty and effective cutoff.|
|registers, shifts, held_sales, cash_movements|At most one open shift per register. Cash events reference shift and tender. Held cart has owner, branch and revision.|
|accounts, payments, allocations, fund_transfers|Payment belongs to one tenant/currency. Allocation points to an eligible open document and contact. Lock on allocation and prevent over-allocation.|
|chart_accounts, fiscal_periods, journals, journal_lines|Unique account code by business. Entry source event unique per tenant. Period dates cannot overlap. Lines require exactly one positive debit or credit; enforce cross-line totals at posting.|
|tax_rates, tax_groups, expenses, other_income|Version applicable rate and classification; posted lines keep historical amounts.|
|leads, followups, loyalty_events, gift_cards, employees, commissions|Append-only points/credit/redemptions and commission basis tied to posting or reversal.|
|integrations, mappings, webhook_events, jobs, idempotency_records|Unique provider event per adapter account and unique (business,operation,key). Store canonical request hash, result reference, attempts and leases.|
|tickets, messages, announcements, support_grants, audit_events|Support grant holds approver, purpose, expiry and revocation. Audit distinguishes operator from effective business user.|
|imports, import_rows, exports, private_files, document_sequences|Bind file owner, business, scope and retention. Unique counter per business/series; allocate under lock.|

Use Decimal quantities and unit costs with at least six fractional places, currency amounts rounded to configured minor units and explicit maximum values validated on input. Index (business, branch, posting_date), (business, warehouse, variant, posted_at), normalized SKU/barcode, open dues and job state/available time. Index actual search patterns after EXPLAIN review. Migration tests insert mismatched children, duplicate normalized codes and invalid journal lines directly. Reconcile stock value/quantity and AR/AP projections against ledgers after migration.

## UI-10 warehouse thresholds

trading.0007_stock_threshold adds trading_stockthreshold (business, warehouse, product, minimum decimal(18,6)). PostgreSQL composite foreign keys bind both referenced rows to the same tenant. Warehouse and product together are unique. Only nonnegative values are valid. No initial rows, stock mutations, scheduled jobs or changes to journal schema. Apply with manage.py migrate before serving the dashboard. On application rollback retain this additive table to preserve owner choices.
