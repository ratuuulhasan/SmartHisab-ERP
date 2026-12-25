# UI capability register

UI-32.5 · F.3 partially implemented. Native bKash v2 sandbox adapter with mock transport tests. Nagad remains a normalized test double. No provider verification or live activation. [Known limits](UI_32_GATEWAYS.md).

UI-32-04 · 08.3 Existing and working locally for aggregate HTTP errors, monitored job queues, recovery observations and operator warnings. Hosting, independent uptime and offsite verification pending. [Evidence](UI_32_HEALTH.md).

UI-32-03 · 26.3 monthly expense scheduling implemented for owner-only approval and recording paid expenses. No external transfers or automatic payments. [Guide and evidence](UI_32_RECURRING.md).

UI-32 delta · 17.3 Existing and working locally for purchase receipt discount and VAT. 29.3 Existing and working locally for VAT grouped by recorded rate, returns, reversals and control totals. Statutory returns are outside this scope. [Evidence](UI_32_PURCHASES.md).

[UI-31 feature verification](UI_31_VERIFICATION.md) · 150 checks across 40 modules and 10 site/portal areas. 113 verified locally, 20 partial, 5 missing, 8 unverified, 4 excluded by scope. Local preview http://127.0.0.1:8013/. Use the [per-check CSV](UI_31_FEATURES.csv) for current scope. Prior labels are historical.

UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. Read [UI-30 review](UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration. Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.

UI-28 · Responsive shop and platform shell, compact counter navigation and scrollable secondary tables. Chrome viewport emulation does not verify physical Android or iOS keyboards, older browsers, handheld scanners or real staff acceptance. No release approval.

UI-27 · Secondary interface localization verified for selected workflows. Merchant names, authored content, identifiers and references stay as entered. Unmapped validation messages, some operation headings and dynamic statuses can still appear in English. Native password hints and real-device readability need human review. Local evidence does not approve a commercial release.

UI-26 · Product photos use the first current product image for each variant. POS supports independent attribute filters, matching SKU and register on-hand quantity where authorized. Catalogue supports a two-axis view with permitted warehouse filtering and a SKU fallback for other shapes. Stock is a read-time snapshot.

UI-25 · Improved. POS filters the current authorized lookup (maximum 40 results) by displayed combinations, with the SKU still visible. Incomplete payment requires an authorized cashier and customer. Website, app, login and operator use the same published logo and icon slots per language with the bundled bag S fallback. Shop receipts retain merchant identity. Paper layouts remain light.

UI-22 · Existing and improved. Business, branch and warehouse naming now distinguish creation from renaming in both languages. Search reports match counts and ignores Enter during composition. Report chart labels track theme changes. Real keyboard and screen reader trials pending.

Status describes scope of the interface. Working denotes existing automated evidence for core paths only.

|Scope|Classification|Boundary|
|---|---|---|
|Login, MFA, language switch, owner and branch choice, membership and location enforcement|Existing and working|Keep guarded POSTs and server grants|
|Website, CMS, verification, pricing, demo, help|Existing and working|Separate public base. UI-23 sample sales, reset and end are isolated from tenant POS. Human acceptance pending.|
|Products, variants, units, attributes, labels, imports, opening stock|Existing but needs improvement|Catalogue filter and authorized links|
|Sales, holds, cash shifts, credit, split tender, receipt, customer payment|Existing but needs improvement|Retain supported payment inputs and idempotency|
|Purchases, contacts, dues, stock, payments, returns, transfers, adjustments, exchanges|Existing but needs improvement|Scoped trade and corrections workflows|
|Journal, fiscal controls, reconciliation, statements, VAT, export|Existing but needs improvement|Full scope for financial actions, server format guards|
|Dashboard, trends, comparison and alerts|Existing and working|Local UI-10 checks cover scoped journals, stock, expiry and returns. Device acceptance pending.|
|Twelve step setup and business-specific defaults, shoe sizes, colour, batches, serials, warranty, restaurant, payroll and production|Partially implemented|Only enabled server templates and modules. No live test sale on setup|
|CRM, loyalty, campaigns, commission, catalogue, integrations|Partially implemented|Provider and hardware verification separate|
|Platform billing, trials, limits, changes, payments, support, announcements, audit and analytics|Existing but needs improvement|Separate merchant books and platform collections|
|Global record search, additional KPI feeds, automatic backups UI, privileged support impersonation, new tenders, new industry presets|Missing and requires backend development|Review permission, retention and data contracts first|
|Offline sync, guided AI, voice, reorder suggestions, digital receipts, richer variant matrix, video|Future enhancement|Separate approvals and acceptance tests|

## Redesign evidence and exclusions

- UI-21 · Owner subscription overview, plan changes, invoice filters, manual payment states, usage, reminders, private support and localized HTML downloads reuse existing billing services.

- UI-20 · Owner setup shows bilingual examples for all 14 existing business types, plan-aware industry previews, saved and deferred progress, stock and staff evidence guidance and a non-posting first-sale walkthrough.

- UI-19 · Staff home reflects granted tasks. Owner team directory and grouped permission forms reuse existing roles and memberships. Cashier, manager and accountant are configurable job descriptions, never trusted security roles.

- UI-18 improves platform oversight, business search, terms, payment review, plans, support and analytics. Directory status shows business access. The latest started term can be historical. See the business details for effective subscription policy. No business creation timestamp exists in the Business model.

- UI-17 existing reporting improved. Sales and purchases share one daily breakdown. Profit, stock, dues, VAT and cash are primary links. Advanced includes trial balance, balance sheet, ledger and controls. CSV, Excel, PDF and print use the existing grant and server checks.

UI-16 · Locally verified money workspace for cash and bank, filtered transaction history, expense and income entry, transfers and manual bank matching. No automated bank feeds or real transfers.

UI-15 · Locally verified scoped people directory, separate customer and supplier balances, contact creation and credit editing, filtered ledger and authorized payment navigation. Physical operator acceptance pending.

UI-14 · Local coverage of product setup, variation and label paths, warehouse stock, stock history, product limits and trace expiry. Uses existing corrections forms for transfers, counts and adjustments. Physical print acceptance remains pending.

UI-13 · Locally verified purchase history, partial receipts with freight, supplier payments and remaining dues, supplier ledger navigation and purchase return selection. External invoice capture remains outside this UI.

UI-12 · Sales list locally verified for owner and cashier scopes, date and payment filters, snapshot invoice amount, current outstanding, return requests and existing individual print/PDF controls. No standalone bulk sales export.

UI-11 · POS controls use existing lookup, draft, quote, payment and receipt paths. UI-26 adds product photography. Individual mobile payment methods still require a separate tender contract.

- **Existing and working** in local tests — dashboard API sales, purchases, non-product expenses, net profit, previous-day values, customer and supplier balances, closing stock, posted Cash when present, activity and chart periods. Cash is the ledger balance through today, never a physical drawer count. No substitution when unavailable. Authorized overview requests use the existing report URL and v1 report prefix. UI-10 consolidates the overview response. Refresh after concurrent posting.
- **Existing but needs improvement** — responsive sidebar, search of permitted destinations, business and branch switching, status announcements, owner billing, setup links, admin work queues, auth and POS. Existing legacy forms, error messages, secondary tables and operator text still have English copy. There is no guarantee of complete translation or one-click completion for every task.
- **Partially implemented** — guide and tours, field examples, everyday accounting names, high-impact confirmation, inventory and report table controls. Mobile uses a drawer. Tables sort and search only displayed rows. Built-in report exports keep their own server filters and permissions. No new export permissions. Advanced is a disclosure per page. Platform health still needs a separate source.
- **Missing and requires backend development** — verified all-record search, fine-grained mobile wallet reconciliation, and additional business presets requested outside onboarding. See [contracts](IMPLEMENTATION_PLAN.md).
- **Future enhancement** — voice, offline and AI need separate safety reviews. No operational simulation in merchant accounts.
