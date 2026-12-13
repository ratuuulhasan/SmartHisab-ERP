# Business simulation and acceptance report

13 December 2026 · P17-01 · Base commit 1c0609d · PostgreSQL · BDT

## Decision

The six synthetic operating cycles matched the expected financial and inventory results. Commercial release remains **NOT READY**. This exercise covers the specific workflows and fixtures below. The outstanding gates in [the remediation register](FINAL_FIX_TASKS.md) still apply.

## Isolation and method

The simulation runner starts a password-protected PostgreSQL cluster in a temporary directory on loopback and chooses a free port. Pytest creates a dedicated test database inside that cluster. The six businesses coexist so that their IDs can be tested against one another. No customer, local demo or production database receives simulation rows. Chrome runs with a separate disposable cluster, browser profile and file mailbox. The harness shuts down its clusters after execution.

The financial test uses Django's HTTP client for signup, email code confirmation, onboarding, customer and supplier forms, catalogue and access checks. It invokes application services for employee grants, posting, independent approval, close, renewal and reports. The fixture creates synthetic credentials, attribute choices, the subscription offer and wholesale rule. No live email, customer payment or bank settlement occurs.

## Results by business

Each cell with a slash gives **expected / actual**. Values are consolidated across both branches within one business. Tax is output tax after returns. Assets also equal liabilities plus equity.

|Business|Units|Stock value|Net sales|Tax|Profit|Assets|Journals|Debit/credit pairs|
|---|---|---|---|---|---|---|---:|---:|
|Shoe store|15 / 15|75 / 75|58 / 58|5.80 / 5.80|22 / 22|187.80 / 187.80|17|36|
|Clothing store|15 / 15|75 / 75|58 / 58|5.80 / 5.80|22 / 22|187.80 / 187.80|17|36|
|Super shop|16 / 16|80 / 80|68 / 68|6.80 / 6.80|27 / 27|203.80 / 203.80|19|41|
|Cosmetics store|16 / 16|80 / 80|68 / 68|6.80 / 6.80|27 / 27|203.80 / 203.80|19|41|
|Electronics store|15 / 15|75 / 75|78 / 78|7.80 / 7.80|32 / 32|209.80 / 209.80|21|46|
|Wholesale business|15 / 15|75 / 75|58 / 58|5.80 / 5.80|22 / 22|187.80 / 187.80|17|36|

All 110 posted journals contained positive transfers between distinct accounts in the correct business. All 236 pairs balanced. The schema stores one amount for each debit/credit pair, so balance alone is a weak check. The test also reconstructs the entire nonzero account vector independently, checks document event counts, compares open items with control accounts, and accumulates every stock movement by SKU and warehouse. Purchase orders have no journal until receipt. Every movement sequence stayed nonnegative. No unexpected stock or account balance remained.

## Independent calculation

The expected amounts come from the fixed input quantities, prices and cash movements in the test. No application calculation helper supplies an expected result. The 10% exclusive tax rate is an illustrative fixture.

1. Start with 100 bank capital and 10 A at 4 plus 4 B at 5. Receive 10 A at 6 on a supplier order. Weighted A cost becomes (40 + 60) / 20 = 5. Supplier due goes from 60 to 40 after the first bank payment of 20.
2. Sell three A at 10 less 3 discount for 29.70 including tax. Wholesale uses a minimum of three, the assigned branch price of 9.50 and a further discount of 1.50. Refund one A at its original discounted 9 plus 0.90 tax.
3. Sell two A on credit for 22. Collect 12, leaving 10 receivable. Sell two A for 22 split into 10 cash and 12 bank. Exchange one for one B worth 11 using the linked return and replacement. Net sales are 18 + 20 + 20 = 58. Cost of the six retained units is 30.
4. Return two purchased A for 12, remove stock worth 10 and credit purchase variance 2. Pay the remaining 28. Supplier due ends at zero. Bank closes at 100 − 20 − 28 + 12 = 64.
5. Dispatch two A to the other branch. Check that the destination has no balance before receipt. Receive 10 of stock value there and record a one-unit loss at the original branch. Main stock is 10 A and 3 B. The other branch has 2 A. In-transit and return clearing accounts finish at zero.
6. Rent of 3 is a company cash expense outside the cashier shift. The base drawer closes at 29.70 − 9.90 + 10 + 12 = 41.80 with zero variance. Cash ledger closes at 38.80. Profit is 58 − 30 + 2 − 5 − 3 = 22. Assets are 38.80 + 64 + 10 + 75 = 187.80, matching opening equity 160 plus profit 22 and tax payable 5.80.

## Industry-specific observations

- Footwear and apparel use two-axis variants, black and red with sizes 42 and 40 or L and M. The exchange moves inventory between the two variants. The other four stores use two pack options.
- Super shop and cosmetics each open two more units at 5 in separate dated batches. Selecting the expired batch fails and the valid batch sells for 11. The expired unit remains on hand at 5 pending disposal. Physical stock therefore includes one unsellable unit in each store. Closing drawer and cash ledger are 52.80 and 49.80.
- Electronics adds one serialized unit and one IMEI unit at 5 each and sells both for 11 each. Trace identities match. A warranty claim on the IMEI sale goes through assessment, repair, ready and closed. Drawer and cash ledger are 63.80 and 60.80.
- Wholesale uses owner-approved group pricing at the three-unit threshold. The two-unit credit and split sales use the regular retail rate.

## Identity, subscription and access

Each owner registered with a unique synthetic phone and email, confirmed a mailbox code and obtained a nine-day trial. The wizard reused the provisioned branch, warehouse and register. It saved currency, timezone and tax, confirmed payment accounts and skipped optional product, stock and employee steps. Actual product, stock and staffing operations followed separately. Each owner created a second branch and warehouse, a reviewer and a cashier restricted to the original branch. The reviewer approved stock corrections and returns independently.

Each business issued two monthly subscription invoices at 100 each and submitted manual references. At the previous term boundary pending payment left the account in grace. An independent platform operator verified each payment. Both paid coverage intervals started exactly when the prior term ended. The test observed grace at expiry and denied a new shift at the two-day expiry cutoff under a controlled clock. Subscription payments left the merchant ledger unchanged.

All six cashiers opened their own receipt (200). The 30 ordered cross-business substitutions into valid local receipt URLs returned 404. Foreign business and unauthorized branch URLs for POS lookup and receipt returned 403. Business and branch switch attempts were rejected. Each owner also tried an order with the wrong branch warehouse and a foreign warehouse, both rejected. Receipt of a transfer at the dispatching branch was denied.

## Browser evidence

23 Chrome workflows passed. Coverage includes mobile pricing, email verification, onboarding and resume, bilingual navigation, login, branch selection, renewal, sandbox and manual payments, barcode and QR decoding, purchase receiving, POS hold/resume, split tender, PDF sizes, cash close, return approval, financial reports, support, CMS, CRM, restaurant setup and platform sales. This is a separate representative browser shop. The six detailed financial cycles above run via HTTP and services. The screenshot values belong to the browser shop.

![Browser shop split payment receipt with change](simulation-receipt.png)

![Browser shop summary and chart](simulation-dashboard.png)

## Discrepancies and remaining risks

- No financial, inventory, tenant or branch discrepancy was observed within these assertions. No application defect required a runtime change or migration.
- An initial test setup tried to change the limits on a published plan. The database correctly rejected it. The fixture now creates a new two-branch edition. An intermediate smoke run reached an unfinished audit helper. After completing the helper, the first cycle passed in 40.26 seconds. The expanded cycle with all 30 receipt substitutions, warehouse rejections, wholesale discount and expiry enforcement passed in 50.49 seconds. It is one pytest scenario spanning six businesses.
- Branch restrictions here do not establish per-warehouse rights within a branch. Live provider settlement, physical printing, full recovery of private media, production load, hosted controls and independent accounting review remain open. The simulation uses one currency, one tax mode and one date, with no claim of statutory compliance. See [existing blockers](FINAL_FIX_TASKS.md).

## Reproduction

Use the activated development environment with local PostgreSQL tools on PATH. From PowerShell in the repository root run the following commands. Setting SIMULATION_SCREENSHOTS replaces the two synthetic PNGs on a browser run.

```powershell
python scripts/check_postgres.py --simulation
$env:CHROME_BIN = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
$env:SIMULATION_SCREENSHOTS = '1'
python scripts/check_browser.py
python scripts/check_postgres.py --audit --rollback
```

Full audit result on 13 December 2026 · 219 passed in 183.98 seconds, including the six-store case. No migration drift. Local Passenger, HTTPS redirect, static checks and eight cron commands on the restored database passed. Prior Phase 12 code read the restored invoice and inventory. HSTS warnings W005 and W021 remain subject to deployment-domain review.
