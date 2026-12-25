# UI acceptance checks

UI-32.5 · Run python scripts/check_postgres.py --wallets with local mocks. Verify replay, seller scope, payment ID, currency, amount, merchant invoice, payer reference, transaction ID, timeout, concurrency, lease expiry and unchanged coverage. Hosted provider verification and activation remain separate gates.

UI-32.4 · Run python scripts/check_postgres.py --health and python scripts/check_browser.py separately. Verify anonymous, merchant and staff denial, read-only non-cached superuser results, absence of raw error and job details, missing and expired reports, counted 5xx, counter failure isolation and unchanged legacy queue diagnostics. Live operator must verify protected alert routing, cron cadence and independent backup evidence.

UI-32-03 · Use python scripts/check_postgres.py --recurring. Confirm calendar anchors, repeated cron, same-draft approval collisions, archived categories, foreign business and branch, locked periods, expired coverage, rollback and reversal. Run python scripts/check_browser.py separately. On the host, confirm the job actually runs, logs failures and only creates drafts.

UI-32-02 · Checked original rates after price settings changed, mixed sales and purchase rates, partial refunds, cross-period reversal, missing rates, branch scope, warehouse and tenant denial, API order, CSV, XLSX, PDF, print and bilingual responsive tables. See [results](UI_32_PURCHASES.md).

UI-32 · Test line discount modes together on separate items, cumulative VAT rounding, untaxed freight, replay conflicts, posting rollback, warehouse denial, cutoff and expired coverage, partial returns and reversal. See [commands and local results](UI_32_PURCHASES.md).

[UI-31 feature verification](UI_31_VERIFICATION.md) · Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed. Source tags and named test references are not evidence of individual clicks.

UI-30 · PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. See [checks and limits](UI_30_QUALITY_REVIEW.md).

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration. Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.

UI-28 · Open and scroll drawer, close and verify focus. Switch between basket, payment and product search and hit-test the links after scrolling. PostgreSQL 31 passed in 91.07s, Chrome 53 checkpoints passed including drawer focus and visible POS anchors. POS sizes 320×568, 740×360, 768×1024, 1024×768 and 1280×720. Startup, migration and 107 template checks passed.

UI-27 · Switch to Bangla on returns, load eligible stock, submit resellable and switch back on the same document. Verify CMS post type, nested errors, escaping, stable values and bound form labels. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled.

UI-26 · Run scripts/check_postgres.py --variant-ui and scripts/check_browser.py with CHROME_BIN. Verify image access, isolated subscription, selection grants, active branch and warehouse scope, zero vs absent variants, accurate on-hand and POS checkout. Confirm the customer-facing receipt and stock matrix agree after a shoe sale.

UI-25 · Run scripts/check_postgres.py --cashier-ui, then --brand-ui, then scripts/check_browser.py with CHROME_BIN. Use disposable PostgreSQL only. Verify posted stock, journal and receipt effects, duplicate checkout, customer collection, size exchange, branch denial, draft resumption, bilingual language switching, theme persistence and CMS publish/withdraw. Physical print acceptance is separate.

UI-23 · Run .venv/Scripts/python.exe scripts/check_postgres.py --demo-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN. Follow [the bilingual owner exercise](UI_23_SELF_TEST.md) in a fresh private session. Collect device class, language, independent or assisted outcomes, observed amounts and first confusion. Treat wrong totals or leakage as stop conditions. Recheck affected tasks before acceptance. No real sales, invitations or identifiers.

UI-22 · Local checks passed on disposable PostgreSQL (56 tests in 167.34s) and Chrome (45 checkpoints). Django startup, 103 templates, six error renders and JavaScript syntax passed. No migration. Physical device and assistive technology acceptance remain open under UI-09A.

- Run .venv/Scripts/python.exe scripts/check_postgres.py --polish-ui for staff navigation, tenant and warehouse scope, dashboard, reporting and onboarding. The warehouse regression checks labels, context, validation and rejection of a different business.
- Set CHROME_BIN to Chrome and run .venv/Scripts/python.exe scripts/check_browser.py. Selected workflows check document overflow at 320, 390, 768 and 1366 px. Verify the drawer, Escape, restricted menus, owner and operator workflows, synthetic composition Enter, empty task results and both chart theme transitions.
- Manually confirm business and branch renaming, Bangla keyboard candidates, screen reader announcements and tap targets on physical phones. Automated layout checks do not establish WCAG conformance.

UI-21 · Run scripts/check_postgres.py --portal-ui and scripts/check_browser.py with CHROME_BIN. Check foreign owner and staff denial, paid filter with outstanding invoice, no second payment controls during review, pre-approval receipt denial, Bangla downloads, owner preferences and support.

UI-20 · Use scripts/check_postgres.py --setup-ui and scripts/check_browser.py with CHROME_BIN. Verify language switching, preview changes, restricted features, saved branch, invalid inputs, skips, summary, revisit from 12 to 11 reviewed steps and the absence of wizard-generated sales.

UI-19 · Run scripts/check_postgres.py --staff-ui and scripts/check_browser.py with CHROME_BIN. Verify owner-only links, checked assignments, cross-branch rejection, role revocation, limited subscription visibility, staff-only tasks and confirmation dismissal at 320, 390, 768 and 1366 px.

UI-18 · Use scripts/check_postgres.py --operator-ui and scripts/check_browser.py with CHROME_BIN. Check owner denial, operator MFA, 51 tickets against a 50-row preview, business search, cancellation dismissal, private evidence, approval codes in Bangla, operator reply and currency totals.

UI-17 · Run scripts/check_postgres.py --money-ui and scripts/check_browser.py with Chrome. Verify all report routes, selected branch and dates, ledger-specific filters, invalid range, authorized exports, returns, restricted warehouses and BDT grouping. Open help and navigate to the trial balance on mobile and desktop. Check printed files on target devices separately.

UI-16 · `python scripts/check_postgres.py --money-ui` passed 46 tests in 47.54 s including balances, reversals, transfer replay, bank reconciliation and access controls. `python scripts/check_browser.py` passed 37 Chrome checkpoints including money filters, Bangla transfer direction and bank matching form. Django startup, 96 template compiles, scoped requests and JS syntax passed. Responsive widths 320, 390, 768 and 1366 px. Real statement and cash verification remain manual.

UI-15 · `python scripts/check_postgres.py --people-ui` passed 47 tests in 54.02 s. The four directory tests passed again with additional assertions for creation and invoice selection in 20.44 s. `python scripts/check_browser.py` passed 36 Chrome checkpoints including bilingual directory, balance filters, statement and supplier bill navigation. Django startup, 94 template compiles, scoped requests and JS syntax passed. Chrome widths 320, 390, 768 and 1366 px. Duplicate collection and warehouse limits verified on PostgreSQL.

UI-14 · `python scripts/check_postgres.py --inventory-ui` passed 46 tests in 86.83 s. `python scripts/check_browser.py` passed 35 Chrome checkpoints, including bilingual catalogue, narrow product form, SKU label selection, barcode and QR decoding, warehouse search and movement history. Django startup, 92 template compiles, scoped bilingual requests and Node syntax passed. Browser widths were 320, 390, 768 and 1366 px. Physical devices and printer output remain manual.

UI-13 · Local checks passed. `python scripts/check_postgres.py --report-checks` passed 73 tests. The subsequent `--purchases` run passed 3 tests including 2 overlapping cases and the new reversal and cancelled subscription test. `python scripts/check_browser.py` passed 33 Chrome checkpoints including purchasing in English and Bangla at 320, 390, 768 and 1366 px. Django startup, 90 template compiles and scoped GET checks passed.

UI-12 · `python scripts/check_postgres.py --report-checks` passed 58 tests in 126.06 s. `python scripts/check_browser.py` passed 32 Chrome checkpoints, including the English and Bangla sales list at 320, 390, 768 and 1366 px, filters, reset and selected return invoice. Django check, 88 templates, bilingual scoped GETs and Node syntax passed. No migration or deployment.

UI-11 · POS frontend locally verified. 56 PostgreSQL tests passed after changes, 31 Chrome checkpoints passed on rerun, 87 templates compiled, bilingual workspace and scoped access checks passed. No migrations. See [progress](../PROGRESS.md). Exercises include quantity changes, filling cash and bank payments, due guidance, F2/F4, empty search recovery, resume, split checkout, receipt PDFs and shift cancellation then approval.

UI-10 · Local verification on 21 December 2026. `python scripts/check_postgres.py --overview` passed 30 tests in 60.60 s, including cross-tenant, branch, cancellation, empty stock and prior-day comparison cases. `python scripts/check_browser.py` produced 30 Chrome PASS messages including bilingual dashboard, saved limits, chart and receipt navigation. Checks covered 320, 390, 768 and 1366 px. Django check, migration drift, pending migration and both JS syntax checks passed.

Each stage uses check, template loader, anonymous home/login/workspace/platform and read-only owner requests across five pages in en and bn. Review layout breakpoints and actual Chrome separately. Preserve field names, POST controls and form errors.

Release verification requires scoped stock, financial and subscription tests on PostgreSQL plus browser smoke. Check real shop usability separately with consent. Include shoe setup, variation purchase, cashier partial sale, size exchange, rent, reports, collections, admin renewal, denied staff and foreign tenant. Check keyboard, 320px, tablet, dark mode, large type, screen reader, printed paper and cheap Android. Automated coverage alone cannot close manual acceptance.

## Results • 21 December 2026

Windows local, PostgreSQL only. Baseline 77 release checks passed in 107.47 s. Django startup and stage render results are in [the plan](IMPLEMENTATION_PLAN.md). No migration changes detected or pending on the demo. Final local probes compiled 85 HTML templates. Five owner pages across en and bn, key anchor assertions, anonymous guards and six error renders passed. An in-memory POS-only membership showed no financial or platform actions. Tenant resolution rejected the unregistered user. The initial probe used an unsaved membership without a key, which Django correctly rejected. Retested with an isolated synthetic key under SET TRANSACTION READ ONLY.

- During implementation, scripts/check_postgres.py --audit --rollback passed 280 tests in 331.00 s on a fresh cluster. Restored ledger and inventory, matched private image hash, prior-version reads, eight cron commands, redaction, static collection, HTTPS redirect and Passenger import passed. security.W005 and security.W021 remain host-dependent. Final --release-gates passed 77 tests in 131.67 s after mobile, language and POS polish. These are overlapping suites. The 280-test run preceded the last presentation changes.
- Chrome initially passed all 25 existing scenarios. Supplemental layout probes found 330px content at 320px from the empty trend canvas. After constraining the canvas and hiding it when empty, all 16 width assertions passed for home in English and Bangla, POS and report at 320, 390, 768 and 1366 CSS pixels. Inspected synthetic desktop and mobile home previews. Temporary QA runs initially failed on module resolution and a top-level JS return in the harness. Fixed the harness and reran. Browser suite now includes task search, tour opening, drawer state, date control, posted cash, Chart.js dataset and 30-day selection checks. These sample screens do not establish site-wide accessibility.
- Manual testing remains required for installed devices, physical printers, accessibility technology and first-time user comprehension. No pilot customers.

|Scenario|Evidence|Still needed|
|---|---|---|
|Shoe setup, product sizes and colours|test_business_simulation.test_cycle exercises six sectors including shoe sizes 42 and 40. Chrome registration, onboarding and catalogue paths|One observed first-time operator through every shoe step|
|Cashier checkout, partial payment, exchange|Simulation and POS and correction tests cover stock, tenders and linked exchange. Chrome hold/resume, split tender, change, PDF sizes, refund review|Observe size exchange and partial credit in one mobile session|
|Purchase, rent, collection, daily figures|Simulation checks supplier settlement, rent expense, 12 collection, 10 due, per-journal balance, stock totals, profit and assets. Chrome covers procurement, posted expense, chart and report|Compare printed register with a real shift|
|Admin, staff and tenant boundaries|Chrome owner invoice, independent verification, scoped branches and foreign switch rejection. PostgreSQL tenant, warehouse, policy, concurrency and permission tests|Independent review and role-by-role customer validation|

Reproduce in PowerShell with the repository virtual environment and PostgreSQL tools on PATH. Set CHROME_BIN to installed Chrome. Use the project's existing Node and QR test dependency. The browser suite uses synthetic accounts only.

```powershell
.\.venv\Scripts\python.exe scripts/check_postgres.py --audit --rollback
.\.venv\Scripts\python.exe scripts/check_postgres.py --release-gates
.\.venv\Scripts\python.exe scripts/check_browser.py
```

Final scripts/browser_smoke.mjs run through scripts/check_browser.py exited successfully with 27 Chrome PASS messages. The original 25 flows and both new groups ran against a disposable storefront. The local preview on 127.0.0.1:8001 returned HTTP 200 on /, redirected anonymous /app/ and /platform/ to login, and denied anonymous warehouse API access with 403. Existing port 8000 was left running because two established connections were present.
