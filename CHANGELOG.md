# Changelog

UI-33.39 · Reconciled first-release scope, remaining engineering decisions, independent evidence and proposed release sequence. No runtime change.

UI-33.38 · Added workforce review runner and three regressions for separate commission accrual, revoked first approval and multi-material production through sale.

UI-33.37 · Added tablet task navigation for cashier and returns supervisor and bilingual sidebar authorization coverage.

UI-33.36 · Extended the PostgreSQL finance suite with historical employee sales, supplier movements, aging, inactivity, expiry and loss checks. Added independent accounting worksheet.

UI-33.35 · Added payment proof revocation and expiry regressions, included print authorization in access checks and prepared the independent security worksheet.

UI-33.34 · Added an offline pilot evidence checklist, blank register and candidate matching tests. No runtime changes.

UI-33.33 · Preserve reviewed asset bytes in Windows staging archives. Added offline package inventory checks and bilingual legal publication regression coverage.

UI-33.32 · Added encrypted backup_snapshot for operator-paused writes and read-only recovery_status. Rehearsed both restore formats locally. No live schedule installed.

UI-33.31 · Verify all collected staging assets against Django discovery and exercise altered, missing and unexpected files in isolation. Refreshed local package and capacity measurements. No runtime or schema change.

UI-33.30 · Show the selected receipt paper size and localized label, keep touch controls separate from print and respect the saved screen theme. Added local receipt regression and a Bangla device observation sheet.

UI-33.29 · Preserve public menu keyboard focus across mobile and desktop widths. Added bilingual navigation and role regression tests and an optional overall browser suite timeout.

UI-33.28 · Added PostgreSQL regression coverage for prior-day balances after card settlement, wallet collection, supplier payment and partial refunds. No runtime or schema change.

UI-33.27 · Added a PostgreSQL access review command and eight regression cases for protected exports, cancellation, business switching and audit attribution. No runtime or schema changes.

UI-33.26 · Reconciled commercial blockers and refreshed the local staging rehearsal. Fixed a time-dependent midnight report test by logging in on the simulated clock. No runtime or schema change.

UI-33.25 · Added a disposable local shop launcher with synthetic trial signup, private test inbox and first-sale checks. No application, schema or live business changes.

UI-33.24 · 28 December 2026 · Normalized manual refund references and enforced amount precision at the service boundary. Added [billing lifecycle and concurrent reconciliation tests](docs/UI_33_BILLING_REVIEW.md).

UI-33.23 · 28 December 2026 · Added [encrypted PostgreSQL and media recovery rehearsal](docs/UI_33_ENCRYPTED_RECOVERY.md), invalid bundle tests and runbook checks. No application migration.

UI-33.22 · 28 December 2026 · Extended staging checks and cron rehearsal, repaired historical stock fixtures, added focused upgrade and rollback runner. [Local report](docs/UI_33_HOSTING_REVIEW.md). No deployment.

UI-33.21 · 28 December 2026 · Optimized short PDF cells. Added API revocation and pagination checks, multipage PDF coverage and [local performance results](docs/UI_33_API_REVIEW.md). No database change.

UI-33.20 · 27 December 2026 · Added linked trading-day regression, --finance-review runner and [finance worksheet](docs/UI_33_FINANCE_REVIEW.md). No posting changes.

UI-33.19 · 2026-12-27 · Added recurring expense schedules and decisions, stock thresholds and shop wallet request history to the existing private owner export. Added a bilingual privacy notice and [field documentation](docs/UI_33_OWNER_PORTABILITY.md). No migrations.

UI-33.18 · 2026-12-27 · Added export review runner, concurrent membership revocation and staff restrictions tests, schema regression check and [reviewer pack](docs/UI_33_EXPORT_REVIEW.md). No runtime changes.

UI-33.17 · 2026-12-27 · Hardened manual-only subscription billing when simulations are off. Added PostgreSQL release-scope checks and [first release roadmap](docs/UI_33_RELEASE_ROADMAP.md). No migration.

UI-33-16 · 2026-12-27 · Extend trial setup acceptance through a first cash sale, receipt reload and PostgreSQL reconciliation. Check stale prices and repeated checkout requests. Add a Bangla first-time owner observation sheet. No runtime change.

UI-33-15 · 2026-12-27 · Warn before discarding edited payment and return confirmations on language change. Return focus on cancellation. Added bilingual guard, validation and non-posting regression checks.

UI-33-14 · 2026-12-26 · Separate POS card payments, pending deposits, owner confirmation, bank fees, receipts, portable data and owner-verified card refunds. Apply all three card migrations before restarting.

UI-33-13 · 2026-12-26 · Clarify shop currency and midnight cutoff in setup. Keep POS and correction documents on the date validated by the accounting period check. Keep both exchange documents together at midnight.

UI-33-12 · 2026-12-26 · Prevent ambiguous WooCommerce variable orders from being mapped as simple products. Added local signed order, stock refresh, retry and tenant isolation checks.

UI-33-11 · 2026-12-26 · Added bilingual customer history from CRM profiles and customer ledgers. Filter branch activity by follow-ups, consent, eligible messages and posted transactions. No migrations or posting changes.

UI-33-10 · Platform analytics now includes bilingual monthly retention, loss, reactivation, first payment and unique renewal counts with a historical access warning. No migration.

UI-33-09 · Added setup return links after product creation and opening stock. Guided opening uses the saved warehouse. Added a product creation route for empty inventory, guided team return and first-sale warning.

UI-33-08 · Translated selected POS, stock, refund and payment validation, retained SKU and quantity details and added language switch warnings on edited POS and correction forms.

UI-33-07 · Added English and Bangla configuration indicators for subscription sandbox, account and customer messaging and simulated connectors on Platform Admin → System health.

UI-33-06 · Added classified stock damage and expiry, explicit lot validation, review details and cost breakdowns. No migrations or historical rewrites.

UI-33-05 · Added owner-reviewed shop wallet payments and collections, charge accounting, original-wallet refunds, transfer references, decision history, bilingual POS controls and branch reconciliation. New PostgreSQL migrations accounting.0006 and pos.0005. No live payment integration.

UI-33.4 · Added request and queue correlation, committed audit references, redacted health warnings and clear counts. Added local checks for rollback, worker results, production stderr and health retention windows.

UI-33.3 · Added a synthetic PostgreSQL and private media recovery exercise with whole-fixture digests, payment evidence restrictions, inventory and accounting checks, checkout replay and timing. No production data or schema changes.

UI-33.2 · 2026-12-25 · Fixed maintenance dashboard shortcuts, retained queued shop messages and integration jobs, paused draft scheduling and separated payment callback evidence from payment execution. Added local PostgreSQL checks and operator instructions.

UI-33 · 2026-12-25 · Added bilingual dashboard gross profit with prior-day comparison. Tightened public catalogue ownership filters and preserved exact category labels. Added PostgreSQL and Chrome regression checks and docs/UI_33_PARTIALS.md.

## UI-32.5 · 2026-12-25

Added a disabled-by-default bKash v2 sandbox adapter, callback binding, single execution claim and payment query reconciliation. Native Nagad, hosted verification and production activation remain blocked. [Contract and rollback](docs/UI_32_GATEWAYS.md).

## UI-32.4 · 2026-12-25

Added platform System health and overview warnings. job_health --record saves queue observations. record_recovery records external backup and restore outcomes. Includes subscriptions.0011_platform_health. See [operations guide](docs/UI_32_HEALTH.md).

## UI-32.3 · 2026-12-25

Money now includes owner-managed monthly bills. Schedule drafts, review actual paid amounts, skip a month or stop future generation. Two additive accounting migrations and the schedule_expenses Cron command are required for ongoing use. See [setup](docs/UI_32_RECURRING.md).

## UI-32.2 · 2026-12-25

Sales and purchase VAT report with period estimates, opening balances, original rates, returns and receipt reversals. Preserves the original three API tables. No new migration.

## UI-32 · 2026-12-24

Added receipt line discounts, recoverable input VAT on net merchandise, adjusted stock cost, return allocation and separate VAT report activity. Requires trading.0008_purchase_terms before serving requests.

UI-31 · Added [feature evidence](docs/UI_31_VERIFICATION.md), application route, model and control snapshots and a disposable PostgreSQL verification command. Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed.

UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks.

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration.

UI-28 · Mobile and tablet layout. Drawer through 1100px, reachable close button and compact low-height header. POS uses counter width for layout and keeps Products, Cart and Payment links below the bar. Return fieldsets, keyboard scrolling for import, industry and CMS tables, and touch sizing improved. No business rules, database or permission changes.

UI-27 · Secondary forms and shop language. 23 templates cover returns, exchanges, stock counts, shift differences, industry operations, money, password reset, support, offers, sales leads and website editing. Fixed text and selected validation messages use the current interface language. Browser options retain original codes. No migration, accounting, permission or URL changes. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled.

## UI-26 · Product imagery and warehouse stock

Added private JPEG thumbnails, independent option filters and register stock to POS. Product detail now shows a warehouse-filtered stock matrix with SKU drill-down and a flat view for other products. No schema or posting changes.

## UI-25 · Cashier workflow and navigation

Show variant combinations and remaining dues, direct staff to customer selection, and prevent incomplete or excessive non-cash submissions. Share the website logo and favicon with app and operator layouts. Add one-click language controls, shared theme preferences and a language-change guard for open carts.

## AUTH-01 · Login policy

Staff and platform administrators can choose MFA unless an active business policy requires it. Keep challenges for enrolled accounts. Require reauthentication on staff or superuser status changes. Existing privileged sessions sign in again after upgrade.

## UI-24 · Website identity

Added an original crimson shopping bag S logo and favicon as public defaults with CMS override tests. Recorded outstanding usability and release decisions in docs/REMAINING_WORK.md.

## UI-23 · Self-test preparation

Added a bilingual shoe demo exercise, product-specific accessible descriptions and button names, sold-out feedback and a clearer reset label. Added demo workflow checks for stock, totals and session closure.

## UI-22 · Cross-screen polish

Localized business, branch and warehouse naming. Announce task match counts, avoid opening results while composing text and refresh report tick and legend colors on theme changes. Added browser and PostgreSQL regressions.

## UI-21 · Owner subscription and support

- Grouped plan information, usage, renewal choices, reminders, billing history and private support in a responsive bilingual portal.
- Kept the current unpaid invoice visible independently of history filters. Removed redundant payment actions during verification and localized HTML downloads. No schema or posting changes.

## UI-20 · Guided shop setup

- Added bilingual industry previews, first-sale guidance, clearer location, stock and staff checks and a responsive setup checklist.
- Corrected progress after reopening deferred tasks and retained recoverable form errors. No posting, subscription or schema changes.

## UI-19 · Staff workspace and team access

- Added bilingual task cards based on staff access, role and warehouse guidance, an owner directory and grouped permission choices.
- Added confirmations for role and assignment changes. Existing grants, subscription rules, endpoints and database schema are unchanged.

## UI-18 · Platform Admin

- Added a responsive operations overview with owner and package details, separate payment and support counts, grouped actions and confirmation prompts.
- Updated subscription analytics, bilingual payment review and ticket controls. Added focused operator verification. No database migration.

## UI-17 · Reports and accounting

- Grouped everyday reports and advanced accounting with bilingual guidance, localized summary figures and period labels.
- Added quick dates and retained validated report scope for navigation and export. No schema, posting, billing or permission changes.

## 2026-12-21 · UI-16

Added a bilingual money workspace with posted cash and bank balances, movement filters, guided income, expense and transfer entry, and statement matching instructions. Kept existing posting, reconciliation and export routes. No migration.

## 2026-12-21 · UI-15

Added the bilingual customer and supplier directory, separate outstanding balances, contact and credit editing links, filtered ledger pages and invoice-specific payment navigation. No migration or posting changes.

## 2026-12-21 · UI-14

Updated bilingual product forms and settings, authorized images and per-SKU label selection. Added scoped stock search, low stock, expiry and movement links with existing transfer, adjustment and count workflows. No schema change.

## 2026-12-21 · UI-13

Added bilingual purchasing history, supplier and date filters, outstanding bill links, order-based receiving and purchase return navigation. Updated supplier forms, purchase detail and ledger links. Existing posting and database schema retained.

## 2026-12-21 · UI-12

Added scoped bilingual sales history with invoice search, date and customer filters, balance status, pagination, reprint links and selection of the original invoice on return requests. No migration.

## 2026-12-21 · UI-11

Updated bilingual POS product selection, cart quantity controls, split payment guidance, F2/F4 navigation and shift-close confirmation. Added cashier help and Chrome coverage. No schema or payment provider changes.

## 2026-12-21 · UI-10

Added a bilingual branch dashboard with date shortcuts, posted financial trends, outstanding balances, invoices and stock warnings. Owners can save warehouse limits after applying trading.0007_stock_threshold. Existing journal and stock posting remain unchanged.

## Unreleased · UI-09 · 2026-12-21

Grouped permitted shop tasks, refreshed platform navigation, profile and language controls, improved keyboard handling and sticky headings. Added announcement and accounting dialogs, loading placeholders and theme feedback. Preserved existing URLs, form fields and posting services.

## Unreleased · Retail workspace · 2026-12-21

Added role-aware navigation, light-default and dark themes, task search, bilingual guides, onboarding progress and tours. Refreshed authentication, scoped reports and charts, purchasing, POS, catalogue, customer and platform screens. Added local browser layout and data checks and friendly error pages. See [UI acceptance](docs/TESTING_CHECKLIST.md) for limitations. No migrations.

## 2026-12-21 · P22-08-R1 · Unreleased

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap. The pilot remains on hold.

## 2026-12-21 · P22-10 · Unreleased

Assessed all 30 commercial areas, documented the six-sector synthetic rehearsal and added a Bangla pilot record. No real customer acceptance. At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

## 2026-12-21 · P22-09 · Unreleased

Prepared a private staging package, isolated TLS PostgreSQL rehearsal, environment template and read-only Passenger runtime checks. [Staging report](docs/PHASE_22_9_STAGING.md). PostgreSQL regression passed 280 tests in 290.14 s and Chrome passed 25 scenarios. Release gates separately returned 69 passed and 2 failed in 96.59 s. P22-08-R1 remains High P0 under F03 and F05. W005 and W021 remain. No migration drift. The owner requested local verification only. No hosted deployment.

## 2026-12-21 · P22-08 · Unreleased

Reaudited all 13 original findings. Added a metadata-only export inventory and four synthetic acceptance checks to the release gate. Two checks exposed a payment proof and approval note privacy issue in the owner export. PostgreSQL regression passed 280 tests in 615.62 s. Chrome passed 25 scenarios. Separate release gates failed with 69 passed and 2 failed in 206.67 s. No migration drift. W005 and W021 remain. No application or database change. [Readiness decision](docs/PHASE_22_FINAL_REPORT.md) remains NOT READY.

## 2026-12-21 · P22-07 · Unreleased

Fixed the December 9999 target report overflow. Added PostgreSQL tests for competing POS and production requests, duplicate production batches and interrupted payroll postings. [Regression results](docs/PHASE_22_7_REGRESSION.md) cover 280 pytest cases and 25 Chrome checks. No migration or commercial approval.

## 2026-12-21 · P22-06 · Unreleased

Recovered workforce, attendance, sales targets, segments, dual payroll approval and single-warehouse production. Added supplier grouping and reports, scoped export, production enrollment and proxy gates, restricted simulated providers, queue monitoring, request correlation, bilingual POS improvements and control inventory. Orders and invoices retained with fulfillment excluded. See [evidence](docs/PHASE_22_6_EVIDENCE.md).

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error. Twelve findings remain unresolved. No release approval.

## 2026-12-19 · P22-05

Batch POS pricing and taxes. Reduce repeated subscription and filter queries. Move report generation outside the business write lock and reauthorize exports before release. Spool large CSV, XLSX and legacy inventory JSON responses. [Local before and after results](docs/PERFORMANCE_REPORT.md). No migration.

## 2026-12-19 · P22-04

Guard new postings and reversals in PostgreSQL, require complete locked years, reject premature reallocation after reversals and validate bank references. Added [accounting regression and upgrade checks](docs/ACCOUNTING_CONTROLS.md). F07 remains open.

2026-12-19 · P22-03 added [MFA](docs/MFA.md), privileged sign-in enforcement, business policy and one-use recovery. Configure an independent MFA_MASTER_KEY, install PyOTP and apply authentication.0002_mfa before restart.

2026-12-19 · P22-02 added owner-managed warehouse access, one-time legacy grant migration, two-ended transfer authorization and revocation tests. Review [upgrade instructions](docs/UPGRADE_GUIDE.md) before changing versions.

2026-12-19 · P22-01 mapped all 13 remaining Phase 21 findings to acceptance criteria and proposed remediation order. Documentation only.

2026-12-19 · P21-R01 verified the Phase 21 snapshot and local migration state after restarting the stopped demo PostgreSQL cluster. Recorded regression evidence and outstanding warehouse access work. No application, migration or release change.

2026-12-14 · P21-01 prepared 1.0.0-rc.3 internal evaluation documents, operating manuals, release assessment and outstanding issue list. No code, schema, authorization or deployment changes.

2026-12-14 · P20-01 added the controlled pilot plan, Bengali user guides, daily reconciliation, support and incident procedures, blank forms and a findings register. No real pilot started.

2026-12-14 · P18-01 added restricted production log output, PostgreSQL branch/date index, grouped financial summaries, optional inventory API pagination, reset and concurrency regressions, and a local workload runner. Commercial approval remains blocked.

2026-12-13 · P17-01 added repeatable six-business financial and access tests, optional browser screenshots and a simulation report. No production schema changes.

P16-07 · Label estimated churn and explain missing suspension history.

P16-06 · Separate POS receipt permission and distinguish invoicing from delivery.

P16-05 · Owner-approved customer group pricing through POS and returns.

P16-04 · Meter one unit per successful new POS sale across branches per coverage term.

P16-03 · Bound ledger API pages and recheck access after nonblocking report reads.

P16-02 · Independent immutable approval for closed shift variances.

P16-01 · Private responses use no-store by default.

## Phase 15 · Independent audit · 2026-12-13

Added catalogue and SRS findings, remediation acceptance criteria, bilingual navigation checks, a purchase-to-sale reconciliation and ledger response measurements. No production changes.

## Unreleased · Phase 14.10 · 2026-12-13

Added bilingual website discovery and default noindex responses, required production public trial verification, stabilized signed opt-out links across retries and expanded isolated release checks. No migration. Hosted and commercial acceptance remain blocked.

## Unreleased · Phase 14.9 · 2026-12-13

Added private ticket screenshots, category and priority filters, localized CMS help search and platform subscription analytics. Operators can record externally confirmed refunds. Apply subscriptions.0010_support_center before serving traffic. See docs/SUPPORT_ANALYTICS.md.

## Unreleased · Phase 14.8 · 2026-12-13

Added expiring demo shops for six industries, simulated stock and sales, guided demo requests, contact and enterprise inquiries, operator follow-ups, opt-in referral and campaign attribution and verified trial conversion counts. Apply signup.0002_demo_and_acquisition and schedule expire_demos.

## Unreleased · Phase 14.7 · 2026-12-13

Added owner term details, capability-based plan comparison, scheduled renewal safeguards, paginated billing history, future billing information, cancellation requests and configurable expiry notices. Apply subscriptions.0009_owner_portal and schedule send_subscription_reminders.

## Unreleased · Phase 14.6 · 2026-12-13

Added isolated subscription sandbox attempts, SSLCommerz and aamarPay request and lookup adapters, signed notifications, deduplication, operator review and a bounded reconciliation command. Local bKash and Nagad test doubles only. Requires subscriptions.0008_sandbox_reconciliation. Hosted verification and live payments remain unavailable.

## Unreleased · Phase 14.5 · 2026-12-13

Added configurable first-paid setup fees, invoice snapshots, bank and mobile instructions, protected payment evidence, operator statement review and downloadable HTML invoices and receipts. Fixed JPEG handling in the shared image validator. Apply subscriptions.0007_manual_checkout and configure the payment channels.

## Unreleased · Phase 14.4 · 2026-12-13

Added bilingual owner setup with saved progress, optional revisits, industry presets shared with signup, scoped location reuse and configurable default POS tax. Requires onboarding.0001_initial before serving requests.

## Unreleased · Phase 14.3 recovery · 2026-12-13

Recovered public pricing approvals, email and optional phone verification, atomic trial creation and signup cleanup. Apply signup.0001_initial. Existing internal prices stay private until separately listed. See docs/SIGNUP.md for instructions and docs/KNOWN_ISSUES.md for operating limits.

## Unreleased · Phase 14.2 · 2026-12-12

Added a platform-only bilingual website editor with private drafts, publication and withdrawal, version protection, audit events, editable branding, PNG/JPEG normalization, product guides, ordered FAQ and navigation, contact and social links, categories, blog articles, metadata and legal review controls. Apply website.0001_initial. Built-in legal templates now stay private until approved and published. No new dependency.

## Unreleased · Phase 14.1 · 2026-12-12

Added individual bilingual guides for point of sale, inventory and accounting. Each industry page links to relevant guides. Fixed initial trial eligibility for future or withdrawn editions while preserving existing coverage. No schema or dependency change.

Added a bilingual responsive public site and six industry guides. Update workspace bookmarks to /app/. Operator URLs remain under /platform/. Existing authentication and business module paths continue to work. Added Bootstrap grid and HTMX static assets with notices. No database migration. See K-028 for public launch limits.

## 1.0.0-rc.2 · commercial audit revision · 2026-12-12

Revalidate integration grants and connection status, enforce the destination branch on publication, reject provider/operation mismatches and serialize operator writes with business permission changes. Added authorization regression cases. No schema or dependency change. See docs/RELEASE_CHECKLIST.md for release conditions.

## 1.0.0-rc.1 · 2026-12-12

First staging source candidate for the accumulated work below. Added Passenger startup, stricter production configuration, private and static storage separation, deployment and onboarding instructions, recovery procedures and a local rollback exercise. This candidate has no new database migration. Review docs/RELEASE_CHECKLIST.md before any release decision.

## Unreleased · Phase 12

Excluded expired stock from simulated WooCommerce availability. Batched inventory queries and prefetched integration job connections. Aligned POS barcode search with the tenant's case-insensitive index. Tightened spreadsheet archive checks and signed webhook field validation. Added access regression tests and a repeatable PostgreSQL restore and query profiling drill.

## Unreleased · Phase 11

Added opt-in business profiles, per-variant batch/serial/IMEI traceability, expiry reporting, sale-linked warranty cases and repair history. Added restaurant tables, kitchen tickets and modifiers with atomic POS settlement. Integrated identifier validation with receiving, checkout, transfers, adjustments, counts, returns and reversals.

## Unreleased · Phase 10

Added a branch integration workspace, durable jobs, local WooCommerce product/variation/stock publication and signed order intake, customer and order mappings, simulated payment reconciliation and shipment tracking. Operators can compare provider edits, accept a reviewed baseline, retry jobs and disable connections. See docs/INTEGRATIONS.md for provider status.

## Unreleased · Phase 09

Added branch-scoped CRM, customer groups, consent history, follow-ups and membership. Added promotion pricing, immutable points and gift-card entries, store credit conversion and employee commissions with linked return offsets. Added versioned consent checks for scheduled messages, opt-out links, local email/SMS adapters and a public QR catalogue with explicit field and item selection.

## Unreleased · Phase 08

Added dated branch dashboards, sales and purchase charts, stock-by-item reports, pagination, authorized full-result CSV/XLSX/PDF downloads and print views. Product template validation now supports atomic apply, replay and import history. Added English/Bengali reporting controls, responsive tables, keyboard access and a persisted theme preference.

## Unreleased · Phase 07

Added tenant chart maintenance, fiscal years and period locks, accounting vouchers, payment allocations, reversals and bank statement matching. Added dated ledgers, trial balance, income statement, balance sheet, cash flow, output tax, inventory and AR/AP reconciliation. Purchase, checkout and return services share the fiscal lock and open-item rules. Historical journals keep their original IDs.

## Unreleased · Phase 06

Added linked returns and credit notes, drawer refunds, customer/supplier credit redemption, net-settled exchanges and purchase return variance posting. Added stock control requests with independent approval, transit balances, receipt and recall, signed physical count sheets and stock adjustments. Recovered the interrupted implementation and updated the PostgreSQL receipt guard for credit tender.

## Unreleased · Phase 05

Added the branch POS, barcode and variant search, discounts, product tax, holds, quotations and sales orders. Atomic checkout posts weighted-average stock issues, revenue, output tax, tenders, customer due and cost of goods sold. Added cashier register shifts, credit collections, invoice history and 58 mm, 80 mm and A4 browser receipts. Added PostgreSQL race, rollback and upgrade checks and a Chrome scanner-to-receipt workflow.

## Unreleased · Phase 04

Added contacts, business-wide credit limits, opening stock and contact balances, purchase orders, partial goods receipts, landed cost, supplier dues and partial payments. Posting updates inventory, control accounts, audit and a durable event in one transaction. Added compensating reversals, branch ledgers, weighted-average stock values and PostgreSQL race tests. Development and Chrome acceptance now use PostgreSQL.

## Unreleased · Phase 03

Added tenant product catalogues, variants, combo composition, unit conversions, private images, price groups and branch/quantity pricing. Added product APIs, searchable lists, printable Code 128/QR labels and validated CSV/XLSX previews. Verified PostgreSQL uniqueness under concurrent creation, scoped permissions and browser print output.
## Unreleased · Phase 02
Added the platform portal, versioned packages, configurable trials and limits, dated coverage, tenant entitlement checks, subscription invoices, manual verification and opt-in scheduled renewals. Added owner support, scoped grants, notices, branding, maintenance and workspace export policies. Recovered the interrupted changes and verified the Phase 01 upgrade path.

## Unreleased · Phase 01
Added email accounts, password setup/reset, browser and session API login, business workspaces, scoped branch/warehouse management, per-business roles, membership revocation, access auditing and PostgreSQL isolation constraints. Added development/production settings, local PostgreSQL acceptance runner and tenant regression tests.

## Unreleased · 2026-12-05
Established the repository, local virtual environment, requirements baseline, design contracts, phase gates and engineering handover. Selected PostgreSQL for production and integration testing. This baseline contains no application release.
