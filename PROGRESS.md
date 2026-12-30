# SmartHisab ERP · UI-09 · 2026-12-21

Base f633076. Only the premium shared design system is authorized. Business logic, routes, permissions and PostgreSQL schema remain unchanged.

- Implemented locally — grouped authorized destinations, responsive navigation, profile and language menus, announcement dialog, financial confirmation, dashboard skeleton, theme feedback and shared controls.
- Existing audit finished during implementation. PostgreSQL 280 passed in 277.83 s, migration drift absent, rollback and restore checks passed. Deployment warnings W005 and W021 remain. No repeat audit required.
- 86 HTML templates compiled, restricted navigation, foreign user rejection, anonymous guards, owner GETs in both languages and six error renders passed.
- Browser regression initially stopped at scripts/browser_smoke.mjs line 163. Restored the root CSS fallback #b51030 and preserved configurable branding. Next verify Chrome including narrow drawer, profile, Escape, notification and dark theme.

- Preview refreshed on the idle 127.0.0.1:8000 listener. Root 200, private panels redirected guests to login and warehouse API returned 403. Port 8001 had two connections and stayed untouched. Reviewed synthetic business home at 390 and 1366 px. Added a focused accounting modal cancellation test for the next browser run.

- Chrome synthetic preview passed 28 scenarios after the branding fix. All 20 content width assertions covered English and Bangla home, POS, report and operator at 320, 390, 768 and 1366 px. Inspected dark operator mobile. Last browser run includes the additional archive cancellation assertion.

## Final local result

UI-09 shared component work passed the final scripts/check_browser.py run with 29 Chrome PASS messages, including archive cancellation preserving selection, theme feedback and drawer focus. The browser width checks cover 20 combinations. Node syntax checks and Git whitespace checks passed. 83 Markdown files checked for local link targets. No migrations, release approval or deployment. UI-09A remains unverified for real operators, assistive technology, remaining secondary form translations and physical budget phones. No later feature phase started. Retain Phase 22 release holds.

## UI-10 · Business dashboard · 21 December 2026 · locally verified

Base 984ed2d. The owner chose persisted product and warehouse thresholds, a 30-day expiry horizon and quantity ranking net of returns. Add an empty trading.StockThreshold table with tenant-bound PostgreSQL keys, unique warehouse/product and nonnegative Decimal. Sum all variants per product per warehouse. No backfill or default warning limit. Active owner edits through locked, entitled, CSRF-protected service with audit event. Only full branch books readers see the private dashboard and secondary sections require their module grants. Recheck scope after snapshot. Existing posting and report contracts stay intact.

Acceptance requires real daily journal figures matching reports, safe comparisons including zero bases, real posted receipts and activity, bounded queries, custom dates, actual threshold persistence, expiry stock, returns, branch and tenant denial, bilingual narrow Chrome checks, migration and targeted PostgreSQL tests.

- UI-10 first isolated suite had 25 passes and one fixture failure. A second size reused the empty combination key. Assigned its own combination and preserved the database constraint. Dashboard now renders date controls, posted daily profit, actionable stock and expiry, invoice and activity lists. Rechecking the focused suite and Chrome.

- Corrected fixture. Targeted PostgreSQL run passed 26 tests in 64.41 s. Added positive customer and supplier control balances and cancellation tests. Applied only trading.0007_stock_threshold on the verified local demo. No migration drift or pending migrations, check clean. First Chrome run reached 18 successes then timed out on the populated chart while UI changes were underway. Integrated retest in progress.


UI-10 · Local verification on 21 December 2026. `python scripts/check_postgres.py --overview` passed 30 tests in 60.60 s, including cross-tenant, branch, cancellation, empty stock and prior-day comparison cases. `python scripts/check_browser.py` produced 30 Chrome PASS messages including bilingual dashboard, saved limits, chart and receipt navigation. Checks covered 320, 390, 768 and 1366 px. Django check, migration drift, pending migration and both JS syntax checks passed.

Updated accounting overview, navigation and thresholds, trading schema, dashboard templates and assets, PostgreSQL and Chrome coverage and related contracts. Refreshed only 127.0.0.1:8000. Anonymous app and platform requests land at login and the warehouse API returns 403. No deployment. Physical phones, real operator acceptance and target workload remain open. Stop before UI-11.

## UI-11 · POS workstation · locally verified

Continuing after f2a8c0d with the next key screen in the supplied design brief. Baseline 56 PostgreSQL checks passed in 74.03 s. Scope includes bilingual item search, touch quantity controls, mobile cart navigation, split tender feedback and keyboard access. Keep existing forms, pricing, checkout keys, grants and receipt destinations. No live wallet integration or private image access changes. Verify Chrome scanner, held sale and checkout plus responsive widths.

POS controls and help implemented. Django startup, 87 template compiles, bilingual owner GETs, anonymous and restricted scope checks passed. Node syntax checks clean. Chrome verification in progress.

Post-change PostgreSQL --report-checks passed 56 in 91.07 s. Chrome passed 16 checkpoints then waited for the new close-shift confirmation and timed out after 240 s. Added explicit Chrome cancellation and acceptance handling. Port 8000 has active connections, so the updated loopback preview runs at http://127.0.0.1:8002/app/ with the existing local configuration. Anonymous guards verified.

Final scripts/check_browser.py returned 31 Chrome PASS messages. Verified shift-close cancellation and acceptance, held sale, split tender, 58 mm, 80 mm and A4 PDF dimensions. JS syntax and Django template checks clean. Changes in station, POS labels, CSS, JS, guide, browser test and continuity docs. Physical printer and cashier acceptance pending. UI-12 proposed for sales list and receipts.

## UI-12 · Sales list · locally verified

Base 8c83c6b. Reuse the scoped station via ?sales=1. Add read-only page context for invoice number, date, customer, payment, ordering and pagination. Use existing pos.sell and subscription checks, cashier ownership, warehouse filters, pos.print for invoice access and correct.request plus corrections write entitlement for return navigation. No new grant, model, URL, migration, posting service or bulk export. Verify current balances against outstanding(), receipt sizes and scoped returns, cross-user denial, empty and bilingual mobile states.

UI-12 · `python scripts/check_postgres.py --report-checks` passed 58 tests in 126.06 s. `python scripts/check_browser.py` passed 32 Chrome checkpoints, including the English and Bangla sales list at 320, 390, 768 and 1366 px, filters, reset and selected return invoice. Django check, 88 templates, bilingual scoped GETs and Node syntax passed. No migration or deployment.

Changed POS station context, history selector, navigation, sales and receipt templates, return form preselection, CSS, guide, tests and docs. Individual PDF via existing print only. Volume profiling and physical device checks remain. Local preview http://127.0.0.1:8003/app/ because 8002 was busy. UI-13 proposed for purchases.

## UI-13 · Purchases and suppliers · locally verified

Base eabfc09. Add read-only navigation and paginated history within the scoped trade workspace. Use existing document IDs, grant checks, write entitlements, locations and return eligibility. No external supplier invoice number field, new API, migration or change to posting. Check totals against account_due and test receiving, payments, returns, cancellation, permission boundaries and responsive bilingual navigation.

UI-13 verification so far · 73 PostgreSQL checks passed in 188.42 s, 33 Chrome checkpoints passed including supplier creation, partial receipt, freight, payment and preselected return. Django startup and 90 templates passed. Refreshed verified idle loopback port 8003. Testing reversed payment and cancelled subscription separately.

Focused --purchases rerun passed 3 tests in 20.48 s (two overlapping and one additional reversal and subscription test). Final bilingual help and template checks passed. Changes include trade views and purchase selector, shop navigation, templates, shared CSS, line controls, Chrome and database tests and continuity docs. No migration or live deployment. Preview http://127.0.0.1:8003/app/ → Purchases. External invoice references and physical device acceptance remain outside these checks. Stop before proposed UI-14 stock and product workspace.

## UI-14 · Products and stock · locally verified

Base eb57f8d. Enhance the existing product catalogue, editor, private image and label paths. Add a paginated read-only stock view to the scoped trade workspace. Preserve branch, location, feature and cost permissions, group thresholds by product and warehouse, and scope expiry to authorized positive traced balances through 30 days. No new model, public file path, posting contract or grant. Check bilingual Chrome flows, PostgreSQL and cross-warehouse denial.

UI-14 · Initial PostgreSQL suite passed 45 tests in 58.90 s. Added unconfigured zero balance coverage and localized product fields. 92 template compiles, scoped workspace GETs, Django check and access checks passed. Final PostgreSQL and Chrome checks in progress.

UI-14 · `python scripts/check_postgres.py --inventory-ui` passed 46 tests in 86.83 s. `python scripts/check_browser.py` passed 35 Chrome checkpoints, including bilingual catalogue, narrow product form, SKU label selection, barcode and QR decoding, warehouse search and movement history. Django startup, 92 template compiles, scoped bilingual requests and Node syntax passed.

Updated catalogue presentation, scoped trading selectors, product and inventory templates, navigation, help, CSS and test scripts. Local demo refreshed at http://127.0.0.1:8003/app/. Anonymous app and platform requests reached login and warehouse API returned 403. No migration, live deployment or physical print claim. Stop before proposed UI-15 people and dues.

## UI-15 · People and dues · locally verified

Base 368689b. Add read-only directory and ledger navigation within trade.view, following branch_documents and existing warehouse access. Show receivables and payables separately from business-wide credit. Use existing POS cashier scope, supplier bills and authorized accounting forms. Preserve all posting, credit rules and migrations. Verify multi-role contacts, pagination, date filters, reversals, payments, scope denial and bilingual mobile workflows.

UI-15 · 47 PostgreSQL tests passed in 54.02 s. Coverage includes dual balances, restricted locations, cashier ownership, duplicate payment replay, reversed supplier payment, credit validation, opening dues and cancellation. Chrome workflow in progress. Selected collection links keep the document ID read-only.

UI-15 · `python scripts/check_postgres.py --people-ui` passed 47 tests in 54.02 s. The four directory tests passed again with additional assertions for creation and invoice selection in 20.44 s. `python scripts/check_browser.py` passed 36 Chrome checkpoints including bilingual directory, balance filters, statement and supplier bill navigation. Django startup, 94 template compiles, scoped requests and JS syntax passed.

Updated trading selectors, existing POS and accounting form context, shell navigation, templates, help, shared styles, tests and continuity docs. Refreshed http://127.0.0.1:8003/app/. Anonymous workspace and platform went to login, warehouse API returned 403. No migration, live deployment or pilot approval. Stop before proposed UI-16 money workflows.

## UI-16 · Money · locally verified

Base 4135e01. Extend the existing cash report with a read-only branch workspace behind books.view, accounting entitlement, full warehouse scope and report_snapshot. Keep original reports and exports. Separate posted cash, bank and internal transfers. Guide existing expense, income, transfer and reconciliation forms without new operations, calculations in JS or schema changes. Test balances, filters, reversals, access and bilingual browser navigation.

UI-16 · Initial disposable PostgreSQL --money-ui run passed 46 tests in 47.54 s. Django startup, 96 template compiles, scoped and bilingual GET checks and Node syntax passed. Checking narrow Chrome money views, transfer direction and statement matching.

UI-16 · `python scripts/check_postgres.py --money-ui` passed 46 tests in 47.54 s including balances, reversals, transfer replay, bank reconciliation and access controls. `python scripts/check_browser.py` passed 37 Chrome checkpoints including money filters, Bangla transfer direction and bank matching form. Django startup, 96 template compiles, scoped requests and JS syntax passed.

Changed accounting presentation and money selector, navigation, forms and help, shared styles, verification scripts and continuity docs. Refreshed http://127.0.0.1:8003/app/. Anonymous workspace and platform reached login, warehouse API returned 403. No schema or live deployment changes. Physical cash checks, statement review and operator acceptance remain manual. Stop before proposed UI-17 reports.

## UI-17 · verified locally
Reports and accounting navigation. Use authorized report rows, validated branch/date filters and existing export routes. Check PostgreSQL reconciliation, limited warehouse access, bilingual Chrome and narrow layouts before handover.

UI-17 verification · PostgreSQL --money-ui 47 passed in 43.88s. Django checks and 97 templates passed. First Chrome run stopped at an obsolete ledger h1 assertion. Now checking the ledger URL, plain heading and technical subtitle. Final PostgreSQL rerun passed 47 in 52.18s. Local demo refreshed on 127.0.0.1:8003 with login redirects and warehouse API denial verified.

UI-17 completed locally · All 17 report types rendered on PostgreSQL. 47 tests passed (52.18s) and 38 Chrome checkpoints passed, including help, dates, trial balance, scoped export link and viewport checks at 320, 390, 768 and 1366 px. Django checks, 97 templates and Node syntax checks passed. No migration. Updated report templates, template tags, static styles and scripts, browser smoke, reporting and warehouse tests, and progress documentation. Physical printing and independent accounting approval remain external. Next proposed UI-18 platform administration.

UI-17 recovery · Confirmed 21 staged files, no unstaged edits, clean whitespace check and local /app/ login redirect (302). Resumed at Git publication without repeating completed suites.

## UI-18 · verified locally
Platform dashboard, business access, payment review, support and subscription analytics. Keep operator guards, verified collection sources, private evidence and existing writes. Verify dashboard scope, bilingual layouts and independent payment review on PostgreSQL and Chrome.

UI-18 · 42 PostgreSQL operator tests passed in 106.03s. Django startup, 97 templates, access checks and JavaScript syntax passed. Added Bangla decision option assertions for independent payment review, rerun pending.

UI-18 · Initial Chrome run stopped after MFA when an already-running worker encountered a newly introduced template filter. Removed the filter dependency, keeping the original select widget and translating its display labels in the view. PostgreSQL with the new Bangla assertions passed 42 tests before the change. Final reruns pending. Kept active 8003 connections intact. Refreshed 127.0.0.1:8004 and verified protected redirects and warehouse API 403.

UI-18 verified locally · Platform dashboard, business directory, payment decisions, subscription analytics and ticket navigation. Final disposable PostgreSQL --operator-ui suite passed 42 tests in 137.85s. Chrome passed 39 checkpoints including MFA, Bangla business search, cancellation dismissal, settlement, support and analytics. Tested responsive widths of 320, 390, 768 and 1366 px. Django system check, 97 template compiles and Node syntax checks passed. No migrations or deployment. Use http://127.0.0.1:8004/platform/. Some technical form labels and event names remain in English. UI-19 staff workspace and role navigation proposed only.

## UI-19 · verified locally
Use existing grant and subscription checks for staff tasks, branch and warehouse scope. Improve owner team management and role forms. Keep existing form keys and service validation. Test restricted staff, assignment, revocation, isolation and mobile navigation.

UI-19 checks · Django startup, 100 templates and read-only isolation checks passed. First PostgreSQL run passed 47 with one test error reading a ModelChoiceIteratorValue as an int. Updated the assertion to compare the underlying ID and added a subscription entitlement case. Browser checks in progress.

UI-19 · Chrome passed 41 checkpoints. Second PostgreSQL pass had 48 passes and a setup error because the new test attempted to edit an immutable published edition. Replaced that fixture with a separate limited package and business. No billing protections changed.

UI-19 verified locally · PostgreSQL --staff-ui passed 49 tests in 40.51s with an independent limited plan. Chrome passed 41 checkpoints including owner access forms, location choices, confirmation dismissal and restricted staff navigation at four widths. Django check, 100 templates and JavaScript syntax passed. No migration or deployment. Refreshed http://127.0.0.1:8004/app/ with protected routes verified. Staff device acceptance remains manual. UI-20 guided onboarding and industry setup proposed only.

## UI-20 · verified locally
Reuse the 12-step owner wizard, authorized industry templates, existing evidence checks and versioned writes. Correct progress when revisiting skipped steps, tailor guidance and verify safe first-sale review. Keep the pre-existing requirements-dev.txt edit out of this change.

UI-20 · PostgreSQL --setup-ui passed 25 tests in 66.20s, covering signup, industry, onboarding and the business simulation. Startup, 100 template compiles, scope checks and JavaScript syntax passed. Browser acceptance pending.

UI-20 verified locally · PostgreSQL --setup-ui passed 25 tests in 66.20s including the six-business simulation. Chrome passed 42 checkpoints including dynamic previews, first-sale warning, Bangla summary, pause and revisit counts. Setup previews and summary were checked at 320, 390, 768 and 1366 px. Django startup, 100 templates and Node syntax passed. No migration or deployment. Local UI refreshed at http://127.0.0.1:8004/app/. Anonymous requests to workspace and platform reached login and warehouse API returned 403. UI-21 customer subscription, billing and support experience proposed only.

## UI-21 · verified locally
Owner portal for current and upcoming terms, usage, plan comparison, invoices, payment review status and support. Preserve owner guards, billing calculations, document checks and private evidence. Verify the open invoice independently of filters and pagination. Exclude existing requirements-dev.txt edit.

UI-21 verification · Django startup and 103 templates, restricted navigation, owner GET checks and JavaScript syntax passed. Isolated PostgreSQL and Chrome checks running.

UI-21 · First PostgreSQL run passed 49 of 50. Restored the expected provider-specific sandbox action caption and reran the full portal suite. Local 8004 demo refreshed. Anonymous workspace and operator requests reached login and warehouse API returned 403.

UI-21 · Chrome passed 43 checkpoints. The new owner flow covered plan selection, bilingual rendering, ticket creation, renewal invoice, manual payment and the pending state under the paid filter. Provider-side settlement remains unverified.

UI-21 verified locally · Final disposable PostgreSQL --portal-ui run passed 50 tests in 179.77s. Chrome passed 43 checkpoints, including plan selection, the Bangla portal, payment and filtered history at 320, 390, 768 and 1366 px. Django startup, 103 templates and Node syntax passed. No migration or live deployment. Owner portal available on 127.0.0.1:8004 via the selected business. UI-22 cross-screen accessibility and usability checks proposed only.

## UI-22 · 2026-12-22 · Locally verified
Targeted bilingual form, keyboard, responsive and theme regression checks on the existing UI-21 baseline. Keep scoped POSTs and account permissions unchanged.

UI-22 · PostgreSQL --polish-ui passed 56 tests in 167.34s including the bilingual warehouse form, invalid submission and denial of a changed business. Startup, 103 templates, six error renders, permission checks and Node syntax passed. Chrome verification followed.

UI-22 · Local checks passed on disposable PostgreSQL (56 tests in 167.34s) and Chrome (45 checkpoints). Django startup, 103 templates, six error renders and JavaScript syntax passed. No migration. Physical device and assistive technology acceptance remain open under UI-09A.

Local preview refreshed at http://127.0.0.1:8004/app/. Public home returned 200, anonymous workspace and operator routes reached login, and anonymous warehouse API returned 403. Proposed next step is UI-23 observed shopkeeper testing after approval.

Fixed bilingual name forms, task search announcements and composition handling, and live report chart colors. See docs/TESTING_CHECKLIST.md. User change to requirements-dev.txt excluded.

## UI-23 · Owner self-test first · 2026-12-22
User chose to try the workflow personally. Scope the first round to /demo/ using synthetic shoes. Verify language, keyboard, quantities, totals, stock, reset and end in Chrome and disposable PostgreSQL. No tenant writes, contact or pilot acceptance. Operator evidence is still pending.

UI-23 · Seven PostgreSQL tests passed in 31.81s with --demo-ui. Covered session separation, expiry, sold-out state, rejected excess sale, end and unchanged business/document counts. Demo quantity inputs now reference the item and action labels name the shoe. Chrome and human evidence tracked separately.

UI-23 · Active connections on 8004 left alone. Updated preview on 127.0.0.1:8005/demo/ returned HTTP 200 with shoe-store and start choices. Anonymous workspace and platform redirected to login. Warehouse API returned 403. First Chrome attempt sent incomplete Enter input, corrected the harness to include carriage return.

UI-23 · In progress. Owner selected self-test first. Seven disposable PostgreSQL tests passed in 31.81s and Chrome rerun passed 46 checkpoints including the bilingual shoe demo, quantity guard, keyboard sale, second product, stock, reset and end. Bangla demo overflow checked at 320, 390, 768 and 1366 px. No migration. No observed participant results or release approval.

Next step · Use [the exercise](docs/UI_23_SELF_TEST.md) on http://127.0.0.1:8005/demo/ in a private window. Record voluntary A–E feedback before deciding fixes. Existing 8004 left running. UI-09A staff and physical device checks remain pending.

UI-24 · Public website logo and favicon verified locally. PostgreSQL --brand-ui passed 22 tests in 39.10s. Chrome loaded the mark and referenced the SVG icon in English and Bangla at 320, 390, 768 and 1366 px. Published CMS overrides and withdrawal tested. Preview http://127.0.0.1:8006/ · no migration or deployment. UI-23 owner reports finishing the demo, with no per-step or staff evidence. See [remaining work](docs/REMAINING_WORK.md). UI-25 cashier workflow proposed.

AUTH-01 · Owner selected optional privileged MFA across environments. Password-only sign-in applies without enrollment or active policy. No factor deletion. Added role-change session validation and tests for web, API, staff denial and optional setup. AUTH-01 · Optional MFA for staff and platform administrators verified locally. Active membership policy or an enrolled factor still requires verification. Password-only operator accounts carry higher risk. PostgreSQL --mfa passed 27 tests in 150.66s. Chrome passed 47 checkpoints including direct operator login then voluntary enrollment. No schema change or live deployment. Use http://127.0.0.1:8007/accounts/login/?next=/platform/ for the updated local demo. Older workers retain previous code. Reauthenticate after privilege changes. Review operator protection under F05 before live use.

## UI-25 · Cashier workflow · Locally verified
Owner finished reviewing the admin preview. No cashier acceptance inferred. Prioritize visible variant choices, actionable partial-payment checks and shoe workflow verification. Preserve product lookup scope, posting and journal services. Use disposable PostgreSQL and Chrome.

UI-25 · Additional owner request covers logo consistency, navigation, theme and Bangla/English. Disposable PostgreSQL passed 21 POS, history, simulation and warehouse tests in 87.82s and 22 website/CMS tests in 93.42s. Django checked 106 templates, permissions, six error renders and bilingual owner pages. Chrome verified public and login header widths from 320 to 1366 px. Cashier browser run pending.

UI-25 · Cashier and shared navigation verified locally. Disposable PostgreSQL --cashier-ui passed 21 tests in 87.82s and --brand-ui passed 22 in 93.42s. Chrome passed 49 checkpoints on rerun. A draft test initially set input values without dispatching the input event. Corrected the harness and verified the payment and receipt. Django startup, 106 templates, six error renders, role checks and Node syntax passed. Follow-up login label verified via bilingual Django GETs and a narrow Chrome screenshot. No migration, live deployment or customer acceptance.

Preview http://127.0.0.1:8008/ with /app/ and /platform/. Use the new port because earlier previews keep old code. Refresh templates, workers and static assets together when authorized. UI-26 proposed next for private product images and stock by size and color. UI-09A device and operator evidence remains pending.

## UI-26 · Locally verified
Scope approved for POS thumbnails, variant selection and stock by warehouse. Reuse the existing private normalized image endpoint and product.view with catalogue read, never enable for POS alone. Require trade.view and purchasing read for balances, use current branch assignments and only the cashier's open till warehouse in POS. No grant, migration, pricing or posting changes. Verify separation and stock accuracy before publishing.

UI-26 · Resumed at verification from c66d178 and the existing uncommitted UI-26 changes. First run passed 29 tests and correctly rejected a fixture update to immutable published billing history. A separate limited trial now tests feature gates. Rechecking the interrupted run and local preview. Existing requirements-dev.txt edit remains excluded.

UI-26 · PostgreSQL --variant-ui passed 31 tests in 79.67s using the revised POS-only plan. Local 8009 demo restored without data changes. Django check, 107 template loads and migrate --check passed. Home returned 200, app and platform returned login redirects, warehouse API denied anonymous access (403). Node syntax checks passed. Chrome run pending.

UI-26 · The new Chrome scenario passed private photo loading, the bilingual warehouse matrix, size/color checkout and the stock drop from four to three pairs. The wider run stopped on the subscription reference check immediately after redirect. Made the affected browser polling conditions tolerate an absent body during navigation. Kept all expected values and restarted the suite.

UI-26 · Verified locally. POS displays authorized product photos, independent option filters and register stock. Product detail shows a warehouse-filtered matrix, with a flat SKU view for other combinations. No migration or deployment. Physical phone and live cashier acceptance remain pending.

PostgreSQL --variant-ui passed 31 tests in 79.67s. Chrome rerun passed 50 checkpoints after guarding document readiness in the billing test. Verified 4 to 3 pairs after a size 42 sale, including 1 pair left in the selected SKU. Django check, migrate --check, 107 templates and JS syntax passed. Earlier test fixture attempted to rewrite a published edition. Replaced it with a separate limited trial without changing protection.

Local preview http://127.0.0.1:8009/app/ · Products → Stock by option, or open a POS shift. Repeat with .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN set. Next proposed task UI-27 is secondary Bangla translations and simpler wording.


## UI-27 · In progress
Localize secondary forms and return guidance. Preserve submitted codes, merchant text and financial rules. Verify bilingual return in Chrome and run PostgreSQL regression checks.


UI-27 · Added fixed-copy localization to 23 templates, including return actions, stock identifiers, shift differences, CMS and password reset. Added browser round trip and focused PostgreSQL suite. JS syntax and whitespace checked. Verification pending.


UI-27 · First suite 55 passed, two new rendering tests lacked request context. The brand lookup also needs database access and the return template needs a shop. Added request and PostgreSQL fixtures. First Chrome run stopped at held sale resume after 28 checkpoints. Wait for reload completion before clicking Resume, preserving expected amounts.


UI-27 · Local 8010 startup, check, migrate --check and 107 templates passed. Home 200, anonymous app and platform 302 to login, anonymous warehouse API 403. Second Chrome run passed held sale and bilingual return, then stopped in a report-date assertion during navigation. Wait for populated date before comparing. Intermediate PG run 56 passed, one missing business fixture (already added for next run).


UI-27 · Final PostgreSQL language-ui run passed 57/57 in 134.00s. Disposable cluster stopped. Chrome rerun pending.


UI-27 · Secondary forms and shop language. 23 templates cover returns, exchanges, stock counts, shift differences, industry operations, money, password reset, support, offers, sales leads and website editing. Fixed text and selected validation messages use the current interface language. Browser options retain original codes. No migration, accounting, permission or URL changes. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled.

Merchant names, authored content, identifiers and references stay as entered. Unmapped validation messages, some operation headings and dynamic statuses can still appear in English. Native password hints and real-device readability need human review. Local evidence does not approve a commercial release.

Local http://127.0.0.1:8010/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --language-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-28 mobile and tablet usability review awaits authorization.


Chrome note · ZXing logged a reader miss before the thermal QR decoded and matched the expected value. Physical printer and scanner checks remain separate.


## UI-28 · In progress
Responsive retail and admin shell, POS navigation, tables and forms. UI-27 baseline 431669f. Preserve local requirements-dev.txt. Check scroll targets and drawer on short screens, tablet width and small laptop, in addition to existing bilingual Chrome and PostgreSQL checks.


UI-28 · Added compact drawer through 1100px, sticky menu exit, short-height header, responsive POS using available counter width and fullscreen-specific scrolling, touch-friendly return rows and named table regions. Node syntax checks passed. Added UI-28 Chrome scenarios for drawer focus and navigation target visibility. Browser and PostgreSQL checks underway.


UI-28 · PostgreSQL --variant-ui 31 passed in 91.07s. Preview 8011 system and migration checks clear, 107 templates compiled. Anonymous home 200, business and platform login redirects 302, warehouse API 403.


UI-28 · Mobile and tablet layout. Drawer through 1100px, reachable close button and compact low-height header. POS uses counter width for layout and keeps Products, Cart and Payment links below the bar. Return fieldsets, keyboard scrolling for import, industry and CMS tables, and touch sizing improved. No business rules, database or permission changes. PostgreSQL 31 passed in 91.07s, Chrome 53 checkpoints passed including drawer focus and visible POS anchors. POS sizes 320×568, 740×360, 768×1024, 1024×768 and 1280×720. Startup, migration and 107 template checks passed.

Chrome viewport emulation does not verify physical Android or iOS keyboards, older browsers, handheld scanners or real staff acceptance. No release approval.

Local http://127.0.0.1:8011/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-29 physical device and cashier usability checks await approval.


## UI-29 · In progress
UI-28 baseline 0b49f12. Separate human device evidence from browser checks. POS add() currently focuses search even after touching a product. Exercise touch selection, quantity adjustment and keyboard barcode entry on isolated data. Preserve requirements-dev.txt.


UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration.

Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](docs/UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval. Continue UI-29 with an authorized device and operator, record anonymized observations and retest defects. Loopback preview 8011 serves the updated POS script. Run scripts/check_browser.py and scripts/check_postgres.py --variant-ui via the venv.


## UI-30 · In progress
Baseline 4289ff7. Scanned 107 tracked templates for generic titles, fixed English copy, empty actions and form labels. Prioritize descriptive browser tabs, keyboard task navigation, bilingual instructions and explicit actions. Keep UI-29 operator and hardware evidence separate.


UI-30 · 33 new page title blocks, bilingual task finder keyboard hints and arrow navigation, explicit industry actions and translated integration choices. Added template and restricted option tests and Chrome keyboard and title assertions. Syntax passed. Disposable Chrome and PostgreSQL suites running.


UI-30 · Chrome passed 57 checkpoints including arrow-key navigation, IME-safe Enter, empty results, localized return document title and prior UI-29 cashier flows. UI-30 preview 8012 check and migrate --check clear, 107 templates compiled. Home 200, anonymous app and platform login redirects, warehouse API 403. Selected default palette ratios in docs/UI_30_QUALITY_REVIEW.md.


UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks.

Read [UI-30 review](docs/UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](docs/UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.


## UI-31 · In progress
Baseline 8274388. Reconcile 40 catalogue modules and 10 public/portal areas against current routes, controls and test evidence. Keep historical results distinct, preserve local requirements-dev.txt, never exercise production data. No release approval.

UI-31 · Resumed 24 Dec. No retained suite result or running process from the interruption. Continued the unfinished PostgreSQL run with per-suite outcome counts. Indexed 142 patterns including 29 API routes and 115 application models without connecting to a customer database. Reconciling checks against current tests and UI-30 Chrome evidence.

UI-31 · 150 draft rows in docs/UI_31_FEATURES.csv. No pending row is a pass. Static check passed for 1,460 candidates, 99 distinct literal route names, 2 dynamic CMS destinations, 142 route patterns and 115 application models. Prior UI-30 browser evidence reused for unchanged frontend. Awaiting the isolated PostgreSQL result.

UI-31 · Initial PostgreSQL 333 passed, 2 failed (615.28s). All 790 role crawl GETs returned 200. Six fixture reconciliations passed. The owner receipt test reused an unsaved staff flag after its negative self-review check. Reloaded the real role and kept the session guard unchanged. Public language return now strips tracking and stale lang parameters on website pages. Added focused regression coverage.

UI-31 · First targeted rerun passed all 48 tests in 75.35s, including both prior failures. Kept help and blog navigation state in an explicit public language return context. Checking final pagination and query encoding regression. No authentication logic or migration changes.

UI-31 · 24 December 2026 · [Results](docs/UI_31_VERIFICATION.md). 150 checks across 40 modules and 10 site/portal areas. 113 verified locally, 20 partial, 5 missing, 8 unverified, 4 excluded by scope. Local preview http://127.0.0.1:8013/. Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

## UI-32 · In progress
First authorized gap, purchase discounts and input VAT. See docs/UI_32_PURCHASES.md for the posting contract. Preserve existing user changes and posted records. No live provider, staging or production actions.

UI-32 · Confirmed per-line fixed BDT or percentage discount and one recoverable VAT rate on net merchandise only. First five tests passed in 40.01s with no migration drift. Added warehouse, cutoff, expiry and rollback probes. Browser check underway.

UI-32-01 · Verified locally 2026-12-24. python scripts/check_postgres.py --purchase-regression passed 77 tests in 293.65s. After Bangla receipt error guidance and adding a fractional quantity case, python scripts/check_postgres.py --purchase-vat passed 8 in 52.49s including 7 overlapping tests. System check clean, no migration drift. python scripts/check_browser.py passed 58 Chrome checkpoints before the final Bangla error copy change. python -m scripts.ui_inventory --check passed. Restored a seeded demo backup into a separate local PostgreSQL cluster and applied trading.0008_purchase_terms. No pending migrations there. Preview http://127.0.0.1:8014/ returned 200 and protected /app/ and /platform/ redirected to login. No production deployment or statutory approval. Next UI-32-02, define tax groups and legacy handling. Remaining audit findings and commercial gates stay open.

UI-32-02 · In progress. Read-only report extension using existing scoped posted documents and control accounts. Group actual VAT by frozen rate, including returns and receipt reversals on their posting dates. Separate unknown differences, period movement and closing position. Verify reconciliation, branch scope, exports and browser. No new permissions, migrations or offset entries.

UI-32-02 · Resumed 2026-12-25 at 3c21098. Prior 11 focused checks passed. The last expanded run and Chrome results were lost at interruption. Resuming only affected checks. Keep unrelated requirements-dev.txt untouched.

UI-32-02 · Initial expanded run 11 passed, 1 failed. Removed duplicate export assertions accidentally added to the goods receipt form URL. Kept CSV, XLSX, PDF and print checks on the report. Added unmatched control turnover coverage. All 13 passed in 116.61s with clean system checks and no migration drift. Browser and broader accounting regression pending.

UI-32-02 · Accounting/reporting regression 41 passed and 42 deselected in 195.81s. Inventory regeneration and check passed. Chrome passed the bilingual VAT checkpoint before a 240s suite timeout after 54 checks under concurrent load. Standalone retry started. Isolated preview restored on port 8015, home 200, app and operator pages 302 to login.

UI-32-02 · 2026-12-25. 29.3 completed locally for recorded VAT rates. PostgreSQL 13 focused tests passed in 116.61s and 41 related accounting/report tests passed in 195.81s (42 deselected). Chrome standalone 59 checkpoints passed including English and Bangla at 320, 390, 768 and 1366 px. Django check, migration drift and UI inventory clean. No schema changes. No statutory, pilot or release approval. Standalone Chrome passed with unchanged timeout. Preview http://127.0.0.1:8015/app/. Proposed next UI-32.3 recurring expense approvals (26.3), pending owner scope.

UI-32-03 · Started 26.3 monthly expense drafts. Contract in docs/UI_32_RECURRING.md. Reuse accounting.command and existing authorization. No cron posting. Preserve requirements-dev.txt.

UI-32-03 · Added accounting.0004_monthly_expenses and schedule_expenses. The first check overlapped URL wiring and failed on the missing view. Completed the view, then Django checks, migration drift and 5 PostgreSQL tests passed in 54.08s including the two-connection approval race. Added bilingual Money page, history, cross-tenant, archive and rollback checks.

UI-32-03 · 8 PostgreSQL checks passed in 58.08s with the owner form, history, branch restrictions, archived categories and simulated failure rollback. Added accounting.0005_monthly_expense_guards following the scoped FK convention and tests for cron concurrency and final decisions. Final verification pending.

UI-32-03 · 2026-12-25 · 26.3 verified locally for monthly bills. python scripts/check_postgres.py --recurring passed all 10 tests in 65.90s, including concurrent scheduling and approval. No Django check errors or migration drift. python scripts/check_browser.py passed 60 Chrome checkpoints including owner creation, approval of BDT 47.50 against a BDT 50 estimate, and bilingual history. The browser run began before the final database guards. Final guards verified by PostgreSQL tests and an isolated upgrade. python -m scripts.ui_inventory --check passed (1496 controls, 143 routes, 117 models). No live Cron, payment, pilot or release approval. Preview http://127.0.0.1:8016/app/ uses an isolated seed copy. Next proposed UI-32.4 (08.3 platform health), pending authorization.

UI-32-04 · In progress. 08.3 health console. Read docs/UI_32_HEALTH.md. Preserve job_health defaults and restrict status to platform superusers. No raw logs. Existing requirements-dev.txt excluded.

UI-32-04 · 24 tests passed in 98.42s on isolated PostgreSQL. System check and migration drift clean. UI inventory verified (1504 controls, 144 routes, 118 models). Restored the seed copy to localhost port 8017 and applied subscriptions.0011_platform_health. Home 200 and protected health route 302 to login. No live backup status recorded. Chrome suite in progress.

UI-32-04 · 2026-12-25 · 08.3 verified locally. python scripts/check_postgres.py --health passed 24 tests in 98.42s. No migration drift or Django check errors. python scripts/check_browser.py passed 61 Chrome checkpoints, including the private platform health and missing evidence workflow in English and Bangla (320, 390, 768 and 1366 px). UI inventory passed with 1504 controls, 144 routes and 118 models. No hosting, backup, external alert delivery, pilot or release approval. Preview http://127.0.0.1:8017/platform/health/. Next proposed UI-32.5, F.3 native payment adapter prerequisites pending scope and provider access.

UI-32-05 · Started F.3 with the existing subscription sandbox only. Official bKash v2 documentation reviewed. Await Nagad merchant protocol and provider acceptance. Scope in docs/UI_32_GATEWAYS.md. Preserve unrelated requirements-dev.txt.

UI-32-05 · Resumed at dd41211. Initial --wallets run 34 passed in 50.69s on disposable PostgreSQL. Inventory refreshed and validated. Provider profile unavailable by owner confirmation. No external calls. Verify concurrent bKash claims and stale lease handling before handover.

UI-32-05 · 2026-12-25 · F.3 partial. python scripts/check_postgres.py --wallets passed 37 tests in 46.72s on disposable PostgreSQL, including concurrent execution, expired leases, credential changes, replay, mismatches, timeout recovery, normalized Nagad fixture and manual billing. Django system check passed, no migration drift. UI inventory verified. Local mocks only. No merchant, live host, provider, pilot or commercial release verification. Next F.3 step requires current official Nagad merchant contract and approved provider sandbox profiles. No live work authorized.

UI-33 · 2026-12-25 · Original 20 Partial rows under review at e52d20d. First local checks target 34.3 public projection and 09.3 separate gross profit, expense and due cards. Preserve the UI-31 baseline and unrelated requirements-dev.txt.

UI-33 · First PostgreSQL pass 31 passed in 42.59s. No migration drift or system check errors. UI inventory verified. Checking pagination, cross-business catalogue isolation and additional role combinations before closing this increment.

UI-33 · 2026-12-25 · docs/UI_33_PARTIALS.md tracks all 20 original partials. 01.3 already verified locally, 09.3 and 34.3 now verified locally, 17 open. PostgreSQL 32 passed in 37.24s, Django check clean, no migration drift. Chrome passed 62 checkpoints including the posted overview at 320, 390, 768 and 1366 px. Inventory validated 1504 controls, 145 routes and 119 models. Next proposed UI-33.2 / 06.3 maintenance entry points. No production or pilot approval.

UI-33-02 · Started from bd4bb34. Existing require_access protects financial writes. Found maintenance can consume pending notification and integration jobs as suppressed or blocked. Test posting, queued work, callbacks and operator recovery on disposable PostgreSQL. No deployment or change to requirements-dev.txt.

UI-33-02 · First isolated run 71 passed, 2 failed. Corrected missing report dates in the test. Split subscription evidence checks from initiation eligibility. Keep bKash execution paused and signed callbacks durable. Rechecking the operator switch and dashboard shortcuts.

UI-33-02 · Corrected run passed 92 PostgreSQL tests in 148.04s. Django checks clean and no migration drift. Expanded final suite for support scoping during the pause and an ambiguous post-dispatch outcome. Chrome run pending.

UI-33-02 · 2026-12-25 · 06.3 scoped maintenance checks verified locally. Four local criteria and 16 remaining in the original 20. PostgreSQL 94 passed in 116.42s. Django checks clean and no migration drift. Chrome 62 regression checkpoints passed. Maintenance assertions were exercised by Django tests. Next proposed UI-33.3 / 39.3 private media and database recovery drill using isolated fixtures. Hosted proof still blocked. No rollout. See docs/UI_33_MAINTENANCE.md.

UI-33-03 · 39.3 started at b8969b3. Disposable PostgreSQL only. Compare complete fixture database, sequences, private file tree and all four binary media stores, then check restored access, postings and measured post-cutoff gap. Preserve requirements-dev.txt. No host available.

UI-33-03 · First disposable restore verified 127 tables, 118 sequences, two private files and all four binary image stores. Backup 5.542 s, target restore 7.366 s, recovery through validation 25.336 s. One later sale and file outside the 9.060 s cutoff window. Adding negative manifest and restored checkout replay checks.

UI-33-03 · 2026-12-25 · 39.3 local drill passed. 127 tables, 118 sequences, two private files and four binary image stores reconciled. Backup 5.503 s, cutoff age 9.415 s, restore 7.812 s, through validation 24.652 s. Nine tests passed in 70.43s. Django checks clean, no migration drift. Hosted 39.3 and J.2 blocked. Next proposed UI-33.4 / 08.2 local audit correlation and monitoring coverage. See docs/UI_33_RECOVERY.md. Source, tests and documentation only.

UI-33-04 · 08.2 started from ba8866e. Scope local HTTP correlation, committed audit row and queue references, redacted outcomes, recorded queue alert and health retention checks. Keep external delivery and host retention unverified. Preserve requirements-dev.txt.

UI-33-04 · Wired transaction-aware trace records, worker updates and queue alert counts. Standalone pytest first lacked PGDATABASE. With synthetic environment and no database dependency the production stderr handler check passed (1 in 1.54s). Full PostgreSQL regression pending.

UI-33-04 · 2026-12-25 · 08.2 local correlation and monitoring verified. PostgreSQL suite 83 passed in 221.26s. Separate production stderr check 1 passed in 1.54s. Django check clean and no migration drift. Hosted alert delivery and log retention remain unverified. Next proposed UI-33.5 / 25.3 define shop wallet settlement, fees and returns before ledger work. See docs/UI_33_MONITORING.md.

UI-33-05 · 25.3 started from b692c10. Preserve Cash and Bank, add separate shop wallet controls and evidence. Local implementation only. No live provider calls. Preserve requirements-dev.txt.

UI-33-05 · Revised scope after owner reply. Require pending checkout, owner confirmation before posting and actual fee at payment. Restrict refunds to original wallet. Earlier 57 passing tests covered provisional rules only. Initial Chrome assertion at line 271 was a repeated JavaScript variable in the probe. Revalidate final rules.

UI-33-05 · 2026-12-26 · Resumed from pending owner verification. Prior PostgreSQL run 64 passed in 183.00s. Added cashier revocation and refund controls under verification. Inventory check passed for 1537 controls, 146 routes and 121 models. No customer database used.

UI-33-05 · 2026-12-26 · Manual bKash and Nagad shop ledger verified locally for 25.3. PostgreSQL 66 passed in 160.60s including duplicate requests, cashier restrictions, owner approval, fee, refund and withdrawal checks. Django check clean, no migration drift. Chrome 63 checkpoints including wallet input validation and Cash reset. Inventory 1537 controls, 146 routes and 121 models. Card remains under Bank. Live merchant settlement and hosting unverified. Release NOT READY. See docs/UI_33_WALLETS.md for upgrade, restrictions and reproduction. Next proposed UI-33.6 / 22.3 structured damage and expiry adjustments. Await authorization.

UI-33-06 · 2026-12-26 · Started 22.3 at 19de759. Reuse immutable adjustment payload, approval and weighted-average stock loss. Check explicit batch, expiry, journal tie-out and historical compatibility on disposable PostgreSQL. Preserve requirements-dev.txt.

UI-33-06 · Added explicit damage and expiry checks, review display and report breakdown. Regression candidate covers three dated lots, weighted cost, stale approvals, replay, rejection and legacy requests. Browser and PostgreSQL verification pending.

UI-33-06 · Static UI inventory passed (1541 controls, 146 routes, 121 models). Added operator instructions and acceptance criteria to docs/UI_33_LOSSES.md.

UI-33-06 · PostgreSQL 55 tests passed in 136.60s. Django system check clean, no migration drift. Verified 2 units removed from a 6-unit stock valued at BDT 36 leave BDT 24, loss BDT 12. Chrome result pending.

UI-33-06 · 2026-12-26 · 22.3 verified locally. Damage and expiry adjustments use explicit tracked lots and existing approval, stock and journal controls. PostgreSQL 55 passed in 136.60s. Django check clean and no migration drift. Chrome 64 checkpoints including adjustment choices. UI inventory 1541 controls, 146 routes and 121 models. No migration. Release NOT READY. See docs/UI_33_LOSSES.md. Next proposed UI-33.7 / 07.3 operator configuration status without secret values. Await scope approval.

UI-33-07 · 2026-12-26 · Start 07.3 from ef74dd0. Add read-only provider status to the protected health page. Check absent, partial and synthetic settings, restricted access, redaction and bilingual display. Preserve requirements-dev.txt.

UI-33-07 · Built bilingual settings indicators under the existing health guard. Added synthetic tests for masked output, incomplete values, sandbox restrictions, simulation labels and zero status queries. Verification pending.

UI-33-07 · UI inventory matched 1541 controls, 146 routes and 121 models. Browser probe syntax and git diff checks clean. Added status definitions and operator procedure to docs/UI_33_CONFIGURATION.md.

UI-33-07 · Disposable PostgreSQL 27 passed in 92.00s, Django check clean and no migration drift. Synthetic provider checks passed, including no extra database queries in configuration(). Awaiting Chrome.

UI-33-07 · 2026-12-26 · Operator-only provider indicators verified locally for 07.3. PostgreSQL 27 passed in 92.00s. Django check clean and no migration drift. Chrome 65 checkpoints including English and Bangla provider settings. Inventory 1541 controls, 146 routes and 121 models. No live service validation. Release NOT READY. See docs/UI_33_CONFIGURATION.md. Next proposed UI-33.8 / 38.3 bilingual validation and language switching. Device acceptance needs real devices.

UI-33-08 · 2026-12-26 · 38.3 from 407cc3f. Found untranslated stock identifier, wallet and correction errors and loss of unsaved POS form inputs on language change. Preserve API messages, values, financial rules and existing dirty-cart guard. Check EN/BN browser switching and regressions. No physical device evidence. Preserve requirements-dev.txt.

UI-33-08 · Added render-only error mappings and language-change cancellation for edited corrections and POS payment forms. Duplicate register validation and 360px Bangla browser checks running. No API, schema or ledger changes.

UI-33-08 · JavaScript syntax checks passed for preferences, POS and Chrome probe. Inventory verified 1545 controls, 146 routes, 121 models. Physical device steps in docs/UI_33_LANGUAGE.md. Awaiting isolated test results.

UI-33-08 · 84 PostgreSQL tests passed in 89.18s. Django check clean, no migration drift. New modal probe needs Chrome Page events enabled before the first language confirmation. Rechecking browser separately.

UI-33-08 · 2026-12-26 · Local bilingual validation and language-switch guards. PostgreSQL 84 passed in 89.18s, Django check clean and no migration drift. Chrome first timed out at 240s waiting for the confirmation. Enabled Page events earlier in the probe and passed 67 checkpoints including 360px Bangla due collection and English adjustment cancellation. Inventory 1545 controls, 146 routes, 121 models. 38.3 remains partial pending physical devices. Release NOT READY. See docs/UI_33_LANGUAGE.md. Next proposed UI-33.9 / D.3 owner onboarding, product and stock return paths. Real owner acceptance remains separate.

UI-33-09 · 2026-12-26 · D.3 from 955d394. Verified steps 9 and 10 currently send owners through Home and opening defaults to the first warehouse. Add scoped setup return paths, bind guided opening to the selected warehouse, preserve explicit confirmation and test bilingual round trips. Preserve requirements-dev.txt.

UI-33-09 · Added guided return links, saved warehouse enforcement and explicit owner confirmation. Tests exercise first product, opening valuation, retry, prior branch and expired setup markers. Browser acceptance running on disposable data.

UI-33-09 · Static inventory matched 1550 controls, 146 routes and 121 models. Added empty-stock and staff navigation coverage, pending final run. See docs/UI_33_SETUP.md for owner procedure and human test criteria.

UI-33-09 · Chrome 68 checkpoints passed including Bangla product creation, guided opening and explicit confirmation. PostgreSQL initial run 58 passed in 120.37s. Final suite includes the later empty-stock and role test.

UI-33-09 · 2026-12-26 · Guided setup return verified locally. PostgreSQL 59 passed in 91.52s. Django check clean, no migration drift. Chrome 68 checkpoints including the Bangla product and opening round trip. Inventory 1550 controls, 146 routes, 121 models. D.3 remains partial until observed with a first-time owner. Release NOT READY. See docs/UI_33_SETUP.md. Next proposed UI-33.10 / I.3 clarify subscription churn, suspension and reactivation across month boundaries before changing metrics.

UI-33-10 · 2026-12-26 · Start I.3 at e738403. Owner selected active-paid endpoints, losses including suspension and grace, separate returns and distinct renewing businesses. Use existing coverage, audited business actions and verified receipts. Preserve 30-day figures and requirements-dev.txt.

UI-33-10 · Built six-month Dhaka calendar comparison and separate verified payment counts. Audit mismatches visibly flagged. Preserve operator-only guard, sandbox separation and trailing 30-day metrics. Local verification pending.

UI-33-10 · Static inventory verified 1551 controls, 146 routes, 121 models. Added month boundary and history caveats in docs/UI_33_RETENTION.md. Waiting for PostgreSQL and browser verification.

UI-33-10 · 2026-12-26 · I.3 monthly retention verified locally. PostgreSQL 56 passed in 82.84s. Four queries for the monthly calculation in the fixture. Django check clean, no migration drift. Chrome 69 checkpoints including bilingual retention tables. Inventory 1551 controls, 146 routes, 121 models. Historical accuracy depends on recorded events. Release NOT READY. See docs/UI_33_RETENTION.md. Next proposed UI-33.11 / 30.3 define permitted customer timeline events, consent and branch scope.

UI-33-11 · 2026-12-26 · Resumed 30.3 from efbfd4f. Existing segments already covered. Add a read-only branch customer timeline, preserving CRM, contact ledger, warehouse and messaging scopes. Keep private fields out. Preserve requirements-dev.txt.

UI-33-11 · Timeline and access tests written. Inventory regenerated and checked (1565 controls, 147 routes, 121 models). Node syntax clean. PostgreSQL and Chrome verification in progress.

Initial timeline run 4 failed, 55 passed. Corrected PostgreSQL union types and Django expression metadata for nullable fields. Browser stopped at profile creation, so create a buyer in the same isolated shop before testing the link.

Corrected PostgreSQL run 59 passed in 55.97s, Django checks clean, no model changes. Added a separate check for the transition from approved return to posted return.

Expanded PostgreSQL suite 60 passed in 65.91s including approved versus posted returns. Chrome fixture must use the People entry point (?people=1) for the existing redirect to the ledger. Retesting this path.

UI-33-11 · 2026-12-26 · 30.3 customer history verified locally. Disposable PostgreSQL 60 passed in 65.91s. Django checks clean, no migration drift. Chrome 70 checkpoints including bilingual history at four widths. Inventory 1565 controls, 147 routes, 121 models. 12 of 20 UI-33 original partials remain open. Release NOT READY. See docs/UI_33_TIMELINE.md. Next proposed UI-33.12 · 33.1 / 33.2 WooCommerce round trips require an authorized isolated store. Hosted recovery, merchant and pilot evidence remain outstanding.

UI-33-12 · 2026-12-26 · Local checks only per owner. No WooCommerce store. Test size-specific stock refresh, signed order mapping, incomplete variation review, retries, revision conflicts and reconciliation. Preserve requirements-dev.txt. No external requests to a store.

Local baseline 28 passed, one regression reproduced. A variable parent with variation_id 0 was accepted as a product. Route ambiguous lines to review before writing any order mapping. Check guest simple products and independent branch and tenant connections.

UI-33-12 · 2026-12-26 · Local WooCommerce verification complete. PostgreSQL 30 passed in 34.40s, Django check clean, no migration drift. Variable orders without a variation now require review. 33.1 and 33.2 remain blocked on real transport and an authorized isolated store. 12 original partials open. Release NOT READY. See docs/UI_33_WOO.md. Next proposed UI-33.13 · 38.2 confirm whether the BDT and Asia/Dhaka scope remains sufficient. No change to currency or financial cutoffs authorized.

UI-33-13 · 2026-12-26 · Resume 38.2 at a11ec4f. Confirm the current BDT/Asia-Dhaka release scope. Check onboarding, UTC boundary, daily reports, POS and exchange period dates in disposable PostgreSQL. Preserve requirements-dev.txt.

Baseline 47 passed, 2 failed. At a simulated Dhaka midnight the POS sale and exchange return both used the next day after validating the prior period. Pin each posting to its checked date and pass the return date internally to the separately validated replacement. No change to the cutoff or existing records.

UI-33-13 · Expanded run 58 passed in 80.86s on disposable PostgreSQL. Django check clean, no migration changes. Verified separate 10 and 20 BDT reporting days, receipt replay, linked exchange date and reconciled inventory and journals. Chrome running.

UI-33-13 · 2026-12-26 · BDT and Dhaka midnight behavior verified locally. PostgreSQL 58 passed in 80.86s, Chrome 71 checkpoints, Django clean, no migration. 38.2 remains open pending owner confirmation of release scope. 12 original partials open. Release NOT READY. See docs/UI_33_BUSINESS_DATE.md. Next confirm 38.2 before changing currency or cutoff policies. Proposed UI-33.14 · 25.3 decide whether card settlement needs a separate account.

UI-33-14 · 2026-12-26 · 25.3 owner decision. Record card immediately, settle net to bank on owner confirmation with actual fee, owner-confirmed card refunds via Bank only. Preserve historical bank rows and unrelated requirements-dev.txt. See docs/UI_33_CARDS.md.

Initial disposable card run 64 passed and one failed while the deposit template was still being built. Added the manual confirmation page, card controls, receipt breakdown and branch balance. Expanded tests pending.

UI-33-14 · 67 tests passed in 79.81s. Chrome passed 72 checkpoints including separate bank and card selection. Inventory verified at 1587 controls, 148 routes and 121 models. Added upgrade, combined card and wallet refund reservations, export and money UI checks.

UI-33-14 · 2026-12-26 · 25.3 manual card and wallet controls verified locally. Disposable PostgreSQL 73 passed in 66.00s including concurrent confirmation and schema round trip. Chrome 72 checkpoints including separate card and bank controls. Django clean, no migration drift. Inventory 1587 controls, 148 routes, 121 models. 11 original partials open. Release NOT READY. See docs/UI_33_CARDS.md. Migrations tested on disposable PostgreSQL only. Next proposed UI-33.15 · 38.3 verify language switching and validation on physical Android and shop laptop. 38.2 currency scope still awaits confirmation.

UI-33-15 · 2026-12-26 · Resume 38.3 from b63eeee. Local Chrome and disposable PostgreSQL only. No attached Android session identified. Check touch and keyboard language changes, interrupted card deposit, wallet confirmation and correction forms. Preserve requirements-dev.txt.

UI-33-15 · Added language-discard guards to card deposits, wallet reviews and correction transitions. Restore focus to the last visible edited input on cancellation. Testing mobile touch, keyboard, language redirects, translated errors and unchanged financial state.

2026-12-27 · Resumed UI-33-15. PostgreSQL 92 passed in 120.51s, Django clean, no drift. Chrome reached the new keyboard check after cancelling the touch switch and discarding the fee. Fixed an over-escaped Enter key in the probe. Retesting Chrome only.

UI-33-15 · Chrome passed touch cancellation, focus, explicit discard, keyboard cancellation and no deposit. The following mobile navigation check inherited the desktop width. Restore a 390px mobile viewport before opening the public page and rerun.

UI-33-15 · 2026-12-27 · Local language guard checks passed. PostgreSQL 92 passed in 120.51s. Chrome 73 checkpoints including touch and keyboard cancellation, focus, discard and empty deposit history. No migration. 38.3 still requires physical Android and shop laptop evidence. 11 original partials open. Release NOT READY. See docs/UI_33_DEVICE_CHECKS.md. Next record real device results. Proposed UI-33.16 · D.3 observe first-time owner setup in an isolated test shop.

UI-33-16 · 2026-12-27 · D.3 at 6917ac6. Local tests and manual preparation only. Extend the isolated trial owner's Chrome journey beyond setup into opening a shift, first checkout, receipt refresh and reconciliation. Preserve requirements-dev.txt.

UI-33-16 · Added local trial owner checkout with receipt refresh and independent database assertions. Extended onboarding regression for a stale price and idempotent retry. Prepared docs/UI_33_FIRST_OWNER.md with separate participant task and observer record. Both local suites running.

UI-33-16 · 2026-12-27 · First-owner local acceptance and manual preparation complete. Disposable PostgreSQL 59 passed in 200.42s, Django clean, no migration drift. Chrome 74 checkpoints plus independent receipt, inventory and journal checks. D.3 requires observation of an actual first-time owner. 11 original partials open. Release NOT READY. See docs/UI_33_FIRST_OWNER.md. Next proposed UI-33.17 · confirm release scope for the 11 open criteria and identify available external evidence. Do not close D.3 or 38.3 from automated checks.

UI-33-17 · 2026-12-27 · Resume at a7850fe. Owner accepts BDT and Dhaka only, manual SaaS payment verification only, WooCommerce and courier deferred with no advertising or live use. Map all 11 UI findings against separate commercial gates. Inspect simulation enforcement and test stale sandbox settings. No deployment. Preserve requirements-dev.txt.

UI-33.17 · 2026-12-27 · [First release scope](docs/UI_33_RELEASE_ROADMAP.md) recorded. Simulation-off now blocks subscription sandbox discovery, callbacks, queue and worker even with stale settings. Disposable PostgreSQL --release-scope passed 81 tests in 89.95 s. Django checks clean, no migration drift. Pilot HOLD, release NOT READY. Owner scope closes 38.2 locally, five remain required and five deferred. Inventory and links checked. No browser or live verification this round. Next proposed UI-33.18 · prepare P22-08-R1A review pack.

UI-33-18 · Start at b04a5c6. Prepare P22-08-R1A evidence on disposable PostgreSQL. Check staff versus ownership, revocation before delivery, proof minimization, expiry and warehouse scope. No real data or independent sign-off.

UI-33.18 · 2026-12-27 · [Export review pack](docs/UI_33_EXPORT_REVIEW.md) prepared. Disposable PostgreSQL passed 46 tests in 60.51 s, including separate-connection owner revocation and schema drift checks. Django checks clear. No migration changes. P22-08-R1A remains open. Pilot HOLD, commercial release NOT READY. Inventory 121 models, 89 projected and 32 excluded. Next proposed UI-33.19 · decide owner portability coverage for recurring expenses, stock thresholds and wallet requests before any expansion.

UI-33-19 · Start from 4f7eba2. Add four allowlisted tables to the existing selected-owner JSON v2 export. Preserve permission and subscription checks, payment redaction, snapshots and delivery rechecks. Verify status, precision, privacy and tenant separation on disposable PostgreSQL. No migration or new route.

UI-33.19 · 27 December 2026 · [Owner export](docs/UI_33_OWNER_PORTABILITY.md) adds four tenant-scoped projections and bilingual privacy guidance. Disposable PostgreSQL --export-review passed 82 tests in 84.58 s. Django checks clear, no migration drift. P22-08-R1A independent review remains open. Pilot HOLD, release NOT READY. UI inventory passed. Next proposed UI-33.20 · prepare F07 finance review with independent expected amounts for purchases, VAT, landed cost, returns, payment fees and recurring expenses.

UI-33-20 · Start at 0ccc7a5. Prepare F07 linked transaction fixture, fixed BDT expectations, independent ledger and report comparisons, run disposable PostgreSQL controls. No independent approval inferred. Preserve requirements-dev.txt.

UI-33-20 · Initial finance-review run 86 passed and one new test failed. It selected the rate breakdown in place of the VAT position. Corrected the selector and added separate rate, invoice turnover and dashboard assertions. Expected business amounts unchanged. Rechecking on disposable PostgreSQL.

UI-33.20 · 27 December 2026 · [Finance review](docs/UI_33_FINANCE_REVIEW.md) passed 87 tests in 73.13 s on disposable PostgreSQL. Fifteen vouchers, stock, open items and reports reconciled locally. Django checks clear, no migration drift. F07 independent finance sign-off pending. Pilot HOLD, release NOT READY. Proposed UI-33.21 · F11 local API pagination, access revocation and export performance evidence. No hosted load tests.

UI-33-21 · Resume a4d98a5. F11 local-only checks for API pagination, role revocation, SQL, latency and export memory. Use disposable loopback PostgreSQL, preserve requirements-dev.txt. No staging or new external authentication.

UI-33-21 · Initial local load 800/800 HTTP 200, 100-session p95 7816.1 ms. First API review 51 passed in 108.63 s. Under tracing the 1,000-row PDF took 18197.2 ms and peaked at 16275311 Python bytes. Optimize simple fitting PDF cells only, preserve shaped, wrapped and escaped text. Rerun same probes.

UI-33.21 · 28 December 2026 · [Local F11 review](docs/UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY. Under tracing, 1,000-row PDF 18197.2 → 3456.7 ms, peak Python allocations 16275311 → 2603122 bytes. No hosted testing. Proposed UI-33.22 · F01 review of production configuration and staging prerequisites, local only.

UI-33-22 · Start at 576b62e. Local F01 only. Verify production startup, TLS, private files, first-release provider settings, runtime cron, monitoring and disposable recovery/rollback. No staging target, deployment or hosted approval. Preserve requirements-dev.txt.

UI-33-22 · Synthetic restore checked 129 tables, 120 sequences and two media files. Local production rehearsal verified PostgreSQL over TLS 1.3, collected assets, ten restricted-role cron calls and monitor heartbeat. W005/W021 remain. First deployment-review hit a fixture reading purchase_terms before trading.0008. Updated stock fixtures to historical models and reran. No customer database or live job.

UI-33-22 · Repaired upgrade fixture passed deployment review (23 tests, 28.66 s), previous 576b62e invoice and inventory readback, redaction and production startup. Committed staging inputs 7794191 and built a local 419-file package. Extracted-tree check pending.

UI-33.22 · 28 December 2026 · [Local hosting review](docs/UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY. No deployment. Proposed UI-33.23 · F03 local encrypted backup and recovery readiness review. No hosted actions.

UI-33-23 · Start at 63992a3. Extend the existing synthetic recovery drill with the operator-provided GnuPG tool. Require separated test key custody, independent digest check, negative restore tests, decrypted database and media verification. No real credentials, deployed backups or remote access. Preserve requirements-dev.txt.

UI-33-23 · First encrypted round trip passed, 16 tests in 23.17 s, seven components matched. Require an explicit GnuPG NO_SECKEY result with empty plaintext for the public-only negative case. Recheck both recovery modes.

UI-33.23 · 28 December 2026 · [Encrypted recovery](docs/UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY. Encrypted through validation 8.824 s, 16 tests in 28.81 s. Original mode 16 passed in 22.43 s. Five runbook snippets parsed only. Proposed UI-33.24 · F02 local manual subscription payment reconciliation and first-release control evidence. No live provider calls.

UI-33-24 · Start at 8e6f314. F02 local manual payments only. Exercise bank rejection, mobile approval, renewal, policy boundaries, duplicate reference race and independent BDT collections. No live statements, credentials or provider actions. Preserve requirements-dev.txt.

UI-33-24 · Initial billing suite 56 passed. A separate direct-service test reproduced duplicate refund recording when spacing changed. Apply model validation and normalize before retry lookup. Verify monetary precision, audit counts and totals. No actual funds or historical rows changed.

UI-33.24 · 28 December 2026 · [Manual billing review](docs/UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY. Gross BDT 204.90, refunds 5.00, net 199.90. No external transactions. Proposed UI-33.25 · prepare a supervised physical device and first-owner acceptance session against an isolated test shop, subject to participant and device availability.

UI-33.25 · Start at f8ae29d. Local tests and later hands-on preparation only. Provide a disposable loopback registration session, verify local email delivery and first-sale checks. No participant, host or production data. Preserve unrelated requirements-dev.txt.

UI-33.25 · Setup suite 59 passed in 109.86s. No migration drift or Django issues. Investigating the local inbox probe and checking both languages with published synthetic terms.

UI-33.25 · 28 December 2026 · [Local practice session](docs/UI_33_DEVICE_SESSION.md) ready. 59 tests passed, 74 Chrome checkpoints passed and two synthetic HTTP registrations verified English and Bangla. D.3 and 38.3 still require human and physical device evidence. Pilot HOLD, release NOT READY. Next collect supervised observations when available. No deployment.

UI-33.26 · Review at 1267c75. Reconcile UI-31 with UI-32/33 and Phase 22. Static inventory and pip check passed. Package source drift since 7794191 includes the refund fix. Rehearse a new archive locally. Preserve requirements-dev.txt.

UI-33.26 · Current extracted archive passed local TLS rehearsal with two HSTS warnings. Release scope initially 80 passed and one 403. Test login preceded a simulated time jump longer than the session lifetime. Moved test login to 23:59:59 Dhaka time before both postings. No access rule changes. Rerunning.

UI-33.26 · 28 December 2026 · [Commercial review](docs/UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment. Current archive 69128a6c93a7. Next P22-08-R1A independent review.

UI-33.27 · Start at 04c5d73. Local P22-08-R1A regression only. Verify unrelated and unselected owners, platform-only user, inactive membership, cancellation during snapshot delivery, tenant/warehouse API boundaries and MFA. Preserve requirements-dev.txt. No external reviewer sign-off.

UI-33.27 · Initial access review passed 123 in 156.92s. Added buffered and spooled same-owner switching checks for legacy data, branch and warehouse assignments, email scope and exact export audit attribution. Expanded run pending.

UI-33.27 · 28 December 2026 · [Local access review](docs/UI_33_ACCESS_REVIEW.md) passed 125 tests in 162.94 s. No Django check issues or migration drift. Independent P22-08-R1A and hosted verification pending. Pilot HOLD, release NOT READY. Next proposed UI-33.28 local finance reconciliation while awaiting independent review.

UI-33.28 · 29 December 2026 · Start at afa5edf. Add a two-day close and replay check to the existing PostgreSQL finance suite. Before execution expect day one profit 16.80 and assets 149.30, day two loss 6, cumulative profit 10.80, stock 23.50, bank 92.10 and assets 132.80. Preserve requirements-dev.txt. No provider or external accountant involved.

UI-33.28 · Final two-day case passed alone in 84.47 s (87 deselected), including added dated trial, receivable/payable and exact item quantity checks. Both historical and current control differences were zero. Waiting for the broader finance suite.

UI-33.28 · 29 December 2026 · [Two-day reconciliation](docs/UI_33_FINANCE_CLOSE.md) matched. PostgreSQL finance suite 88 passed in 250.18 s. Expanded case rerun individually passed in 84.47 s. No Django issues or migration drift. F07 independent sign-off outstanding. Pilot HOLD, release NOT READY. Next proposed UI-33.29 UI and role coverage.

UI-33.29 · 29 December 2026 · Start at 464135c. F13/F14 local review. Check both dynamic CMS link tags, scoped role destinations and mobile keyboard focus, then run Chrome and focused PostgreSQL regression. Preserve requirements-dev.txt.

UI-33.29 · Both dynamic URL tags are CMS header/footer destinations. Added bilingual publication and role sidebar tests plus breakpoint focus regression. Inventory initially stale after website.js moved three event handlers. Regenerated and checked the same 1,587 candidates. PostgreSQL and browser runs pending.

UI-33.29 · Navigation tests 78 passed in 168.31s. First Chrome run timed out after 69 checkpoints with concurrent tests. Standalone run started using the same 240s timeout. No live target.

UI-33.29 · Standalone Chrome reached 73 checkpoints before 240 s process timeout. Retain the default timeout, add CHROME_SUITE_TIMEOUT for the process watchdog and retry at 420 s. No change to per-control checks.

UI-33.29 · 30 December 2026 · [Navigation review](docs/UI_33_NAVIGATION.md) passed 78 PostgreSQL tests and 75 Chrome checkpoints with a 420 s suite watchdog after two 240 s timeouts. Fixed public menu focus on resize. Both CMS destination tags and six bilingual role walks verified. F13 and F14 remain partial. Pilot HOLD, release NOT READY. No migration. Next proposed UI-33.30 physical devices and first-time use.

UI-33.30 · 30 December 2026 · Starting at ed56f83. Local verification and hands-on preparation only. Receipt size links lack a selected indicator. Verify touch size changes, receipt identity, print layout and bilingual access in isolated fixtures. No physical or participant acceptance. Preserve requirements-dev.txt.

UI-33.30 · PostgreSQL device regression 40 passed in 165.67s including two languages, paper links and revoked access. Django checks clean, no migration drift. Refreshed inventory 1,587 controls. Awaiting Chrome emulation.

UI-33.30 · Chrome reached 37 checkpoints including new receipt size checks. Later POS language transition did not complete. Retry after waiting for loaded products and using the language button. No changes to app language or permission logic.

UI-33.30 · 30 December 2026 · [Device and receipt preparation](docs/UI_33_DEVICE_ACCEPTANCE.md) passed 40 PostgreSQL tests and 76 Chrome checkpoints on rerun. Local scope only. Physical devices, printer and first-time participant evidence still outstanding. Pilot HOLD, commercial release NOT READY. No migration. Next proposed UI-33.31 local hosting readiness unless a staging host is authorized.

UI-33.31 · 30 December 2026 · Start at 2de7ba2. Local-only hosting readiness. Measure 10/50/100 clients in isolation, verify every collected asset, build from committed sources and rehearse the extracted ZIP with temporary PostgreSQL TLS. No host, deployment or production traffic. Preserve requirements-dev.txt.

UI-33.31 · 800 local requests, zero HTTP errors, p95 845.1/4319.6/7285.0 ms for 10/50/100 sessions sharing ten slots. The asset checker passed all 52 collected files and rejected same-length stale content locally. Commit the packaging inputs for the extracted ZIP test. Staging and commercial release remain blocked.

UI-33.31 · Local ZIP a984dc052121 from d75cce1 matched SHA-256. Extracted-tree TLS 1.3 rehearsal passed, 52 collected files matched and stale, missing and extra assets rejected. Ten empty-queue cron commands passed. W005 and W021 remain open. Waiting for deployment regression.

UI-33.31 · 30 December 2026 · [Local hosting review](docs/UI_33_HOSTING_CAPACITY.md). Archive a984dc052121 from d75cce1, 52 assets matched, 30 deployment tests passed, 800 local requests without HTTP errors. No authorized host. F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY. Next proposed UI-33.32 backup, recovery and monitoring. Keep ZIP and checksum local.

UI-33.32 · 30 December 2026 · Start at 713d99a. Add a cron-invokable coordinated snapshot and a read-only recovery alert using existing checkpoints. Exercise encrypted local restore with temporary GnuPG identities and disposable PostgreSQL. No live schedule, real keys, offsite copy or external alert delivery. Preserve requirements-dev.txt.

UI-33.32 · 92 monitoring tests passed in 76.96s. The read-only recovery_status command reports missed heartbeat, unknown, failed and stale checks, 5xx and database unavailability without updating the observations. Snapshot rehearsal in progress.

UI-33.32 · Six-component snapshot restore passed 20 tests in 23.44 s including failed encryption preserving the previous archive, protected paths, media type checks and external test manifest separation. Commit runtime sources for refreshed local packaging. No deployment.

UI-33.32 · Source 55891fb committed. Legacy seven-component encrypted recovery rerun passed 20 tests in 45.40 s, 129 tables, 120 sequences and two media files matched. Local package rehearsal pending.

UI-33.32 · 30 December 2026 · [Backup and monitoring](docs/UI_33_BACKUP_MONITORING.md). Local archive 236602bbb06b from 55891fb. Monitoring 92 passed, snapshot and legacy restore 20 passed each. F03 blocked, F10 partial, 39.3 and 08.2 open. Pilot HOLD. Commercial release NOT READY. Local rehearsal passed, 421 archive members and 10 cron commands checked. HSTS W005/W021 pending host review. Next proposed UI-33.33 payment, legal and commercial verification.

UI-33.33 · From c5dbdc5. Verify manual billing and bilingual policy publishing against disposable PostgreSQL and inspect the existing source package notices. No provider activity or policy changes.

UI-33.33 · ZIP 236602bbb06b contained CRLF versions of Bootstrap and Chart.js. The committed bytes match the inventory. Disabled checkout line conversion for git archive only. Rechecking 6b196a385475 and preserving the earlier artifact locally.

UI-33.33 · 30 December 2026 · [Commercial verification](docs/UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY. TLS rehearsal passed. Next proposed UI-33.34 independent evidence and pilot entry review. No deployment.

UI-33.34 · From 9cffe02. Reconcile the 13 findings against pilot entry, verify missing evidence fails closed against the local candidate and keep signed records outside Git. No staging or customer activity.

UI-33.34 · 30 December 2026 · [Pilot entry review](docs/UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY. No migration, deployment or enrollment. Next proposed UI-33.35 F05 security reviewer handoff.

UI-33.35 · From 330c3c0. F05 local review of private payment proof after privilege loss, warehouse and receipt permissions, API, MFA and owner exports. Prepare independent review only. No hosted tests or approval.

UI-33.35 · 30 December 2026 · [Security review packet](docs/UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY. No runtime or migration changes. Next proposed UI-33.36 F07 and F09 independent finance review preparation.

UI-33.36 · From 777d3fd. Extend F07/F09 local evidence with dated employee returns, supplier grouping, stock age and expiry. First day net sales 30 and payable 10.50, second day returns 10 and payable zero. Only synthetic data. No finance sign-off inferred.

UI-33.36 · 30 December 2026 · [Finance review packet](docs/UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY. No production code, migration or deployment changes. Next proposed UI-33.37 F13/F14 device and role workflow evidence review.

UI-33.37 · From 2640f58. Local F13/F14 device suite 40 passed in 42.78 s. Exercise actual cashier POS and restricted supervisor return links via tablet touch instead of direct route entry. Chrome run pending. No physical equipment or real customers.

UI-33.37 · Standalone Chrome passed 78 checkpoints and final single-receipt database reconciliation. Static inventory matched 1,587 controls, 148 routes, 121 models. Bilingual role tests pending.

UI-33.37 · 30 December 2026 · [Device and role review](docs/UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY. No runtime changes or deployment. Next proposed UI-33.38 F12 payroll and manufacturing review.

UI-33.38 · From d1d1970. F12 disposable PostgreSQL review. Expected 115 gross, 108 bank, 7 withheld and separate commission 1. Weighted material cost 15 + 5 = 20 for two finished units, subsequent sale 20 less 10 cost. No customer, payroll or external payment activity.

UI-33.38 · 30 December 2026 · [Payroll and production review](docs/UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY. No runtime changes, migration or deployment. Next proposed UI-33.39 evidence gap review and release scope decision.

UI-33.39 · Baseline 72b1621. Reconcile retained scope with 13 findings, 150 historical criteria and pilot references. Release-scope checks running on disposable PostgreSQL. No new exclusions, deployment or pilot.

UI-33.39 · 30 December 2026 · [Release gap review](docs/UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY. Proposed UI-33.40 through UI-33.44. Start with owner decisions on posted payroll and production corrections. No runtime changes or deployment.
