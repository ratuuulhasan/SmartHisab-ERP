# Project status · 2026-12-25

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY.

UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY.

UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY.

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY.

UI-33.32 · 30 December 2026 · [Backup and monitoring](UI_33_BACKUP_MONITORING.md). Local archive 236602bbb06b from 55891fb. Monitoring 92 passed, snapshot and legacy restore 20 passed each. F03 blocked, F10 partial, 39.3 and 08.2 open. Pilot HOLD. Commercial release NOT READY.

UI-33.31 · 30 December 2026 · [Local hosting review](UI_33_HOSTING_CAPACITY.md). Archive a984dc052121 from d75cce1, 52 assets matched, 30 deployment tests passed, 800 local requests without HTTP errors. No authorized host. F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY.

UI-33.30 · 30 December 2026 · [Device and receipt preparation](UI_33_DEVICE_ACCEPTANCE.md) passed 40 PostgreSQL tests and 76 Chrome checkpoints on rerun. Local scope only. Physical devices, printer and first-time participant evidence still outstanding. Pilot HOLD, commercial release NOT READY.

UI-33.29 · 30 December 2026 · [Navigation review](UI_33_NAVIGATION.md) passed 78 PostgreSQL tests and 75 Chrome checkpoints with a 420 s suite watchdog after two 240 s timeouts. Fixed public menu focus on resize. Both CMS destination tags and six bilingual role walks verified. F13 and F14 remain partial. Pilot HOLD, release NOT READY.

UI-33.28 · 29 December 2026 · [Two-day reconciliation](UI_33_FINANCE_CLOSE.md) matched. PostgreSQL finance suite 88 passed in 250.18 s. Expanded case rerun individually passed in 84.47 s. No Django issues or migration drift. F07 independent sign-off outstanding. Pilot HOLD, release NOT READY.

UI-33.27 · 28 December 2026 · [Local access review](UI_33_ACCESS_REVIEW.md) passed 125 tests in 162.94 s. No Django check issues or migration drift. Independent P22-08-R1A and hosted verification pending. Pilot HOLD, release NOT READY.

UI-33.26 · 28 December 2026 · [Commercial review](UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment. Next P22-08-R1A independent security review.

UI-33.25 · 28 December 2026 · [Local practice session](UI_33_DEVICE_SESSION.md) ready. 59 tests passed, 74 Chrome checkpoints passed and two synthetic HTTP registrations verified English and Bangla. D.3 and 38.3 still require human and physical device evidence. Pilot HOLD, release NOT READY.

UI-33.24 · 28 December 2026 · [Manual billing review](UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY. Proposed UI-33.25 · prepare a supervised physical device and first-owner acceptance session against an isolated test shop, subject to participant and device availability.

UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY. Proposed UI-33.24 · F02 local manual subscription payment reconciliation and first-release control evidence. No live provider calls.

UI-33.22 · 28 December 2026 · [Local hosting review](UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY. Proposed UI-33.23 · F03 local encrypted backup and recovery readiness review. No hosted actions.

UI-33.21 · 28 December 2026 · [Local F11 review](UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY. Proposed UI-33.22 · F01 review of production configuration and staging prerequisites, local only.

UI-33.20 · 27 December 2026 · [Finance review](UI_33_FINANCE_REVIEW.md) passed 87 tests in 73.13 s on disposable PostgreSQL. Fifteen vouchers, stock, open items and reports reconciled locally. Django checks clear, no migration drift. F07 independent finance sign-off pending. Pilot HOLD, release NOT READY. Proposed UI-33.21 · F11 local API pagination, access revocation and export performance evidence. No hosted load tests.

UI-33.19 · 27 December 2026 · [Owner export](UI_33_OWNER_PORTABILITY.md) adds four tenant-scoped projections and bilingual privacy guidance. Disposable PostgreSQL --export-review passed 82 tests in 84.58 s. Django checks clear, no migration drift. P22-08-R1A independent review remains open. Pilot HOLD, release NOT READY. Next proposed UI-33.20 · prepare F07 finance review with independent expected amounts for purchases, VAT, landed cost, returns, payment fees and recurring expenses.

UI-33.18 · 2026-12-27 · [Export review pack](UI_33_EXPORT_REVIEW.md) prepared. Disposable PostgreSQL passed 46 tests in 60.51 s, including separate-connection owner revocation and schema drift checks. Django checks clear. No migration changes. P22-08-R1A remains open. Pilot HOLD, commercial release NOT READY.

UI-33.17 · 2026-12-27 · [First release scope](UI_33_RELEASE_ROADMAP.md) recorded. Simulation-off now blocks subscription sandbox discovery, callbacks, queue and worker even with stale settings. Disposable PostgreSQL --release-scope passed 81 tests in 89.95 s. Django checks clean, no migration drift. Pilot HOLD, release NOT READY. Of 11 open UI criteria, 38.2 accepted locally, 5 required and 5 deferred.

UI-33-16 · 2026-12-27 · First-owner local acceptance and manual preparation complete. Disposable PostgreSQL 59 passed in 200.42s, Django clean, no migration drift. Chrome 74 checkpoints plus independent receipt, inventory and journal checks. D.3 requires observation of an actual first-time owner. 11 original partials open. Release NOT READY. Next proposed UI-33.17 · confirm release scope for the 11 open criteria and identify available external evidence. Do not close D.3 or 38.3 from automated checks.

UI-33-15 · 2026-12-27 · Local language guard checks passed. PostgreSQL 92 passed in 120.51s. Chrome 73 checkpoints including touch and keyboard cancellation, focus, discard and empty deposit history. No migration. 38.3 still requires physical Android and shop laptop evidence. 11 original partials open. Release NOT READY. Next record real device results. Proposed UI-33.16 · D.3 observe first-time owner setup in an isolated test shop.

UI-33-14 · 2026-12-26 · 25.3 manual card and wallet controls verified locally. Disposable PostgreSQL 73 passed in 66.00s including concurrent confirmation and schema round trip. Chrome 72 checkpoints including separate card and bank controls. Django clean, no migration drift. Inventory 1587 controls, 148 routes, 121 models. 11 original partials open. Release NOT READY. Next proposed UI-33.15 · 38.3 verify language switching and validation on physical Android and shop laptop. 38.2 currency scope still awaits confirmation.

UI-33-13 · 2026-12-26 · BDT and Dhaka midnight behavior verified locally. PostgreSQL 58 passed in 80.86s, Chrome 71 checkpoints, Django clean, no migration. 38.2 remains open pending owner confirmation of release scope. 12 original partials open. Release NOT READY. Next confirm 38.2 before changing currency or cutoff policies. Proposed UI-33.14 · 25.3 decide whether card settlement needs a separate account.

UI-33-12 · 2026-12-26 · Local WooCommerce verification complete. PostgreSQL 30 passed in 34.40s, Django check clean, no migration drift. Variable orders without a variation now require review. 33.1 and 33.2 remain blocked on real transport and an authorized isolated store. 12 original partials open. Release NOT READY. Next proposed UI-33.13 · 38.2 confirm whether the BDT and Asia/Dhaka scope remains sufficient. No change to currency or financial cutoffs authorized.

UI-33-11 · 2026-12-26 · 30.3 customer history verified locally. Disposable PostgreSQL 60 passed in 65.91s. Django checks clean, no migration drift. Chrome 70 checkpoints including bilingual history at four widths. Inventory 1565 controls, 147 routes, 121 models. 12 of 20 UI-33 original partials remain open. Release NOT READY. Next proposed UI-33.12 · 33.1 / 33.2 WooCommerce round trips require an authorized isolated store. Hosted recovery, merchant and pilot evidence remain outstanding.

UI-33-10 · 2026-12-26 · I.3 monthly retention verified locally. PostgreSQL 56 passed in 82.84s. Four queries for the monthly calculation in the fixture. Django check clean, no migration drift. Chrome 69 checkpoints including bilingual retention tables. Inventory 1551 controls, 146 routes, 121 models. Historical accuracy depends on recorded events. Release NOT READY. Next proposed UI-33.11 / 30.3 define permitted customer timeline events, consent and branch scope.

UI-33-09 · 2026-12-26 · Guided setup return verified locally. PostgreSQL 59 passed in 91.52s. Django check clean, no migration drift. Chrome 68 checkpoints including the Bangla product and opening round trip. Inventory 1550 controls, 146 routes, 121 models. D.3 remains partial until observed with a first-time owner. Release NOT READY. Next proposed UI-33.10 / I.3 clarify subscription churn, suspension and reactivation across month boundaries before changing metrics.

UI-33-08 · 2026-12-26 · Local bilingual validation and language-switch guards. PostgreSQL 84 passed in 89.18s, Django check clean and no migration drift. Chrome first timed out at 240s waiting for the confirmation. Enabled Page events earlier in the probe and passed 67 checkpoints including 360px Bangla due collection and English adjustment cancellation. Inventory 1545 controls, 146 routes, 121 models. 38.3 remains partial pending physical devices. Release NOT READY. Next proposed UI-33.9 / D.3 owner onboarding, product and stock return paths. Real owner acceptance remains separate.

UI-33-07 · 2026-12-26 · Operator-only provider indicators verified locally for 07.3. PostgreSQL 27 passed in 92.00s. Django check clean and no migration drift. Chrome 65 checkpoints including English and Bangla provider settings. Inventory 1541 controls, 146 routes and 121 models. No live service validation. Release NOT READY. Next proposed UI-33.8 / 38.3 bilingual validation and language switching. Device acceptance needs real devices.

UI-33-06 · 2026-12-26 · 22.3 verified locally. Damage and expiry adjustments use explicit tracked lots and existing approval, stock and journal controls. PostgreSQL 55 passed in 136.60s. Django check clean and no migration drift. Chrome 64 checkpoints including adjustment choices. UI inventory 1541 controls, 146 routes and 121 models. No migration. Release NOT READY. Next proposed UI-33.7 / 07.3 operator configuration status without secret values. Await scope approval.

UI-33-05 · 2026-12-26 · Manual bKash and Nagad shop ledger verified locally for 25.3. PostgreSQL 66 passed in 160.60s including duplicate requests, cashier restrictions, owner approval, fee, refund and withdrawal checks. Django check clean, no migration drift. Chrome 63 checkpoints including wallet input validation and Cash reset. Inventory 1537 controls, 146 routes and 121 models. Card remains under Bank. Live merchant settlement and hosting unverified. Release NOT READY. Next proposed UI-33.6 / 22.3 structured damage and expiry adjustments. Await authorization.

UI-33-04 · 2026-12-25 · 08.2 local correlation and monitoring verified. PostgreSQL suite 83 passed in 221.26s. Separate production stderr check 1 passed in 1.54s. Django check clean and no migration drift. Hosted alert delivery and log retention remain unverified. Next proposed UI-33.5 / 25.3 define shop wallet settlement, fees and returns before ledger work. [Runbook](UI_33_MONITORING.md). Release NOT READY.

UI-33-03 · 2026-12-25 · 39.3 local drill passed. 127 tables, 118 sequences, two private files and four binary image stores reconciled. Backup 5.503 s, cutoff age 9.415 s, restore 7.812 s, through validation 24.652 s. Nine tests passed in 70.43s. Django checks clean, no migration drift. Hosted 39.3 and J.2 blocked. Next proposed UI-33.4 / 08.2 local audit correlation and monitoring coverage. [Local results](UI_33_RECOVERY.md). Release NOT READY.

UI-33-02 · 2026-12-25 · 06.3 scoped maintenance checks verified locally. Four local criteria and 16 remaining in the original 20. PostgreSQL 94 passed in 116.42s. Django checks clean and no migration drift. Chrome 62 regression checkpoints passed. Maintenance assertions were exercised by Django tests. [Operator checklist](UI_33_MAINTENANCE.md). Next proposed UI-33.3 / 39.3 private media and database recovery drill using isolated fixtures. Hosted proof still blocked. Release NOT READY.

UI-33 · 2026-12-25 · [UI-33 partial feature review](UI_33_PARTIALS.md). Three local criteria met including prior 01.3. Seventeen remain open. PostgreSQL 32 passed in 37.24s, Django check clean, no migration drift. Chrome passed 62 checkpoints including the posted overview at 320, 390, 768 and 1366 px. Inventory validated 1504 controls, 145 routes and 119 models. Pilot HOLD, release NOT READY.

UI-32-05 · 2026-12-25 · F.3 partial. python scripts/check_postgres.py --wallets passed 37 tests in 46.72s on disposable PostgreSQL, including concurrent execution, expired leases, credential changes, replay, mismatches, timeout recovery, normalized Nagad fixture and manual billing. Django system check passed, no migration drift. UI inventory verified. Local mocks only. No merchant, live host, provider, pilot or commercial release verification. [Evidence and pending requirements](UI_32_GATEWAYS.md). Commercial release NOT READY.

UI-32-04 · 2026-12-25 · 08.3 verified locally. python scripts/check_postgres.py --health passed 24 tests in 98.42s. No migration drift or Django check errors. python scripts/check_browser.py passed 61 Chrome checkpoints, including the private platform health and missing evidence workflow in English and Bangla (320, 390, 768 and 1366 px). UI inventory passed with 1504 controls, 144 routes and 118 models. No hosting, backup, external alert delivery, pilot or release approval. [Operations](UI_32_HEALTH.md). Commercial release remains NOT READY.

UI-32-03 · 2026-12-25 · 26.3 verified locally for monthly bills. python scripts/check_postgres.py --recurring passed all 10 tests in 65.90s, including concurrent scheduling and approval. No Django check errors or migration drift. python scripts/check_browser.py passed 60 Chrome checkpoints including owner creation, approval of BDT 47.50 against a BDT 50 estimate, and bilingual history. The browser run began before the final database guards. Final guards verified by PostgreSQL tests and an isolated upgrade. python -m scripts.ui_inventory --check passed (1496 controls, 143 routes, 117 models). No live Cron, payment, pilot or release approval. [Owner guide](UI_32_RECURRING.md). Commercial release remains NOT READY.

UI-32-02 · 2026-12-25. 29.3 completed locally for recorded VAT rates. PostgreSQL 13 focused tests passed in 116.61s and 41 related accounting/report tests passed in 195.81s (42 deselected). Chrome standalone 59 checkpoints passed including English and Bangla at 320, 390, 768 and 1366 px. Django check, migration drift and UI inventory clean. No schema changes. No statutory, pilot or release approval. [Report guide](UI_32_PURCHASES.md).

UI-32-01 · 17.3 verified locally. 29.3 extended in UI-32-02. 77 PostgreSQL tests, 58 Chrome checkpoints and inventory check passed. trading.0008_purchase_terms applied only on isolated databases. [Implementation and evidence](UI_32_PURCHASES.md). Pilot HOLD and commercial release NOT READY.

[UI-31 feature verification](UI_31_VERIFICATION.md) · 150 checks across 40 modules and 10 site/portal areas. 113 verified locally, 20 partial, 5 missing, 8 unverified, 4 excluded by scope. Local preview http://127.0.0.1:8013/. Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. Read [UI-30 review](UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration. Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.

UI-28 · Mobile and tablet layout. Drawer through 1100px, reachable close button and compact low-height header. POS uses counter width for layout and keeps Products, Cart and Payment links below the bar. Return fieldsets, keyboard scrolling for import, industry and CMS tables, and touch sizing improved. No business rules, database or permission changes. PostgreSQL 31 passed in 91.07s, Chrome 53 checkpoints passed including drawer focus and visible POS anchors. POS sizes 320×568, 740×360, 768×1024, 1024×768 and 1280×720. Startup, migration and 107 template checks passed. Local http://127.0.0.1:8011/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-29 physical device and cashier usability checks await approval.

UI-27 · Secondary forms and shop language. 23 templates cover returns, exchanges, stock counts, shift differences, industry operations, money, password reset, support, offers, sales leads and website editing. Fixed text and selected validation messages use the current interface language. Browser options retain original codes. No migration, accounting, permission or URL changes. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled. Local http://127.0.0.1:8010/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --language-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-28 mobile and tablet usability review awaits authorization.

UI-26 · Verified locally. POS displays authorized product photos, independent option filters and register stock. Product detail shows a warehouse-filtered matrix, with a flat SKU view for other combinations. No migration or deployment. Physical phone and live cashier acceptance remain pending.

PostgreSQL --variant-ui passed 31 tests in 79.67s. Chrome rerun passed 50 checkpoints after guarding document readiness in the billing test. Verified 4 to 3 pairs after a size 42 sale, including 1 pair left in the selected SKU. Django check, migrate --check, 107 templates and JS syntax passed. Earlier test fixture attempted to rewrite a published edition. Replaced it with a separate limited trial without changing protection.

Local preview http://127.0.0.1:8009/app/ · Products → Stock by option, or open a POS shift. Repeat with .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN set. Next proposed task UI-27 is secondary Bangla translations and simpler wording.

### Earlier UI-25 verification

UI-25 · Cashier and shared navigation verified locally. Disposable PostgreSQL --cashier-ui passed 21 tests in 87.82s and --brand-ui passed 22 in 93.42s. Chrome passed 49 checkpoints on rerun. A draft test initially set input values without dispatching the input event. Corrected the harness and verified the payment and receipt. Django startup, 106 templates, six error renders, role checks and Node syntax passed. Follow-up login label verified via bilingual Django GETs and a narrow Chrome screenshot. No migration, live deployment or customer acceptance.

Preview http://127.0.0.1:8008/ with /app/ and /platform/. Use the new port because earlier previews keep old code. Refresh templates, workers and static assets together when authorized. UI-26 proposed next for private product images and stock by size and color. UI-09A device and operator evidence remains pending.

### Previous login policy change

AUTH-01 · Optional MFA for staff and platform administrators verified locally. Active membership policy or an enrolled factor still requires verification. Password-only operator accounts carry higher risk. PostgreSQL --mfa passed 27 tests in 150.66s. Chrome passed 47 checkpoints including direct operator login then voluntary enrollment. No schema change or live deployment. Use http://127.0.0.1:8007/accounts/login/?next=/platform/ for the updated local demo. Older workers retain previous code. Reauthenticate after privilege changes. Review operator protection under F05 before live use.

UI-24 · Public website logo and favicon verified locally. PostgreSQL --brand-ui passed 22 tests in 39.10s. Chrome loaded the mark and referenced the SVG icon in English and Bangla at 320, 390, 768 and 1366 px. Published CMS overrides and withdrawal tested. Preview http://127.0.0.1:8006/ · no migration or deployment. UI-23 owner reports finishing the demo, with no per-step or staff evidence. See [remaining work](REMAINING_WORK.md). UI-25 cashier workflow proposed.

### Earlier UI-23 preparation

UI-23 · In progress. Owner selected self-test first. Seven disposable PostgreSQL tests passed in 31.81s and Chrome rerun passed 46 checkpoints including the bilingual shoe demo, quantity guard, keyboard sale, second product, stock, reset and end. Bangla demo overflow checked at 320, 390, 768 and 1366 px. No migration. No observed participant results or release approval.

Next step · Use [the exercise](UI_23_SELF_TEST.md) on http://127.0.0.1:8005/demo/ in a private window. Record voluntary A–E feedback before deciding fixes. Existing 8004 left running. UI-09A staff and physical device checks remain pending.

UI-22 · Local checks passed on disposable PostgreSQL (56 tests in 167.34s) and Chrome (45 checkpoints). Django startup, 103 templates, six error renders and JavaScript syntax passed. No migration. Physical device and assistive technology acceptance remain open under UI-09A.

Local preview refreshed at http://127.0.0.1:8004/app/. Public home returned 200, anonymous workspace and operator routes reached login, and anonymous warehouse API returned 403.

UI-21 verified locally · Final disposable PostgreSQL --portal-ui run passed 50 tests in 179.77s. Chrome passed 43 checkpoints, including plan selection, the Bangla portal, payment and filtered history at 320, 390, 768 and 1366 px. Django startup, 103 templates and Node syntax passed. No migration or live deployment. Live providers and commercial acceptance remain unverified.

UI-20 verified locally · PostgreSQL --setup-ui passed 25 tests in 66.20s including the six-business simulation. Chrome passed 42 checkpoints including dynamic previews, first-sale warning, Bangla summary, pause and revisit counts. Setup previews and summary were checked at 320, 390, 768 and 1366 px. Django startup, 100 templates and Node syntax passed. No migration or deployment. Commercial gates remain unchanged. Proposed UI-21 customer billing and support experience.

UI-19 verified locally · PostgreSQL --staff-ui passed 49 tests in 40.51s with an independent limited plan. Chrome passed 41 checkpoints including owner access forms, location choices, confirmation dismissal and restricted staff navigation at four widths. Django check, 100 templates and JavaScript syntax passed. No migration or deployment. Actual staff usability acceptance remains open. UI-20 guided onboarding and industry setup proposed.

UI-18 verified locally · Platform dashboard, business directory, payment decisions, subscription analytics and ticket navigation. Final disposable PostgreSQL --operator-ui suite passed 42 tests in 137.85s. Chrome passed 39 checkpoints including MFA, Bangla business search, cancellation dismissal, settlement, support and analytics. Tested responsive widths of 320, 390, 768 and 1366 px. Django system check, 97 template compiles and Node syntax checks passed. No migrations or deployment. Real settlement, hosting and commercial acceptance remain separate. UI-19 staff and role workspaces proposed.

UI-17 completed locally · All 17 report types rendered on PostgreSQL. 47 tests passed (52.18s) and 38 Chrome checkpoints passed, including help, dates, trial balance, scoped export link and viewport checks at 320, 390, 768 and 1366 px. Django checks, 97 templates and Node syntax checks passed. No migration. Commercial gates unchanged. UI-18 platform administration proposed.

UI-16 · `python scripts/check_postgres.py --money-ui` passed 46 tests in 47.54 s including balances, reversals, transfer replay, bank reconciliation and access controls. `python scripts/check_browser.py` passed 37 Chrome checkpoints including money filters, Bangla transfer direction and bank matching form. Django startup, 96 template compiles, scoped requests and JS syntax passed. No migration or deployment. UI-17 proposed only. Release holds remain.

UI-15 · `python scripts/check_postgres.py --people-ui` passed 47 tests in 54.02 s. The four directory tests passed again with additional assertions for creation and invoice selection in 20.44 s. `python scripts/check_browser.py` passed 36 Chrome checkpoints including bilingual directory, balance filters, statement and supplier bill navigation. Django startup, 94 template compiles, scoped requests and JS syntax passed. No migration or deployment. Release holds remain. UI-16 proposed only.

UI-14 · `python scripts/check_postgres.py --inventory-ui` passed 46 tests in 86.83 s. `python scripts/check_browser.py` passed 35 Chrome checkpoints, including bilingual catalogue, narrow product form, SKU label selection, barcode and QR decoding, warehouse search and movement history. Django startup, 92 template compiles, scoped bilingual requests and Node syntax passed. No migration or deployment. UI-15 proposed only. Release holds remain.

UI-13 · Local checks passed. `python scripts/check_postgres.py --report-checks` passed 73 tests. The subsequent `--purchases` run passed 3 tests including 2 overlapping cases and the new reversal and cancelled subscription test. `python scripts/check_browser.py` passed 33 Chrome checkpoints including purchasing in English and Bangla at 320, 390, 768 and 1366 px. Django startup, 90 template compiles and scoped GET checks passed. No migration. UI-14 proposed only. Release holds remain.

UI-12 · `python scripts/check_postgres.py --report-checks` passed 58 tests in 126.06 s. `python scripts/check_browser.py` passed 32 Chrome checkpoints, including the English and Bangla sales list at 320, 390, 768 and 1366 px, filters, reset and selected return invoice. Django check, 88 templates, bilingual scoped GETs and Node syntax passed. No migration or deployment. See [progress](../PROGRESS.md). UI-13 proposed only. Release remains on hold.

UI-11 · POS frontend locally verified. 56 PostgreSQL tests passed after changes, 31 Chrome checkpoints passed on rerun, 87 templates compiled, bilingual workspace and scoped access checks passed. No migrations. See [progress](../PROGRESS.md). UI-12 proposed only. Commercial release remains on hold.

UI-10 · Local verification on 21 December 2026. `python scripts/check_postgres.py --overview` passed 30 tests in 60.60 s, including cross-tenant, branch, cancellation, empty stock and prior-day comparison cases. `python scripts/check_browser.py` produced 30 Chrome PASS messages including bilingual dashboard, saved limits, chart and receipt navigation. Checks covered 320, 390, 768 and 1366 px. Django check, migration drift, pending migration and both JS syntax checks passed. Only the loopback demo received trading.0007. Prior release holds remain.

Retail UI 0–8 · Local implementation and regression review. See [stage log](IMPLEMENTATION_PLAN.md), [matrix](FEATURE_MATRIX.md) and [verification](TESTING_CHECKLIST.md). Shared workspace and operator shell, guide, scoped task search, posted dashboard, POS and accounting screens updated. No schema changes. UI-09 shared components and navigation implemented locally. See [latest evidence](../PROGRESS.md). UI-09A still needs live device, translation and first-time operator acceptance. All release conditions below still apply.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap.

Next P22-08-R1A needs independent export and access review. P22-09H needs an authorized staging target. Keep P22-10P blocked until all [entry conditions](pilot/ACCEPTANCE.md) and business-specific approvals are recorded. Stop within Phase 22.

## Pre-fix assessment

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

Preparation complete. P22-10P real execution blocked. Next P22-08-R1, followed by independent review and authorized P22-09H verification.

## Historical status through 22.9

P22-09 · 21 December 2026 · **Local staging preparation verified. Hosted staging blocked. Commercial release NOT READY.** The owner confirmed there is no cPanel staging host and requested local work only. No remote deployment, customer data, pilot or production changes.

PostgreSQL regression passed 280 tests in 290.14 s and Chrome passed 25 scenarios. Release gates separately returned 69 passed and 2 failed in 96.59 s. P22-08-R1 remains High P0 under F03 and F05. W005 and W021 remain. No migration drift.

See [22.9 staging report](PHASE_22_9_STAGING.md). The local archive passed separate TLS and role checks. P22-09 local scope complete. P22-09H is blocked on infrastructure and separate target authorization. P22-08-R1 remains the next remediation priority. Hold at 22.9.

## Historical status through 22.8

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

PostgreSQL regression passed 280 tests in 615.62 s. Chrome passed 25 scenarios. Separate release gates failed with 69 passed and 2 failed in 206.67 s. No migration drift. W005 and W021 remain.

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

P22-08 review complete. No application or schema change. Stop at Phase 22.8. Next remediation task P22-08-R1 requires separate scope. No production deployment, pilot or commercial approval.

## Earlier status · 22.7

P22-07 · 21 December 2026 · **Local regression complete. Commercial release NOT READY.** [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). PostgreSQL passed 280 tests in 672.06 s, including the five new cases. The separate accounting run passed 24 tests with migration round trip. Chrome passed 25 scenarios. No migration drift. W005 and W021 remain.

P22-07-R1 verified. No new migration, failed final test or dependency change. F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7. Next open prerequisite remains P22-06A, independently reviewed F05 staging verification with explicit authorization.

## Historical status through 22.6

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

Current P22-06 remains in progress. Local F12 work and demo migration through trading.0006 and industry.0004 verified. No failed tests in the final runs. No external approvals inferred. Next P22-06A requires authorized staging for independent F05 isolation, session revocation and cache tests. Stop at 22.6.

## Prior checkpoints

P22-05 · [Performance](PERFORMANCE_REPORT.md) measured locally from 68ead02. Average SQL per request fell from 20.2 to 15.6. With ten active slots and 100 queued or active sessions, p95 fell from 9122.0 to 8312.4 ms. Ten-session results varied. F11 High P0 remains open. PostgreSQL passed 261 tests in 283.35s, including 56 focused checks also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger import, HTTPS redirect, static assets and log redaction passed locally. No migration drift. HSTS warnings W005 and W021 await domain review. No migration. All 13 parent findings remain open, including seven P0. **NOT READY**. Stop at 22.5 pending P22-05H.

P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) verified locally. PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. F07 High P0 remains open for finance rules and independent sign-off. Demo migrated through accounting.0003. **NOT READY**. Stop at 22.4 pending P22-04F.

P22-03 · Phase 22.3 complete locally. **NOT READY**. [MFA](MFA.md) enabled for staff, superusers and enrolled or policy-bound accounts. Local demo migrated through authentication.0002_mfa. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. F05 remains open for hosted proxy, session and independent acceptance. See [handover](HANDOVER.md). Stop until the next instruction.

P22-02 · Phase 22.2 complete locally. **NOT READY**. [Warehouse controls](WAREHOUSE_ACCESS.md) and migration tenants.0005 applied to the local demo. Final local checks passed 231 PostgreSQL tests in 244.79 seconds, including the 22 focused tests also run separately, and 23 Chrome workflows. [Handover](HANDOVER.md) records initial failures and fixes. All 13 parent findings remain open, including F05 MFA and hosted verification. Stop pending further instruction.

P22-01 · Phase 22.1 inventory complete. **NOT READY**. [Resolution plan](PHASE_22_ISSUE_TRACKER.md) covers 13 open findings, including seven P0 gates. No application or migration changes. Staging blocked and real pilot pending. Await next instruction for P16-08.

P21-R01 · Recovery verified at 5f06285. **NOT READY**. The stopped loopback demo is available again. No migration or application repair was needed. 223 tests passed in 283.79 seconds and 23 Chrome workflows passed. Restore, eight cron commands, prior-code rollback reads, Passenger, HTTPS redirect, static assets and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain pending domain review. See [handover](HANDOVER.md). P21-02 remains blocked by 13 findings including seven P0 gates. Next action is owner agreement on P16-08 before changing warehouse permissions.

P21-01 · 2026-12-14 · **NOT READY**. [Commercial release review](COMMERCIAL_RELEASE_REPORT.md) prepared for internal package 1.0.0-rc.3. Local regression passed 223 PostgreSQL tests and 23 Chrome workflows. Deployment checks retain W005 and W021. No application or schema change. [Thirteen parent findings](FINAL_KNOWN_ISSUES.md) remain open, seven at P0. No professional legal approval or real pilot acceptance was documented. Next P16-08 under F05. No tag, public release or deployment.

P20-01 · 2026-12-14 · [Controlled pilot preparation](PILOT_TEST_PLAN.md) documented. **HOLD**. No real customer testing, deployment, customer data import or pilot approval. Local PostgreSQL regression passed 223 tests and Chrome passed 23 synthetic workflows. No application change or migration. [Thirteen open items](pilot/FINDINGS.md) include seven P0 gates. Next P16-08 requires an approved warehouse access matrix and revocation tests.

P18-01 · 2026-12-14 · Local hardening checks complete. **NOT READY**. [Security review](SECURITY_AUDIT.md) and [load measurements](PERFORMANCE_REPORT.md) record 223 PostgreSQL tests and 23 Chrome workflows passed. Both measured runs completed 800 requests each with zero HTTP errors after fixing benchmark connection retention. Updated 100-client p95 was 5.75 s with ten processing slots. W005 and W021 remain. All 13 open audit items including seven P0 gates carry forward. Next P16-08 requires the warehouse grant matrix and revocation tests. Trading 0005 is applied and valid locally. No migration drift or hosted deployment.

## Phase 17 · Local business acceptance

P17-01 completed on isolated PostgreSQL. [Six-business simulation](BUSINESS_SIMULATION_REPORT.md) matched 110 journals, 236 pairs, stock, subledgers, profit and balance sheets. All 30 foreign invoice substitutions returned 404. Full regression passed 219 tests in 183.98 seconds. Chrome passed 23 workflows. No runtime changes or migrations. Commercial release remains NOT READY with 13 open audit items including seven P0 gates. Next pending work is P16-08 warehouse access rules and revocation tests.

## Phase 16 · NOT READY · 2026-12-13

F04 and F06 passed local acceptance. 13 of 15 audit items remain open, including seven P0 gates. F05, F07, F08, F10 and F11 have partial fixes. Earlier status and next-step entries below are historical.

218 PostgreSQL tests and 23 Chrome workflows passed after P16-07. No migration drift. The isolated restore ran eight cron commands and prior Phase 12 code read restored invoice and stock. Passenger import, redirect and static checks passed locally. W005 and W021 remain pending domain review. Django check, migrate --check and pip check passed on the local demo environment.

P0 dependencies remain for F01 authorized staging, offers, localized policies and delivery, F02 verified provider settlement and sync, F03 complete tenant portability and encrypted media recovery, F05 warehouse controls, privileged sessions and proxy tests, F07 finance-approved VAT, landed costs, tenders and expense approval, F11 load budgets and external API access, F15 independent sign-off. F08–F10 and F12–F14 retain the sales, reporting, observability, industry, device and control coverage listed in the register.

Next P16-08 under F05. Agree the warehouse access matrix, including unassigned staff, existing grants, transfers and owner access. Verify revocation across branch views, APIs, exports and queued jobs. Do not deploy or enroll customers.

P16-07 · Label estimated churn and explain missing suspension history. 218 PostgreSQL tests passed in 206.13s and 23 Chrome workflows passed. No migration. Correlation, job alerts and platform load tests remain open. Next P16-08 warehouse access matrix. Commercial release remains blocked.

P16-06 · Separate POS receipt permission and distinguish invoicing from delivery. Applied tenants.0004 locally. 218 PostgreSQL tests and 23 Chrome workflows passed. Existing seller rights preserved. Three paper formats enforce revocation. No new shipment workflow. Hosted controls and real printers remain unverified. Next P16-07 disclose churn limitations. Commercial release remains blocked.

P16-05 · Owner-approved customer group pricing through POS and returns. Applied trading.0004 locally. 46 PostgreSQL tests passed including cross-business rejection, staff denial, minimum, branch, quantity, promotion, stale total and original refund after reassignment. First run had one stale fixture write, corrected without relaxing validation. Next P16-06 receipt access. Commercial release remains blocked.

P16-04 · Meter one unit per successful new POS sale across branches per coverage term. 54 PostgreSQL tests passed including contention, failed posting rollback, replay, collections, expiry and changed limits. No migration or historical backfill. Two provisional tests for a discarded sales freeze had fixture errors before the owner defined the billable event. Original billing tests restored. Next P16-05 owner-assigned customer pricing. Commercial release remains blocked.

P16-03 · Bound ledger API pages and recheck access after nonblocking report reads. 19 PostgreSQL ledger, reporting, accounting and contract tests passed. 31 rows split 25 and 6 with stable balances, full authorized export, 28 HTML queries and zero business row locks. Concurrent posting and revocation passed. No migration. Production load evidence remains open. Next P16-04 prevent sale of unsupported usage caps. Commercial release remains blocked.

P16-02 · Independent immutable approval for closed shift variances. Local pos.0004 applied. PostgreSQL passed 31 variance, POS, accounting and correction tests including concurrent replay. Only the variance review portion is complete. No automatic financial adjustment. Next P16-03 ledger API and read contention. Commercial release remains blocked.

P16-01 · Private responses use no-store by default. PostgreSQL passed 26 release, ledger, tenant and hardening checks. No migration. Proxy verification is open. Next P16-02 independent shift review. Commercial release remains blocked.

## Historical · P15-A01 complete · Commercial pilot blocked

Independent Phase 15 repository audit of 6269e92. [Report](FINAL_AUDIT_REPORT.md) covers 40 catalogue modules and 10 website areas. Of 150 grouped checks, 101 worked within the tested scope, 25 were partial, 15 missing, one broken and eight untested. See [15 open tasks](FINAL_FIX_TASKS.md). The observed ledger API repeats the same rows on consecutive pages. Additional evidence is required for conditional controls, providers, physical devices and staging.

Fresh PostgreSQL regression 205 passed, separate audit probes 3 passed, Chrome 23 workflows passed. No test failures or migration changes. W005 and W021 remain. No production implementation or deployment. P14-10B remains blocked. Stop before Phase 16. Next pending decision is P15-F01 staging authorization and acceptance scope.

## Historical · P14-10A locally verified · P14-10B blocked

Phase 14.10 code a18438d adds public discovery, private indexing restrictions, a verified production trial gate and stable retry links. PostgreSQL audit passed 205 tests. The focused run passed 33 overlapping tests and Chrome passed 23 workflows. No failed tests. Eight restored cron commands, previous-code reads and offline Passenger checks passed. No migration changes. Deployment warnings W005 and W021 remain.

Commercial release verdict is NOT READY. See K-039, K-040 and the release checklist. No deployment or live provider verification. Stop at 14.10. Next P14-10B requires explicit staging authorization and external acceptance evidence.

## Historical · P14-09 verified locally

Code cd07a73 adds private ticket images, priority and category filters, searchable localized guides, subscription metrics and operator-confirmed external refunds. Local PostgreSQL subscriptions.0010_support_center applied. No drift or dependency errors. Full audit passed 200 tests. A later focused run including the added refund race passed 23 tests. Final Chrome run passed 23 workflows. No failed checks in these runs. K-038 records operating limits. K-037, live provider verification and HSTS W005 and W021 remain open. No production deployment.

Stopped at 14.9. Next only on instruction is P14-10 SEO, security, testing and commercial release verification.

## Historical · P14-08 verified locally

Code 711828b adds six isolated synthetic stores, inquiries, operator follow-ups, referral codes, opt-in campaign attribution and verified trial conversion counts. Local signup.0002_demo_and_acquisition applied with no migration drift. Final PostgreSQL run passed 197 tests and Chrome passed 21 workflows. An earlier run exposed a reproducible time-dependent CRM retry issue K-037 that remains open despite the green rerun. K-036 covers hosted demo operations. HSTS W005 and W021 remain. No deployment.

Stop at 14.8. Next only on instruction is P14-09 customer support and platform sales analytics.

## Historical · P14-07 verified locally

Owner portal, renewal scheduling, next-term changes, history, billing preferences, configurable reminders, cancellation requests and entitlement checks passed 191 PostgreSQL tests and 19 Chrome workflows. No outstanding local test failures. subscriptions.0009_owner_portal applied locally. No migration drift. HSTS W005 and W021 remain. K-035 covers hosted reminder operations and K-034 still blocks external automatic payments.

Stop at 14.7. Next only on instruction is P14-08, beginning with isolated, expiring demo sessions and restrictions on real external effects.

## Historical · P14-06 local verification passed, hosted acceptance blocked

SSLCommerz and aamarPay sandbox adapters, signed wakeups, operator queue and reconciliation jobs are implemented. bKash and Nagad remain fixture-only. subscriptions.0008_sandbox_reconciliation applied locally, no pending migration or model drift. Final results 180 PostgreSQL tests and 18 Chrome workflows passed. No outstanding local test failures. W005 and W021 remain.

K-034 blocks provider acceptance. Next task P14-06B is to obtain authorized sandbox accounts, official outstanding merchant contracts and an approved HTTPS callback host, then follow [the acceptance procedure](SUBSCRIPTION_SANDBOX.md). No deployment, live settlement or Phase 14.7 work.

## Historical · P14-05 completed locally and pushed

Manual checkout, private proof review, idempotent paid coverage and receipt downloads are in c37b072. Migration subscriptions.0007_manual_checkout applied locally. Final verification passed 164 PostgreSQL tests and 17 Chrome workflows. No outstanding test failures. HSTS warnings W005 and W021 and operational limits K-033 remain. No real transfer or deployment. Stop here. Next only on instruction is P14-06 automatic payment adapters.

## Historical · P14-04 completed locally

Twelve-step owner setup, resume, optional revisits, industry templates and configuration passed 161 PostgreSQL tests and 16 Chrome workflows. No outstanding test failures. Local signup and onboarding initial migrations are applied. No model drift. Demo owner setup returned 200. K-032 records scope. HSTS warnings W005 and W021 remain.

Delivery of 14.3 and 14.4 completed in a1869bb following renewed user authorization. No deployment. Entries below describe earlier boundaries.

## Phase 14.3 · P14-03 recovered and completed locally

Delivery status · GitHub main has not been updated. The automatic review blocked the combined commit and push. The verified changes are still in the working tree.

Recovered the uncommitted signup work after 69df272. The existing local PostgreSQL demo already had signup.0001_initial applied. No pending migration or model drift. Restored the stopped demo processes without resetting data. Verified opt-in public edition pricing, session-bound verification, trial-only activation, defaults, cleanup and independent-connection duplicate submission. See [operator instructions](SIGNUP.md).

New recovery run passed 156 tests in 130.72 seconds and 15 Chrome workflows. No failed tests. Fresh and populated upgrades, prior-code restore, four existing cron commands, Passenger and 43 static files passed. pip check passed. HSTS warnings W005 and W021 remain. No hosted deployment or public listing was authorized. The local demo has zero offers and zero published terms revisions. K-031 records activation conditions and provider limits.

Stop at 14.3. P14-04 through P14-10 remain pending. Next after instruction is P14-04, beginning with resumable tenant-scoped onboarding progress for existing and provisioned businesses.

## Phase 14.2 · P14-02 completed locally

Platform-controlled public content, private drafts, publication, branding, FAQ, blog, legal controls, images and audit are implemented. Applied website.0001_initial to the local PostgreSQL demo and isolated test databases. No model drift. Final audit and rollback run passed 144 tests in 92.28 seconds. Chrome passed 14 workflows. All 72 built-in editor routes per language opened. Initial result was 140 passes and three test helper errors from a URL argument name collision. Fixed the helper, added a consent and localization case and reran with zero failures. pip check passed.

No local implementation blocker. HSTS warnings W005 and W021, K-030, previous staging and commercial gates remain. No live deployment or customer content publication. Stop here. P14-03 through P14-10 are pending. Next after instruction is P14-03, starting with a public offer selector and explicit eligible edition rules before signup changes.

## Phase 14.1 · P14-01 completed locally

Verified 25 bilingual public routes including six industry and three feature guides, workspace entry, platform namespace and consistent eligibility for new trials. No schema changes or new migrations. PostgreSQL audit and rollback rerun passed 132 tests in 81.35 seconds. Chrome passed 13 workflows. The earlier escaped-title assertion failure was corrected. No outstanding suite failures. Collected 43 static files. Deployment warnings W005 and W021 and prior staging gates remain.

P14-02 is next after authorization. Define platform-managed draft and published content with public selectors and permission tests. P14-02 through P14-10 are pending. The 14.1 source is unreleased. Local testing did not change the rc.2 archive or authorize a pilot.

## AUD-001 completed · 1.0.0-rc.2 · RELEASE CANDIDATE

Staging only. Integration authorization corrected from 9537dd8. PostgreSQL audit and rollback suite passed 123 tests in 96.69s with zero failures. Chrome passed 11 workflows. No migration drift or new migration. Dependency checks passed. Deployment warnings W005 and W021 remain. See [30-area audit](RELEASE_CHECKLIST.md) for failed requirements and unverified gates. No deployment.

Next AUD-002 requires explicit shift variance approval rules and billable event definitions. P13-V01 remains blocked on authorized hosting. AUD-003 and pilot acceptance remain open.

## Historical Phase 13 · 1.0.0-rc.1

P13-001 and the local scope of P13-002 passed. The candidate started from 8277921 with PostgreSQL 19 and Python 3.13. No new migration or package. The final isolated audit and rollback run passed 121 tests in 95.00 seconds with zero failures. Fresh and historical migrations, model consistency, four job commands, Passenger import, HTTPS redirect, 37 collected files and negative configuration checks passed. Chrome completed 11 checks. pip check passed and the inventory matched installed pins and asset hashes.

The custom-format PostgreSQL dump restored into a new database. Previous code checked its migration state and read the 25 BDT invoice and 8 BDT inventory value. Current code reconciled two units, 25 BDT sales, zero purchases and 21 BDT profit. Deployment checks emitted security.W005 and security.W021. No shared database or hosted app was changed.

Next task P13-V01 is staging verification with the authorized host and configuration. K-023 and K-024 remain open alongside the provider, hardware and commercial gates in RELEASE_CHECKLIST.md.

## Phase 12

Local acceptance passed for P12-001 and P12-002. The final PostgreSQL run passed 121 tests in 83.49 seconds with zero failures. Django system checks, migration consistency and model drift checks passed. No new migrations or persistent database changes. Deployment checks reported security.W021 (K-005). The next task is P13-001 after authorization.

Restoring the populated upgrade dump into phase_restore reproduced net sales 25, purchases 0, profit 21 and closing stock value 8 BDT. Two units and their value matched the movement ledger. The dashboard issued five queries. After adding 5,000 fixture variants, EXPLAIN ANALYZE used catalogue_barcode_ci. Four connections completed 400 scoped barcode reads with 3.75 ms median and 5.71 ms p95. These are local ORM timings.

P12-001 and P12-002 started with the Phase 11 baseline, PostgreSQL 19 tools, local Chrome, existing pinned packages and synthetic transactions. Review covered session and branch resolution, object access, private images, supported uploads, signed events, job authorization, posting and reconciliation, deployment settings and dependency evidence. Chrome passed 11 workflow checks. The initial branch regression fixture omitted the selected business field. The application rejected that switch with 403. The corrected test requires a successful switch before asserting cross-branch denial and immediate grant revocation.

Expired inventory was included in simulated online availability. Publication now subtracts expired lot balances by branch and variant. Workbook archives reject ambiguous names, encrypted parts and mixed-case macro or external-link entries. Signed events validate timestamp format, text fields and decimal input. See THIRD_PARTY.md for package and asset review. Local acceptance excludes the hosting and provider checks listed in K-017 and K-021 through K-022.

## Phase 11

P11-001 and P11-003 passed local acceptance. Prerequisites verified at cf79bf9 included atomic stock and POS posting, scoped correction approvals, sale snapshots, current entitlement policy and PostgreSQL. The final PostgreSQL runner passed 116 tests in 109.11 seconds with zero failures. Django system checks, migration consistency, model drift and pip check passed. Both industry migrations applied on a disposable historical upgrade. The seeded balances and financial reports retained their original totals. Chrome passed 11 checks including business-type configuration and dining table setup. No shared database was migrated.

There are no local acceptance blockers for the prioritized extensions. Historical tracked-stock onboarding and physical hardware acceptance remain under K-019 and K-020. P11-002 remains pending for optional manufacturing/payroll requirements. Next roadmap task is P12-001 after Phase 12 authorization.

## Phase 10

Local acceptance completed on December 12. The disposable PostgreSQL upgrade and regression runner passed 110 tests in 94.19 seconds. Django system checks, migration consistency and model drift checks passed. Chrome passed ten workflow checks including creating a branch integration connection. The dependency check passed. The current test run has zero failures. No shared database was migrated. P10-V01 requires provider test accounts and endpoints. The next roadmap task is P11-001 after separate authorization.

P10-001 and P10-002 cover local integration acceptance. Dependencies were the verified Phase 09 baseline, existing catalogue and branch price selectors, receipt balances, consent-aware SMS/SMTP delivery, PostgreSQL and the branch permission and entitlement services. The populated upgrade applied integrations/0001_initial and historical tenants retained empty connections and queues. Provider-hosted acceptance is tracked under P10-V01 and K-017.

## Phase 09 recovery

P09-001 and P09-002 passed local acceptance. The PostgreSQL suite passed 105 tests in 132.91 seconds. The populated upgrade applied engagement/0001_initial and 0002_scoped_ledgers and preserved prior postings without creating retrospective rewards, publications or deliveries. Django system checks, migration consistency, model drift and pip check passed. Chrome passed the branch lead, public catalogue privacy and QR workflow alongside the earlier browser scenarios. No local test failures or recovery blockers remain. Live provider and hosting checks remain under K-015. Next task is P10-001 after Phase 10 authorization.

## Phase 08 history

P08-001 and P08-002 passed local acceptance on PostgreSQL 19.0. The final run passed **97 tests in 109.46 seconds**. Both the populated upgrade and the fresh test database applied catalogue/0003_productimport. Historical records produced net sales 25, net purchases 0, profit 21 and closing inventory 8 BDT. Django system checks, migration consistency, model drift and pip check passed.

Chrome exercised local Chart.js, both interface languages, the data table and responsive layout alongside checkout, print, posted expense and credit-note workflows. A recovery run reproduced an early click before a deferred handler was ready. Enabling that button after initialization fixed the failure and the Chrome rerun passed. Report tests cover direct export authorization, expiry, branch scope, spreadsheet safety, full results across pages and staged import rollback/replay. No outstanding local test failures. Production volume, older screens with English text and hardware acceptance are recorded in K-014. No shared database was migrated. Next exact task is P09-001 after Phase 09 authorization.

Recovered from commit 3464be7 with 17 tracked modifications and uncommitted report selectors, import migration, localization, assets and tests. The continuity files still described Phase 07. The first report suite exposed a test expecting leading whitespace that the existing accounting form strips from memo text. The test now checks the stored memo and separately checks leading-control formula handling.

## Phase 07 history

P07-001 and P07-002 passed local acceptance. The final PostgreSQL 19.0 suite passed **91 tests in 67.52 seconds**. Stock valuation and AR/AP matched independently calculated control balances. Trial balance and balance sheet balanced. Closed-period rejection, concurrent close versus post, cross-period reversal, bank matching, branch isolation and frozen account classifications passed. The historical upgrade fixture produced 21 BDT profit, 8 BDT stock and 25 BDT cash from earlier journals.

Applied accounting/0001_initial and accounting/0002_period_guards on disposable PostgreSQL. Migration consistency, model drift, Django system checks and pip check passed. Chrome passed accounting, purchase, POS, returns and workspace workflows. No outstanding local failures or Phase 07 blockers. A persistent deployment database and production bank statements were outside this verification. Next exact task is P08-001, starting with database-backed dashboard metrics after authorization.

Recovery began at 69d6c57 with nine tracked edits and an untracked accounting app and templates. The earlier posting integrations and migration files existed, but accounting-specific tests, upgrade results and continuity records were missing. The first PostgreSQL verification passed 89 tests. A subsequent run caught a new permission test using the wrong Django session fixture call. The fixture has been corrected. Chrome passed creating an account, posting a 7.25 BDT expense and reading it back in profit and loss.

## Phase 06 history

P06-001 and P06-002 passed local acceptance on 2026-12-06. PostgreSQL 19.0 passed **84 tests in 59.13 seconds**. Independent connections exercised competing returns and transfer receipt versus recall. The suite reconciled original component costs after catalogue changes, stock movements, account balances and settlements. The distinct reviewer and tenant membership checks passed.

The migration runner applied pos/0003_receipt_credit, corrections/0001_initial and corrections/0002_posting_guards on a disposable cluster. Historical Phase 01, 04 and 05 upgrade checks passed. Django found no pending migrations, system-check issues or model drift. Chrome passed the purchase, checkout, print and approved return workflows, including a posted 19.95 BDT credit note. There are no failing local checks or remaining Phase 06 blockers. Shared database migration and live settlement remain unverified. Next exact task is P07-001, starting with account maintenance and fiscal periods after authorization.

Recovery began at b8d876e. Seven tracked implementation files were modified. The corrections models, services, initial migration and POS credit migration existed outside the last commit. There were no Phase 06 routes, templates or tests. No TODO marker identified the unfinished work. The historical POS settlement trigger excluded credit tender and the transfer receive operation shared the purchase receipt name. Recovery preserved the initial migrations, added an incremental guard migration and distinct transfer document types, then connected the browser and API workflows. The first disposable PostgreSQL run passed 79 tests. Final acceptance includes the Phase 05 receipt upgrade, count cutoffs, financial reconciliation and competing terminal actions.

## Phase 05 history

P05-001 and P05-002 passed local acceptance. Completed scope includes the register and shift workflows, held carts, quotations and orders, POS checkout, receipts and collections. There are no outstanding Phase 05 test failures or blockers. Next exact task is P06-001, pending Phase 06 authorization.

- PostgreSQL 19.0 passed **72 tests in 43.60 seconds**. Two independent cashiers competing for the last stock committed one sale. Replaying an identical key returned one receipt and one movement. A simulated failure at the posting event rolled back the invoice, tender, journal, stock change and draft delivery.
- Tests exercised server price and quantity-tier selection for size variants, inclusive/exclusive tax, discounts, credit limits, later collections, change, combo valuation, fractional stock, cancelled subscription access, branch boundaries and drawer counts. Production accounting and tax review still require staging acceptance.
- Migrations trading/0003_movement_average_precision, pos/0001_initial and pos/0002_posting_integrity applied to disposable PostgreSQL databases. The Phase 04 opening movement, balance, balanced journal and event survived upgrade. Django system, migration consistency, model drift and Python dependency checks passed.
- Chrome on PostgreSQL passed consecutive barcode scans, hold/resume, split payment, 5.05 BDT change and a 114.95 BDT drawer close. Verified a single-column layout at 390 px and measured the generated 58 mm, 80 mm and A4 PDF page sizes. Physical hardware and live bank capture remain unverified under K-011.

### Database review before Phase 05

Checked the Phase 04 checkout, Git history, settings, dependencies, migrations, test runners and cPanel runbook. Both runtime profiles use the Django PostgreSQL backend and psycopg. No MySQL implementation was found. The only correction was to historical wording in DECISIONS.md. On isolated PostgreSQL 19.0, the upgrade and migration checks succeeded, all 63 tests passed in 58.98 seconds, and Chrome passed login, tenant selection, label, purchasing and payment workflows. Live hosting and persistent development data were outside this verification. P05-001 awaits authorization.

## Phase 04 complete

P04-001 and P04-002 passed local acceptance. The current phase ends with contacts and credit, inventory valuation, stock and contact openings, purchase orders, receiving, AP allocation and payment, journal pairs and reversals. There are no open Phase 04 test failures or blockers. The next exact task is P05-001, pending the owner's Phase 05 instruction.

- PostgreSQL 19.0. `scripts/check_postgres.py` passed all 63 tests in 62.12 seconds. Independent connections verified receipt replay, over-receiving, overpayment, concurrent credit and two different orders updating one stock balance. Injected write failures left no partial posting.
- Migrations trading/0001_initial and 0002_ledger_integrity applied on an isolated PostgreSQL upgrade database and a fresh test database. Existing tenant data and a catalogue SKU/barcode survived the upgrade without creating financial openings. Migrate --check, model drift and Django system checks passed. Pip reported no broken requirements.
- Chrome on PostgreSQL posted an order, partial delivery with freight and payment. The receipt due fell from 33.00 to 23.00 BDT. Earlier login, subscription and label checks also passed.
- The first run uncovered an invalid test fixture that attempted to edit a published subscription edition. The corrected test exercises expiry and a new edition through the existing immutability rules. No shared or deployed database was migrated. Staging and operational limits are recorded in KNOWN_ISSUES.md.

## Phase 03 baseline
Phase 03 completed through P03-002. The catalogue, scoped pricing, browser labels and import previews are available.

- PostgreSQL 19.0 passed 50 tests in 29.38s, including concurrent duplicate SKU creation. The upgrade preserved both earlier businesses, memberships, branches and suspension. Catalogue migrations 0001 and 0002 applied. No migration drift.
- SQLite passed 42 tests in 27.32s. Eight backend-specific tests were skipped. Both catalogue migrations are applied in the development database. Django and pip checks passed.
- Chrome created a product, generated A4 and 58 mm PDFs and decoded the Code 128 and QR images in print layout, preserving leading zeros. Physical printer and scanner verification remains under K-003.
- Full import application, inventory quantities and accounting posting remain scheduled for later phases. The local Phase 03 acceptance has no blockers.

## Earlier baseline
Phase 02 is complete through P02-002. During recovery the last commit was bc07709. Subscription implementation and three locally applied migrations were present while the handover still described Phase 01. The terminal result from the interrupted process was unavailable, so both suites were rerun.

## Phase 02 acceptance

- PostgreSQL 19.0: 40 passed in 29.32 seconds. The upgrade fixture preserved two Phase 01 businesses, their membership and branch records and the suspended status. Independent connections verified the final quota slot and duplicate receipt settlement. All migrations applied; no migration drift.
- SQLite: 33 passed, 7 PostgreSQL-only tests skipped in 24.83 seconds. Subscription migrations 0001–0006 applied incrementally. Django system check and pip check passed.
- Chrome: login, business selection, assigned branches, foreign switch rejection and owner renewal invoice creation passed against a disposable workspace.
- Completed modules: operator portal, business administration, package revisions and configurable terms, trials, subscription quota/entitlement enforcement, manual billing, scheduled renewal invoices, grace/expiry transitions, owner export policy, support tickets/grants, announcements, branding and maintenance.
- Current failures and Phase 02 blockers: none. Remaining work starts at Phase 03. Next exact task is P03-001, beginning with tenant-scoped categories, brands, units and variant constraints after phase authorization.

## Prior phase
Phase 01 completed through P01-002. Completed scope: Django environments, custom email identity, registration/login/reset/logout, session API, active memberships, verified business/branch selection, business and location management, tenant roles, assignment/revocation, scoped permissions and access events. The posting service contracts are design deliverables. Financial and inventory posting will be implemented in Phase 04.

## Acceptance evidence
- Fresh PostgreSQL 19.0 cluster, SCRAM login and isolated non-superuser database owner. All migrations applied, migrate --check passed, makemigrations --check --dry-run reported no changes. 21 tests passed.
- Local SQLite migrated. 17 tests passed; four direct PostgreSQL constraint tests skipped. Current test failures: zero.
- Headless Chrome exercised login, owner workspace selection, assigned branch visibility and rejection of a second business ID, preserving the original session scope.
- pip check and Django development system checks passed. Production check --deploy returned security.W021 for disabled HSTS preload. See K-005.
- Migrations: authentication/0001_initial; tenants/0001_initial, 0002_scope_constraints, 0003_accessevent; built-in auth, sessions and contenttypes migrations.

SMTP delivery and cPanel host acceptance require staging.
