# Posting and commercial rules

UI-33-14 · [Card clearing rules](UI_33_CARDS.md) apply to new shop payments. Keep card gross outside cash and Bank until owner confirmation. Limit card refunds to original card amounts including collections. Reserve both card and wallet amounts against other refund channels.

UI-33-13 · POS sales, collections and stock corrections use the Dhaka business date checked at posting. An exchange replacement uses the checked return date and is independently period-validated. Replays retain the original date. [Cutoff and tests](UI_33_BUSINESS_DATE.md).

UI-33-06 · [Stock loss rules](UI_33_LOSSES.md). Classify damage and expired batches separately. Expiry starts the day after recorded expiry. Select tracked lots explicitly. Approval and posting are separate. Debit Stock loss and credit Stock at posted issue cost. Keep returns and count differences distinct.

UI-33-05 · Shop wallet receipts wait for explicit owner approval. Hold the entire split tender until posting. Net wallet plus actual expense equals gross tender. Return only to the original wallet up to the remaining gross amount and available funds. No provider fee reversal assumed. See [wallet procedures](UI_33_WALLETS.md).

UI-32.3 · A monthly schedule creates drafts only. The owner confirms a paid amount, date between due date and today and Cash or Bank. The normal expense command debits the selected active expense category and credits the confirmed payment account atomically. Reversal leaves the original decision intact. Skip closes one draft. Stop prevents future drafts. See [monthly bills](UI_32_RECURRING.md).

UI-32-02 · Use the original recorded VAT and rate. For each period, sales credits less sales debits give net output tax. Purchase debits less purchase credits give net input VAT. The positive difference of output minus input is estimated payable, the opposite is an indicative credit. Show closing balances separately. Group the frozen taxes on transaction dates, including returns and receipt reversals on their own dates. Never infer rates for legacy rows. No adjustment, filing or settlement is posted.

UI-32 · [Purchase receipt terms](UI_32_PURCHASES.md) govern per-line discount, untaxed capitalized freight, recoverable input VAT and cumulative rounding on returns.

## Payroll, production and reporting · P22-06

[Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) defines posting day, segregation, material rounding, scope and report cutoffs. Fixture controls include gross 115, withheld 7, net 108 and expense 115, plus production value 10 with stock and ledger both 22. Shipment and delivery are excluded.

P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) define reversal dates, allocation cutoffs, reconciliation and year closure.

P22-02 · Owners retain all their business locations. Existing staff inherit the locations in assigned branches as of migration. Future staff and locations require explicit selection. Transfer actors need both locations on every transition. [Detailed rules](WAREHOUSE_ACCESS.md).

P16-05 · Only a business owner with writable purchasing and catalogue access can assign or clear a customer price group in contact editing. An omitted field preserves the assignment. Staff with POS access select a customer, never a group or price. Eligible rules match business, variant, branch or global scope, assigned group or general audience, active dates and quantity. Prefer explicit branch, then group, then highest qualifying quantity, latest start and highest ID. Fall back to retail. Apply promotions and discounts before enforcing the minimum. Checkout recalculates and checks the expected total. Returns use the posted sale allocation even after reassignment.

P16-04 · One newly posted POS sale consumes one usage unit for the active business term, including a restaurant or replacement sale posted through POS. A return does not refund usage. Holds, quotes, payment collections, retries and failed transactions consume none. Existing meter records remain intact. No retroactive billing for sales before this change. Unlimited plans track activity without a quota.

P16-02 · Review shift variances from the selected branch workspace. Only a different authorized pos.review member or owner may approve. Closed nonzero variances including older ones start pending. Approval stores the reviewer, time and reason once. It does not change drawer totals or post an accounting correction. Preserve any supporting evidence separately.

P14-09 · [Metric definitions](SUPPORT_ANALYTICS.md) govern recurring estimates, churn, trial conversion and cash. A confirmed refund is an operator record of a completed external event. Serialize on the verified payment, deduplicate the reference and cap cumulative refunds. Never post it to a tenant journal.

P14-08 · Demo actions cannot post to ERP ledgers. Verified website trials with at least one subsequently verified payment for their own paid subscription count once, including early payment. Limit acquisition grouping to opted-in attribution. See [metric definitions](DEMO_AND_SALES.md).

P14-07 · Compare the target edition with the last confirmed term by grants and limits. A different verified price clears the previous recurring instruction. An open invoice defers an unrelated scheduled invoice. Profile changes apply only to future documents. A cancellation request stops scheduled issuance and starts support review. See [portal rules](SUBSCRIPTION_PORTAL.md).

P14-06 · A matched sandbox lookup never settles an invoice. A browser return or signed notification cannot change entitlements. An eligible open BDT invoice must have no pending manual proof. Repeat initiation reuses the existing attempt.

P14-05 · While no paid coverage exists, add the cycle price’s setup fee. Deduct the coupon percentage from the cycle amount only, rounded half up to cents. Reject nonpositive totals and overflow. Approval under the business lock verifies amount, currency and proof integrity. Extend from the latest dated term end or now, whichever is later.

P14-04 · POS uses an explicit product tax rule first, then the saved business default, otherwise zero. Setup creates no balances. The summary distinguishes skipped steps from completed ones.

Website publication follows the [editor workflow](WEBSITE_CMS.md). Public labels have no effect on commercial terms. A language-specific post requires a published category. An active category cannot be withdrawn while it has live posts. Legal and testimonial publication requires operator confirmation of external review or consent.

### Public trial availability

When an offer has been configured, new self-service coverage comes from the verified public flow. A trial requires positive trial days, publication, active pricing, branch and warehouse entitlements and room for the owner and initial locations. Offers cannot override plan restrictions. Revalidate the accepted terms revision at completion. A public listing can be withdrawn without shortening existing coverage. Separate business creation under an existing identity does not repeat a public trial.

Legacy installations without configured public offers retain the platform default trial when phone verification is disabled. Operator-created businesses still use the existing platform settings. A configured default must be sellable and published by the current time with positive trial duration. Without an eligible edition the business remains pending. Maintenance blocks business creation.

### Financial statements and close

Read only documents with a posting event. Trial balance carries the opening debit-minus-credit balance, period debits and credits, and ending debit or credit. Profit and loss includes posted revenue, returns, cost of goods sold and expenses. Balance sheet carries earlier earnings into equity and shows earnings since fiscal year start separately. The calendar year supplies that start when no fiscal year covers the report date. Cash flow classifies external cash movements by the counter-account and excludes internal cash/bank movements. Reconcile inventory movements and contact open items to their own control accounts at the report end date.

Owners define fiscal years and lock elapsed periods across all branches, including branches without accounting access. Dates outside explicitly locked periods remain open for authorized postings. Reverse accounting vouchers in an open period using the opposite legs; reverse stock and sale effects through their originating modules. Back-office cash allocations affect the cash control account independently of a cashier shift. Use the POS collection workflow for a physical cashier drawer. Bank matching associates posted pairs with bank evidence without generating a second cash entry.

### Posted returns and stock control

Return Clearing bridges the reversing entries and their settlement. Each posted return clears to zero. An original invoice's collectible due excludes collections and applied return credit. Supplier payable uses the equivalent purchase allocation. Store credit is a named customer liability; supplier credit is a named supplier asset. Redeeming either checks the contact's available balance while holding the business lock. Cash refunds reduce the posting cashier's open drawer. Exchanges first reduce original due, then apply the remaining entitlement to the new POS sale. A difference uses the approved settlement method or the replacement sale's tender/credit rules.

Damaged returns record component quantity, original cost and recoverable value without increasing available stock. A signed adjustment uses stock-unit quantity. Physical counts record an absolute quantity. Opening the count sheet captures a warehouse movement watermark. A movement affecting a counted variant before submission or between submission and posting invalidates the count. Drafts and approvals have no stock or journal effect. Dispatch and receipt post separate branch documents linked by the same request.

### POS and drawer

The current sale uses the active branch, the cashier's open register warehouse and today's business date. Scan exact barcodes or select a variant from search. The server applies branch and quantity pricing. Authorized fixed BDT line discounts precede the proportional header discount, with half-up cent rounding in variant order. Reject lines below their minimum price. A configured product rate is either inclusive or exclusive. An unconfigured product has zero output tax.

Cash may exceed the amount left after bank tender, with the excess recorded as change. Record outstanding sale credit only for a customer with enough business-wide credit and a cashier with the credit grant. Collections allocate to one eligible invoice. Shift cash includes opening float, cash retained from sales and subsequent cash collections. Duplicate request keys return the original receipt after rechecking authorization, including after shift close. A different normalized command under the same key conflicts.

### Buying and opening balances

An order fixes stock-unit quantity and six-decimal unit cost. Receiving compares ordered quantity with unreversed receipts under the business lock. The receipt value uses the change in rounded cumulative merchandise cost, so splitting a delivery preserves its total. Same-supplier freight is apportioned by cumulative value in variant order. A zero-value receipt is valid for free stock, and cannot carry freight without a positive merchandise base.

Opening stock debits Stock and credits Opening equity. Receiving debits Stock and credits Payables. Supplier payments debit Payables and credit Cash or Bank. Opening supplier and customer dues use Payables and Receivables against Opening equity. A customer limit of zero allows no outstanding credit. The current credit check includes all business branches. A compensating posting swaps the original accounts and negates its movements. Reverse active payments before reversing their receipt. A stock reversal requires its movements to be the latest on the affected balances. Dates may not precede their source or later stock movements. Each positive journal transfer represents one debit and one equal credit.

Catalogue identifiers retain leading zeros and normalize letters to uppercase. Variable variants must share their first variant's attribute axes and have distinct combinations. Combo quantities must be positive, with each eligible constituent SKU listed once. Date-limited prices include the start date and exclude the end date. Resolve eligible prices by branch specificity, group specificity, largest qualifying quantity and most recent start, then row ID. Catalogue cost is private reference data. Inventory valuation begins with posted movements in Phase 04.
## Common posting contract
Command includes actor, verified business/branch, operation, idempotency key, document revision and business date. Persist a unique command record with normalized payload hash. Recheck access before returning a previous result. Replay of an identical authorized request returns the same document. A changed payload under the same key conflicts. One atomic commit writes document, source-linked stock movement, payment/allocation, balanced journal, audit and durable outbox. Crash before commit leaves no posting; retry after commit retrieves the result.

All writers lock in one global order: tenant quota or period control when needed, document/sequence, contact credit, register shift, warehouse/variant balance, lot/serial, then payment accounts. Sort keys within each class. Create missing balance rows under a unique key with conflict-safe insertion before locking. Re-read stock, eligibility, period and credit after locking. Retry a deadlock or serialization failure outside the transaction with bounded attempts and the original key. Keep network calls outside locks.

## Interface for future posting services
The sale/purchase posting entry point will accept a tenant context, source ID and expected revision, business date, operation key and validated command lines. Monetary input is a decimal string and each quantity includes its unit. The posted result returns stable document, journal and movement references, applied tender, residual due and currency. A replay returns those same references. Distinct domain errors cover stale revision, closed period, insufficient stock, credit denial and key reuse with a different payload. API and HTML callers translate the same outcome.

Before enabling the first posting workflow, prove three invariants in one PostgreSQL transaction: (1) signed movement totals rebuild quantity and carrying value per location and variant, (2) debits equal credits for each journal and (3) open-item allocations plus residual due equal the document settlement total. Inject a failure after each write group and verify no partial source, journal, balance or outbox survives. Race two independent transactions on the last unit. These are contracts for P04-001 and P05-002.

## Valuation and tender
Use perpetual weighted average per business/warehouse/variant. Store quantity Q and carrying value V. For a receipt of q at landed cost C, new average is (V+C)/(Q+q). For an issue, carry q times the pre-issue average; a final issue takes the remaining V to avoid residual value. Example: 10 units at 100 plus 5 at 130 yields 15 at 110. Selling 3 relieves 330 and leaves 12 worth 1320. Preserve posted values for replay. Transfers carry source cost through transit into destination average. Services have no stock effect. Explode combos using their posting-time component snapshot. Block insufficient available stock. Draft/held sales reserve nothing in the initial policy. Persist movement provenance and original serial custody.

Use Decimal throughout. Initial BDT rounding is half-up to 0.01, quantity and unit-cost calculations carry at least six fractional places. Allocate header discounts and landed costs proportionally to eligible lines with deterministic residual assignment by line ID. Compute exclusive tax on discounted base; inclusive tax derives base by division by one plus rate. Store rounded line components, sum invoice from these, assign partial-return residuals on the final eligible return. Snapshot rounding/currency settings. Prevent changes of ledger currency after posting without a migration policy.

Debit inventory and recoverable input tax on receipt, credit supplier payable; debit payable and credit tender on settlement. Sale debits tender/receivable, credits revenue and output tax; debit COGS and credit inventory. Partial settlement debits tender and credits receivable. Cash change only applies to cash over-tender. Validate cash shift, total allocated tender and remaining credit capacity. Subledger amounts and GL control entries share source/contact and posting date. Posted documents are immutable, reverse in an authorized open period. Lock period closing against concurrent posting. Trial balance must net to zero, assets equal liabilities plus equity including current earnings. Cash flow uses classified cash movements. Platform subscription collections stay in separate books.

## Corrections and custody
Sale return locks the original line and deducts earlier posted returns from eligible quantity. Restore resellable units at original issue cost; route damaged units to quarantine and recognize impairment according to recoverable value. No available stock for scrapped items. Reverse original discounts/tax proportionally, settle by refund, AR reduction or store-credit liability. Purchase returns use original supplier credit and relieve stock at carrying cost; book valuation differences to a configured variance account. Exchange links a return and a separately priced replacement with net settlement in one atomic workflow. A damaged serial cannot be sold as available.

Transfer draft -> approved -> dispatched -> received. Draft/approved may cancel before dispatch. Dispatch moves value and quantity to transit, receipt moves both to destination. Post-dispatch correction uses an audited compensating movement. Count captures cutoff, freezes or reconciles intervening activity, then posts an approved variance. Shift close compares actual cash with opening float plus signed cash movements, records variance and approves any correction.

## Subscription lifecycle
The live policy evaluates time on each request. Coverage uses a half-open interval. Eligible writes continue through grace. At the grace cutoff, reads and owner exports use independent edition flags. Owners retain the billing and support screens for recovery. Active seats include the owner; deactivation releases a seat. Branch and warehouse totals are per business. The balance check and write share the business row lock. Metered storage is cumulative across terms and usage units reset per term. Future storage and usage producers must call meter inside their own transaction.

An early renewal or plan change takes effect after the last scheduled term. An expired business restarts on verification. One- and multi-month cycles use local calendar months and clamp the day to the last day of a shorter month. A migrated legacy workspace starts its first paid term at verification. An unpaid invoice reserves no service time. Manual proofs must match its amount and currency and have an operator other than the submitter verify the reference. One verified reference can settle one invoice. Collections are reported per currency. Recurring instructions only create invoices; an owner must select a new offer after the scheduled price is retired.

Plan revisions preserve prior contracts. A trial transitions into paid coverage, grace or expiry. Manual verification and verified gateway capture settle an invoice once. Record renewal dates and effective plan changes explicitly. Schedule downgrades at a boundary, retain existing data, block net-new usage exceeding a lower limit. Lock counters for concurrent usage. Apply configured read/export rights after expiry and block disallowed posting. Suspension overrides normal entitlement. A retention process requires explicit policy, authorization and audit. Commercial plan prices and limits come from records.

## UI-10 dashboard

An active business owner may set a nonnegative minimum for an active simple or variable product in a warehouse of the selected branch. Use the stock unit, summing all sizes and colours. Saving the same value again is harmless. A stale edit conflicts with the saved limit. Clearing a limit never changes stock. Without a limit, only previously tracked zero balances alert. With a limit, even a missing balance is zero. Show empty items first, then low stock at or below the limit. Service and combo products have no independent warehouse supply here.

Alerts show current stock and up to 10 stocked batches expired or expiring through local today plus 30 days. Financial cards follow the selected branch and period. Closing balances include earlier entries. Yesterday percentage changes use positive previous values only, with one decimal half-up. Chart periods are 7 or 30 days ending at the selected end. Profit includes income and expenses by journal account, including cost of goods. Ranking uses invoice quantities less quantities returned on posting dates, grouped by product and displayed in each product's own units. Components of a combo do not count again. Comparing quantities across unlike units is not a value comparison.
