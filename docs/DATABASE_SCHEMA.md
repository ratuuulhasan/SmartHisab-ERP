# Relational design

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
