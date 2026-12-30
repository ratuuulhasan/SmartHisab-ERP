# Engineering handover · Phase 22.10 · 2026-12-24

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY. Next proposed UI-33.40 decide posted payroll and production corrections before code changes. No migration, deployment or enrollment. Preserve requirements-dev.txt.

UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY. Run python scripts/check_postgres.py --workforce-review. No migration or deployment. Preserve requirements-dev.txt. Next proposed UI-33.39 evidence gap review and release scope decision.

UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY. No migration or deployment. Preserve requirements-dev.txt. Use physical check sheets when equipment is available. Next proposed UI-33.38 F12 payroll and manufacturing review.

UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY. Reproduce with python scripts/check_postgres.py --finance-review. No migration or deployment. Preserve requirements-dev.txt. Next proposed UI-33.37 F13/F14 device and role workflow evidence review.

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY. No migration or deployment. Preserve requirements-dev.txt. Next proposed UI-33.36 F07 and F09 independent finance review preparation.

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY. Next proposed UI-33.35 F05 security reviewer handoff. Preserve requirements-dev.txt. No live work authorized.

UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY. See linked commands. No migration or deployment. Preserve requirements-dev.txt. Next proposed UI-33.34 independent evidence and pilot entry review.

UI-33.32 · 30 December 2026 · [Backup and monitoring](UI_33_BACKUP_MONITORING.md). Local archive 236602bbb06b from 55891fb. Monitoring 92 passed, snapshot and legacy restore 20 passed each. F03 blocked, F10 partial, 39.3 and 08.2 open. Pilot HOLD. Commercial release NOT READY. Reproduce using the linked instructions. No migration or deployment. Hosted writer drain, offsite restore, key custody, alerts and domain review remain pending. Next proposed UI-33.33 payment, legal and commercial verification. Preserve requirements-dev.txt.

UI-33.31 · 30 December 2026 · [Local hosting review](UI_33_HOSTING_CAPACITY.md). Archive a984dc052121 from d75cce1, 52 assets matched, 30 deployment tests passed, 800 local requests without HTTP errors. No authorized host. F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY. Reproduce per report. Do not rerun performance alongside other suites. No migration or deployment. Next proposed UI-33.32 backup, recovery and monitoring. Preserve requirements-dev.txt.

UI-33.30 · 30 December 2026 · [Device and receipt preparation](UI_33_DEVICE_ACCEPTANCE.md) passed 40 PostgreSQL tests and 76 Chrome checkpoints on rerun. Local scope only. Physical devices, printer and first-time participant evidence still outstanding. Pilot HOLD, commercial release NOT READY. Run `python scripts/check_postgres.py --device-ui` and separately `--browser` with CHROME_SUITE_TIMEOUT=420. Later use `--owner-session` for supervised practice. Rebuild static assets before authorized hosting. No migrations. Next proposed UI-33.31 hosting and performance readiness, subject to host access. Preserve requirements-dev.txt.

UI-33.29 · 30 December 2026 · [Navigation review](UI_33_NAVIGATION.md) passed 78 PostgreSQL tests and 75 Chrome checkpoints with a 420 s suite watchdog after two 240 s timeouts. Fixed public menu focus on resize. Both CMS destination tags and six bilingual role walks verified. F13 and F14 remain partial. Pilot HOLD, release NOT READY. Reproduce with `python scripts/check_postgres.py --navigation-ui` and separately `python scripts/check_postgres.py --browser` with CHROME_SUITE_TIMEOUT=420. Publish updated static files on future authorized deployment. Next proposed UI-33.30 physical devices and supervised first-use observation. Preserve requirements-dev.txt.

UI-33.28 · 29 December 2026 · [Two-day reconciliation](UI_33_FINANCE_CLOSE.md) matched. PostgreSQL finance suite 88 passed in 250.18 s. Expanded case rerun individually passed in 84.47 s. No Django issues or migration drift. F07 independent sign-off outstanding. Pilot HOLD, release NOT READY. Reproduce with `python scripts/check_postgres.py --finance-review`. Obtain an independent accountant's assessment of both worksheets. Next proposed UI-33.29 role and UI coverage. Preserve requirements-dev.txt.

UI-33.27 · 28 December 2026 · [Local access review](UI_33_ACCESS_REVIEW.md) passed 125 tests in 162.94 s. No Django check issues or migration drift. Independent P22-08-R1A and hosted verification pending. Pilot HOLD, release NOT READY. Run `python scripts/check_postgres.py --access-review` on disposable PostgreSQL. Record independent results in UI_33_EXPORT_REVIEW.md. Proposed next local work UI-33.28 finance reconciliation. Preserve requirements-dev.txt.

UI-33.26 · 28 December 2026 · [Commercial review](UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment. Run `python scripts/check_postgres.py --release-scope` and `python -m scripts.ui_inventory --check`. Package 69128a6c93a7 verified locally at 1267c75. Next request independent F05 review using UI_33_EXPORT_REVIEW.md and UI_33_OWNER_PORTABILITY.md. Preserve unrelated requirements-dev.txt.

UI-33.25 · 28 December 2026 · [Local practice session](UI_33_DEVICE_SESSION.md) ready. 59 tests passed, 74 Chrome checkpoints passed and two synthetic HTTP registrations verified English and Bangla. D.3 and 38.3 still require human and physical device evidence. Pilot HOLD, release NOT READY. Run `python scripts/check_postgres.py --owner-session` with PostgreSQL tools on PATH. Use a private window, then `code`, `check`, `quit`. Next collect consented first-owner and physical device observations when available. No migration or deployment.

UI-33.24 · 28 December 2026 · [Manual billing review](UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY. Run python scripts/check_postgres.py --billing-review. Keep historical refund review separate, no data rewrite. Proposed UI-33.25 · prepare a supervised physical device and first-owner acceptance session against an isolated test shop, subject to participant and device availability.

UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY. Repeat with python scripts/check_postgres.py --encrypted-recovery using GPG_BIN if needed. No deployment, schedule or production keys. Proposed UI-33.24 · F02 local manual subscription payment reconciliation and first-release control evidence. No live provider calls.

UI-33.22 · 28 December 2026 · [Local hosting review](UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY. Reproduce with python scripts/check_postgres.py --deployment-review, --recovery separately and python scripts/rehearse_staging.py. No application schema changes. Proposed UI-33.23 · F03 local encrypted backup and recovery readiness review. No hosted actions.

UI-33.21 · 28 December 2026 · [Local F11 review](UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY. Reproduce sequentially with python scripts/check_postgres.py --performance then --api-review. PDF changes only affect short fitting tokens. Proposed UI-33.22 · F01 review of production configuration and staging prerequisites, local only.

UI-33.20 · 27 December 2026 · [Finance review](UI_33_FINANCE_REVIEW.md) passed 87 tests in 73.13 s on disposable PostgreSQL. Fifteen vouchers, stock, open items and reports reconciled locally. Django checks clear, no migration drift. F07 independent finance sign-off pending. Pilot HOLD, release NOT READY. Reproduce with python scripts/check_postgres.py --finance-review. Original test used the wrong tax table, corrected before rerun. No application changes. Proposed UI-33.21 · F11 local API pagination, access revocation and export performance evidence. No hosted load tests.

UI-33.19 · 27 December 2026 · [Owner export](UI_33_OWNER_PORTABILITY.md) adds four tenant-scoped projections and bilingual privacy guidance. Disposable PostgreSQL --export-review passed 82 tests in 84.58 s. Django checks clear, no migration drift. P22-08-R1A independent review remains open. Pilot HOLD, release NOT READY. Reproduce with python scripts/check_postgres.py --export-review and python -m scripts.ui_inventory --check. Review 93 projections against the field inventory. No deployment. Next proposed UI-33.20 · prepare F07 finance review with independent expected amounts for purchases, VAT, landed cost, returns, payment fees and recurring expenses.

UI-33.18 · 2026-12-27 · [Export review pack](UI_33_EXPORT_REVIEW.md) prepared. Disposable PostgreSQL passed 46 tests in 60.51 s, including separate-connection owner revocation and schema drift checks. Django checks clear. No migration changes. P22-08-R1A remains open. Pilot HOLD, commercial release NOT READY. Reproduce using python scripts/check_postgres.py --export-review. Next proposed UI-33.19 · review owner data coverage for expense schedules, drafts, stock thresholds and wallet requests before changing projections.

UI-33.17 · 2026-12-27 · [First release scope](UI_33_RELEASE_ROADMAP.md) recorded. Simulation-off now blocks subscription sandbox discovery, callbacks, queue and worker even with stale settings. Disposable PostgreSQL --release-scope passed 81 tests in 89.95 s. Django checks clean, no migration drift. Pilot HOLD, release NOT READY. Reproduce with python scripts/check_postgres.py --release-scope and python -m scripts.ui_inventory --check. Next proposed UI-33.18, prepare independent export and access review evidence. No live changes.

UI-33-16 · 2026-12-27 · First-owner local acceptance and manual preparation complete. Disposable PostgreSQL 59 passed in 200.42s, Django clean, no migration drift. Chrome 74 checkpoints plus independent receipt, inventory and journal checks. D.3 requires observation of an actual first-time owner. 11 original partials open. Release NOT READY. Run python scripts/check_postgres.py --setup-ui and --browser separately on disposable clusters. [Fixture results and manual script](UI_33_FIRST_OWNER.md). Preserve requirements-dev.txt. Next proposed UI-33.17 · confirm release scope for the 11 open criteria and identify available external evidence. Do not close D.3 or 38.3 from automated checks.

UI-33-15 · 2026-12-27 · Local language guard checks passed. PostgreSQL 92 passed in 120.51s. Chrome 73 checkpoints including touch and keyboard cancellation, focus, discard and empty deposit history. No migration. 38.3 still requires physical Android and shop laptop evidence. 11 original partials open. Release NOT READY. Use python scripts/check_postgres.py --language-ui and --browser separately. [Device evidence](UI_33_DEVICE_CHECKS.md). Preserve unrelated requirements-dev.txt. Next record real device results. Proposed UI-33.16 · D.3 observe first-time owner setup in an isolated test shop.

UI-33-14 · 2026-12-26 · 25.3 manual card and wallet controls verified locally. Disposable PostgreSQL 73 passed in 66.00s including concurrent confirmation and schema round trip. Chrome 72 checkpoints including separate card and bank controls. Django clean, no migration drift. Inventory 1587 controls, 148 routes, 121 models. 11 original partials open. Release NOT READY. Use python scripts/check_postgres.py --cards and --browser separately. [Upgrade and operator guide](UI_33_CARDS.md). Migrations pos 0006, corrections 0003 and accounting 0007 tested only on disposable databases. Preserve requirements-dev.txt. Next proposed UI-33.15 · 38.3 verify language switching and validation on physical Android and shop laptop. 38.2 currency scope still awaits confirmation.

UI-33-13 · 2026-12-26 · BDT and Dhaka midnight behavior verified locally. PostgreSQL 58 passed in 80.86s, Chrome 71 checkpoints, Django clean, no migration. 38.2 remains open pending owner confirmation of release scope. 12 original partials open. Release NOT READY. Run python scripts/check_postgres.py --business-date and python scripts/check_postgres.py --browser. [Midnight checks](UI_33_BUSINESS_DATE.md). Preserve requirements-dev.txt. Next confirm 38.2 before changing currency or cutoff policies. Proposed UI-33.14 · 25.3 decide whether card settlement needs a separate account.

UI-33-12 · 2026-12-26 · Local WooCommerce verification complete. PostgreSQL 30 passed in 34.40s, Django check clean, no migration drift. Variable orders without a variation now require review. 33.1 and 33.2 remain blocked on real transport and an authorized isolated store. 12 original partials open. Release NOT READY. Reproduce with python scripts/check_postgres.py --woo. [Acceptance](UI_33_WOO.md). Preserve requirements-dev.txt. Next proposed UI-33.13 · 38.2 confirm whether the BDT and Asia/Dhaka scope remains sufficient. No change to currency or financial cutoffs authorized.

UI-33-11 · 2026-12-26 · 30.3 customer history verified locally. Disposable PostgreSQL 60 passed in 65.91s. Django checks clean, no migration drift. Chrome 70 checkpoints including bilingual history at four widths. Inventory 1565 controls, 147 routes, 121 models. 12 of 20 UI-33 original partials remain open. Release NOT READY. Reproduce with python scripts/check_postgres.py --timeline and python scripts/check_postgres.py --browser. [Rules and limits](UI_33_TIMELINE.md). Preserve unrelated requirements-dev.txt. Next proposed UI-33.12 · 33.1 / 33.2 WooCommerce round trips require an authorized isolated store. Hosted recovery, merchant and pilot evidence remain outstanding.

UI-33-10 · 2026-12-26 · I.3 monthly retention verified locally. PostgreSQL 56 passed in 82.84s. Four queries for the monthly calculation in the fixture. Django check clean, no migration drift. Chrome 69 checkpoints including bilingual retention tables. Inventory 1551 controls, 146 routes, 121 models. Historical accuracy depends on recorded events. Release NOT READY. Reproduce with python scripts/check_postgres.py --retention and python scripts/check_browser.py. [Definitions](UI_33_RETENTION.md). Preserve requirements-dev.txt. Next proposed UI-33.11 / 30.3 define permitted customer timeline events, consent and branch scope.

UI-33-09 · 2026-12-26 · Guided setup return verified locally. PostgreSQL 59 passed in 91.52s. Django check clean, no migration drift. Chrome 68 checkpoints including the Bangla product and opening round trip. Inventory 1550 controls, 146 routes, 121 models. D.3 remains partial until observed with a first-time owner. Release NOT READY. Run python scripts/check_postgres.py --setup-ui and python scripts/check_browser.py. [Guide](UI_33_SETUP.md). No migration. Preserve requirements-dev.txt. Next proposed UI-33.10 / I.3 clarify subscription churn, suspension and reactivation across month boundaries before changing metrics.

UI-33-08 · 2026-12-26 · Local bilingual validation and language-switch guards. PostgreSQL 84 passed in 89.18s, Django check clean and no migration drift. Chrome first timed out at 240s waiting for the confirmation. Enabled Page events earlier in the probe and passed 67 checkpoints including 360px Bangla due collection and English adjustment cancellation. Inventory 1545 controls, 146 routes, 121 models. 38.3 remains partial pending physical devices. Release NOT READY. Run python scripts/check_postgres.py --language-ui and python scripts/check_browser.py. [Steps](UI_33_LANGUAGE.md). No migration. Preserve requirements-dev.txt. Next proposed UI-33.9 / D.3 owner onboarding, product and stock return paths. Real owner acceptance remains separate.

UI-33-07 · 2026-12-26 · Operator-only provider indicators verified locally for 07.3. PostgreSQL 27 passed in 92.00s. Django check clean and no migration drift. Chrome 65 checkpoints including English and Bangla provider settings. Inventory 1541 controls, 146 routes and 121 models. No live service validation. Release NOT READY. Run python scripts/check_postgres.py --health and python scripts/check_browser.py. [Guide](UI_33_CONFIGURATION.md). No schema changes. Preserve requirements-dev.txt. Next proposed UI-33.8 / 38.3 bilingual validation and language switching. Device acceptance needs real devices.

UI-33-06 · 2026-12-26 · 22.3 verified locally. Damage and expiry adjustments use explicit tracked lots and existing approval, stock and journal controls. PostgreSQL 55 passed in 136.60s. Django check clean and no migration drift. Chrome 64 checkpoints including adjustment choices. UI inventory 1541 controls, 146 routes and 121 models. No migration. Release NOT READY. Run python scripts/check_postgres.py --stock-losses and python scripts/check_browser.py. See [guide](UI_33_LOSSES.md). Preserve requirements-dev.txt. Next proposed UI-33.7 / 07.3 operator configuration status without secret values. Await scope approval.

UI-33-05 · 2026-12-26 · Manual bKash and Nagad shop ledger verified locally for 25.3. PostgreSQL 66 passed in 160.60s including duplicate requests, cashier restrictions, owner approval, fee, refund and withdrawal checks. Django check clean, no migration drift. Chrome 63 checkpoints including wallet input validation and Cash reset. Inventory 1537 controls, 146 routes and 121 models. Card remains under Bank. Live merchant settlement and hosting unverified. Release NOT READY. Run python scripts/check_postgres.py --shop-wallets and python scripts/check_browser.py on disposable data. Rehearse accounting.0006 and pos.0005 before enabling. [Runbook](UI_33_WALLETS.md). Preserve requirements-dev.txt. Next proposed UI-33.6 / 22.3 structured damage and expiry adjustments. Await authorization.

UI-33-04 · 2026-12-25 · 08.2 local correlation and monitoring verified. PostgreSQL suite 83 passed in 221.26s. Separate production stderr check 1 passed in 1.54s. Django check clean and no migration drift. Run python scripts/check_postgres.py --monitoring. [Operator and hosting checks](UI_33_MONITORING.md). Hosted alert delivery and log retention remain unverified. Next proposed UI-33.5 / 25.3 define shop wallet settlement, fees and returns before ledger work. Preserve requirements-dev.txt.

UI-33-03 · 2026-12-25 · 39.3 local drill passed. 127 tables, 118 sequences, two private files and four binary image stores reconciled. Backup 5.503 s, cutoff age 9.415 s, restore 7.812 s, through validation 24.652 s. Nine tests passed in 70.43s. Django checks clean, no migration drift. Run python scripts/check_postgres.py --recovery with the project virtual environment and PostgreSQL binaries. [Instructions and limitations](UI_33_RECOVERY.md). Hosted 39.3 and J.2 blocked. Next proposed UI-33.4 / 08.2 local audit correlation and monitoring coverage. Keep requirements-dev.txt separate.

UI-33-02 · 2026-12-25 · 06.3 scoped maintenance checks verified locally. Four local criteria and 16 remaining in the original 20. PostgreSQL 94 passed in 116.42s. Django checks clean and no migration drift. Chrome 62 regression checkpoints passed. Maintenance assertions were exercised by Django tests. Run python scripts/check_postgres.py --maintenance and python scripts/check_browser.py. See [maintenance instructions](UI_33_MAINTENANCE.md). Next proposed UI-33.3 / 39.3 private media and database recovery drill using isolated fixtures. Hosted proof still blocked. Preserve unrelated requirements-dev.txt.

UI-33 · 2026-12-25 · [UI-33 partial feature review](UI_33_PARTIALS.md). Run python scripts/check_postgres.py --ui33 and python scripts/check_browser.py on disposable PostgreSQL, then python -m scripts.ui_inventory --check. PostgreSQL 32 passed in 37.24s, Django check clean, no migration drift. Chrome passed 62 checkpoints including the posted overview at 320, 390, 768 and 1366 px. Inventory validated 1504 controls, 145 routes and 119 models. Next proposed UI-33-02, map maintenance writes, jobs, callbacks and operator recovery exceptions before policy changes. Preserve unrelated requirements-dev.txt. No live authorization.

UI-32-05 · [Contract and test evidence](UI_32_GATEWAYS.md). subscriptions.0012_bkash_checkout applied in disposable tests only. No merchant settings installed. The UI-32.4 preview was not upgraded. Keep real subscriptions on manual verification. Next F.3 step is review of the official Nagad API and authorized hosted acceptance when available. Do not activate live payment from these results.

UI-32-04 · [System health, tests and operations](UI_32_HEALTH.md). Isolated preview http://127.0.0.1:8017/platform/health/ uses a separate seeded copy with process-only credentials. Recreate after shutdown. Configure protected job_health --record and independent recovery observations only on authorized hosting. Next proposed UI-32.5, review official native payment provider requirements. No live integration authorized.

UI-32-03 · [Owner workflow, tests, upgrade and rollback](UI_32_RECURRING.md). Current local preview http://127.0.0.1:8016/app/ is a separate copy of the seeded backup with accounting.0004 and .0005 applied. Process-only credentials. Recreate after shutdown. Configure schedule_expenses separately on authorized hosting. Next proposed 08.3, health console, pending authorization. Prior release gates remain open.

UI-32-02 · 2026-12-25. 29.3 completed locally for recorded VAT rates. PostgreSQL 13 focused tests passed in 116.61s and 41 related accounting/report tests passed in 195.81s (42 deselected). Chrome standalone 59 checkpoints passed including English and Bangla at 320, 390, 768 and 1366 px. Django check, migration drift and UI inventory clean. No schema changes. No statutory, pilot or release approval. Use http://127.0.0.1:8015/app/ → Reports → Sales and purchase VAT. Separate copy of the UI-32 demo backup, process-only credentials, no later preview writes. Recreate after shutdown. See [verification commands](UI_32_PURCHASES.md). Monthly owner approvals followed in UI-32-03.

UI-32-01 · [Receipt terms and upgrade](UI_32_PURCHASES.md). Preview http://127.0.0.1:8014/app/ uses an isolated demo copy. Old 8013 does not share new writes. The original demo role cannot create databases. A separate localhost PostgreSQL restore and migration succeeded. Preview credentials are process-local, recreate from a protected backup after shutdown. Verify with python scripts/check_postgres.py --purchase-regression, python scripts/check_postgres.py --purchase-vat, python scripts/check_browser.py and python -m scripts.ui_inventory --check. Rate groups followed in UI-32-02. No live deployment.

[UI-31 feature verification](UI_31_VERIFICATION.md) · Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed. No application or schema changes. Check snapshots with python -m scripts.ui_inventory --check and repeat the isolated test run only if needed with python scripts/check_postgres.py --feature-audit. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. Local preview http://127.0.0.1:8012/app/ and /platform/. No migration. Run scripts/check_postgres.py --final-ui and scripts/check_browser.py with the project interpreter. Read [UI-30 review](UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration. Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval. Continue UI-29 with an authorized device and operator, record anonymized observations and retest defects. Loopback preview 8011 serves the updated POS script. Run scripts/check_browser.py and scripts/check_postgres.py --variant-ui via the venv.

UI-28 · Mobile and tablet layout. Drawer through 1100px, reachable close button and compact low-height header. POS uses counter width for layout and keeps Products, Cart and Payment links below the bar. Return fieldsets, keyboard scrolling for import, industry and CMS tables, and touch sizing improved. No business rules, database or permission changes. PostgreSQL 31 passed in 91.07s, Chrome 53 checkpoints passed including drawer focus and visible POS anchors. POS sizes 320×568, 740×360, 768×1024, 1024×768 and 1280×720. Startup, migration and 107 template checks passed. Local http://127.0.0.1:8011/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-29 physical device and cashier usability checks await approval. Chrome viewport emulation does not verify physical Android or iOS keyboards, older browsers, handheld scanners or real staff acceptance. No release approval.

UI-27 · Secondary forms and shop language. 23 templates cover returns, exchanges, stock counts, shift differences, industry operations, money, password reset, support, offers, sales leads and website editing. Fixed text and selected validation messages use the current interface language. Browser options retain original codes. No migration, accounting, permission or URL changes. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled. Local http://127.0.0.1:8010/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --language-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-28 mobile and tablet usability review awaits authorization. Merchant names, authored content, identifiers and references stay as entered. Unmapped validation messages, some operation headings and dynamic statuses can still appear in English. Native password hints and real-device readability need human review. Local evidence does not approve a commercial release.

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

UI-22 touched tenant view context, form and base templates, app.css, shell.js, activity.js and the test runners. See TESTING_CHECKLIST.md for commands. Refresh workers and static files together when authorized. No live deployment or release approval.

UI-21 verified locally · Final disposable PostgreSQL --portal-ui run passed 50 tests in 179.77s. Chrome passed 43 checkpoints, including plan selection, the Bangla portal, payment and filtered history at 320, 390, 768 and 1366 px. Django startup, 103 templates and Node syntax passed. No migration or live deployment.

Choose Subscription and support as the selected owner at http://127.0.0.1:8004/app/. Changes cover subscription presentation, views, templates, bilingual labels, styles, billing.js, verification scripts, portal tests and guides. Run .venv/Scripts/python.exe scripts/check_postgres.py --portal-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN. Publish templates, static files and refreshed workers together when authorized. The existing requirements-dev.txt edit is excluded.

UI-20 verified locally · PostgreSQL --setup-ui passed 25 tests in 66.20s including the six-business simulation. Chrome passed 42 checkpoints including dynamic previews, first-sale warning, Bangla summary, pause and revisit counts. Setup previews and summary were checked at 320, 390, 768 and 1366 px. Django startup, 100 templates and Node syntax passed. No migration or deployment.

Open http://127.0.0.1:8004/app/ as an eligible owner. Choose Start setup, Resume setup or Shop settings → Review setup. Updates cover onboarding guidance and views, tenant workspace context, setup templates, CSS and preview JavaScript, onboarding tests, smoke runners and owner docs. Run .venv/Scripts/python.exe scripts/check_postgres.py --setup-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN. Refresh static files and workers together when promoted. Existing requirements-dev.txt edit excluded. Await UI-21 instruction.

UI-19 verified locally · PostgreSQL --staff-ui passed 49 tests in 40.51s with an independent limited plan. Chrome passed 41 checkpoints including owner access forms, location choices, confirmation dismissal and restricted staff navigation at four widths. Django check, 100 templates and JavaScript syntax passed. No migration or deployment.

Open http://127.0.0.1:8004/app/#team as an authorized owner. Use registered staff accounts. Staff see My tasks after selecting their business and branch. Changes cover shop_nav, tenant presentation and management rendering, workspace, team and guide templates, app.css, test_staff_ui and test runners. Run .venv/Scripts/python.exe scripts/check_postgres.py --staff-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN. Refresh workers and static files together when promoted. Await UI-20 authorization.

UI-18 verified locally · Platform dashboard, business directory, payment decisions, subscription analytics and ticket navigation. Final disposable PostgreSQL --operator-ui suite passed 42 tests in 137.85s. Chrome passed 39 checkpoints including MFA, Bangla business search, cancellation dismissal, settlement, support and analytics. Tested responsive widths of 320, 390, 768 and 1366 px. Django system check, 97 template compiles and Node syntax checks passed. No migrations or deployment.

Open http://127.0.0.1:8004/platform/ with authorized superuser MFA. The previous 8003 demo had active connections and was left intact. Updated subscriptions views and templates, books_ui, app.css, browser and PostgreSQL runners, subscription and manual checkout tests. Run .venv/Scripts/python.exe scripts/check_postgres.py --operator-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN. Refresh static files and restart workers together when promoted. See KNOWN_ISSUES for preview limits. Await UI-19 authorization.

UI-17 completed locally · All 17 report types rendered on PostgreSQL. 47 tests passed (52.18s) and 38 Chrome checkpoints passed, including help, dates, trial balance, scoped export link and viewport checks at 320, 390, 768 and 1366 px. Django checks, 97 templates and Node syntax checks passed. No migration.

Open http://127.0.0.1:8003/app/ and choose Reports. Report presentation lives in accounting/books.html, report_help.html, report_ui.py, books_ui.py, static/app.css, reports.js and activity.js. Recheck with .venv/Scripts/python.exe scripts/check_postgres.py --money-ui and .venv/Scripts/python.exe scripts/check_browser.py with CHROME_BIN set. Refresh static files and restart Django when promoting. No deployment performed. Await UI-18 authorization.

UI-16 · Local preview http://127.0.0.1:8003/app/ → choose business and branch → Money. Existing cash report with `?money=1`. Requires full branch and books.view. No migration. Refresh static assets and restart Django on authorized rollout. See [verification](../PROGRESS.md). UI-17 proposed for reports.

UI-15 · Preview http://127.0.0.1:8003/app/ → choose business and branch → People. Existing trade entry with `?people=1`. Filter dues, select a contact, then open unpaid sales or supplier bills. History filters do not change current balances. No migrations. Restart Django with updated assets on authorized rollout. See [progress](../PROGRESS.md). Proposed UI-16 covers money workflows.

UI-14 · Current preview http://127.0.0.1:8003/app/ → choose business and branch → Products or Stock. Trade query `?stock=items` also supports `low` and `expiry`. Existing warehouse and trace access applies. No migration. Restart Django and refresh static assets together on authorized rollout. See [progress](../PROGRESS.md). Proposed UI-15 covers people and dues.

UI-13 · Preview http://127.0.0.1:8003/app/ → choose business and branch → Purchases. Existing trade route with `?purchases=1`. No migrations. Refresh static files and restart Django together on authorized rollout. See [verification](../PROGRESS.md). UI-14 proposed for stock and products.

UI-12 · Current preview http://127.0.0.1:8003/app/ → choose business and branch → Sales list. Left active port 8002 alone. No deployment. Refresh assets and restart Django together on authorized rollout. See [progress](../PROGRESS.md). Proposed UI-13 covers purchases.

UI-11 · POS frontend locally verified. 56 PostgreSQL tests passed after changes, 31 Chrome checkpoints passed on rerun, 87 templates compiled, bilingual workspace and scoped access checks passed. No migrations. See [progress](../PROGRESS.md). Current local preview http://127.0.0.1:8002/app/ → select shop and branch → New sale. Port 8000 left active. Refresh static files and restart Django together on any authorized rollout. UI-12 proposed for sales list and receipt navigation.

**UI-10** · Local demo refreshed at http://127.0.0.1:8000/app/. Select an active business and branch as owner and set limits from Home. Other authorized environments need a backup, `python manage.py migrate --plan`, review, `python manage.py migrate`, static collection and app restart together. Roll back by restoring prior code and assets, leaving the additive table intact. See [results](../PROGRESS.md). Verify with real devices before release. UI-11 awaits instruction.

**UI-09 handover** · Use [PROGRESS.md](../PROGRESS.md) for current results. Preview http://127.0.0.1:8000/app/ and http://127.0.0.1:8000/platform/ on the refreshed loopback process. Port 8001 was busy and may have older templates. No schema or dependency changes. After an authorized rollout restart the app and refresh static files together. UI-09A remains manual. No later module authorized.

Earlier work · Retail UI. Start with [navigation](NAVIGATION_MAP.md), [changes](IMPLEMENTATION_PLAN.md) and [test commands](TESTING_CHECKLIST.md). Local preview at http://127.0.0.1:8001/app/ with /platform/ for operators. Existing port 8000 had live connections and was left alone. Use one preview tab to avoid conflicting session selections. No new dependencies, environment settings or migrations. The new presentation tag must ship alongside templates. On an authorized rollout collect static files, restart Passenger and verify scoped menu, receipt and cache freshness. Roll back template, tag and static versions together. Never restore a database for this UI change. Follow-up UI-09A requires a keyboard and mobile pass over secondary forms and first-time owner observations in an isolated demo. Preserve the independent P22 gates.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap.

Resumed uncommitted pilot preparation on 96919af. Commit 13744a1 records the six-sector rehearsal, 30-area checklist and Bangla store record. Commit ccf6fcc changes apps/subscriptions/portability.py and tests/phase22_acceptance.py. Verified the 13 original IDs and priorities against the remediation register and recomputed the UI inventory. The [projection inventory](PHASE_22_EXPORT_INVENTORY.csv) counts 567 directly selected fields across 88 models. Payment uses ten direct fields plus a computed reason. No customer data or credentials are included.

The localhost demo passed migrate --check, was restarted on 127.0.0.1 port 8000 and returned home 200, login redirects for both portals and anonymous warehouse API 403. The old 4b17523e2d68 staging archive still contains the defect. Use only the new private rehearsal archive SmartHisab-ERP-staging-f8f53cf1321b.zip for local evaluation, SHA-256 `f8f53cf1321b7e57edc956ae3c41faf40bd13d2e305f98ff6f8aa3b05c1e6ec3`. Two builds matched. The extracted 322-file archive passed the separate TLS 1.3, role, session rollback and migration checks. No remote deployment.

Reproduce from the project venv with `python scripts/check_postgres.py --release-gates`, `python scripts/check_postgres.py --audit --rollback`, `python scripts/check_browser.py` and `python scripts/package_staging.py`. See [staging procedure](PHASE_22_9_STAGING.md) for archive testing. Next P22-08-R1A needs independent export and access review. P22-09H needs an authorized staging target. Keep P22-10P blocked until all [entry conditions](pilot/ACCEPTANCE.md) and business-specific approvals are recorded. Stop within Phase 22.

## Earlier handover

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

Added pilot evaluation, private store worksheet and 30-area commercial checklist. No real data or approval. Next correct the owner projection in apps/subscriptions/portability.py and rerun tests/phase22_acceptance.py. Keep the 22.9 archive isolated.

## Previous handover

P22-09 · 21 December 2026 · **Local staging preparation verified. Hosted staging blocked. Commercial release NOT READY.** The owner confirmed there is no cPanel staging host and requested local work only. No remote deployment, customer data, pilot or production changes.

PostgreSQL regression passed 280 tests in 290.14 s and Chrome passed 25 scenarios. Release gates separately returned 69 passed and 2 failed in 96.59 s. P22-08-R1 remains High P0 under F03 and F05. W005 and W021 remain. No migration drift.

See the [22.9 staging report](PHASE_22_9_STAGING.md) for the verified ZIP digest, commands and host prerequisites. Started clean at f8904f2. Commit e0fba86 added scripts/package_staging.py, scripts/rehearse_staging.py, scripts/check_staging.py and updated .env.example. The ZIP and checksum remain local. The subsequent documentation checkpoint records the tests. The extracted tree ran on temporary TLS PostgreSQL with separate roles. No application change, migration file, credentials or demo restart.

Hold at 22.9. P22-08-R1 requires separate remediation before exposure. P22-09H needs an approved isolated host, access profile, runtime and rollback owner before any remote work. Rebuild and verify a new package after a fix.

## Previous handover · 22.8

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

PostgreSQL regression passed 280 tests in 615.62 s. Chrome passed 25 scenarios. Separate release gates failed with 69 passed and 2 failed in 206.67 s. No migration drift. W005 and W021 remain.

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

Reproduce from the project virtual environment with `python scripts/check_postgres.py --release-gates`. The two failing assertions are in tests/phase22_acceptance.py, explicitly collected by scripts/check_postgres.py. Compare apps/subscriptions/portability.py, the audited proof view, docs/SECURITY.md and the status-specific guidance in docs/MANUAL_CHECKOUT.md. Require owner-visible rejection reasons and valid invoices and receipts to survive any future redaction. Recheck streamed and buffered exports, owner and unrelated business access and all payment states.

Run `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN configured as separate checks. Review [export metadata](PHASE_22_EXPORT_INVENTORY.csv) before accepting F03. Only test harness, test, report and continuity files changed. No migration, application patch or demo restart. Stop at Phase 22.8. Next remediation task P22-08-R1 requires separate scope. No production deployment, pilot or commercial approval.

## Prior handover · 22.7

P22-07 · 21 December 2026 · **Local regression complete. Commercial release NOT READY.** [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). PostgreSQL passed 280 tests in 672.06 s, including the five new cases. The separate accounting run passed 24 tests with migration round trip. Chrome passed 25 scenarios. No migration drift. W005 and W021 remain.

Started from clean 20f31fb. apps/industry/operations_views.py now uses calendar month length. tests/test_phase22_regression.py and scripts/check_postgres.py add financial rollback, last-material races, replay and date coverage. No migration. See the linked report for exact commands, restore and deployment checks. The existing --noreload demo was left running with its previously loaded code.

F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7. Next outstanding prerequisite is P22-06A. Obtain authorized staging scope for independent F05 revocation, tenant isolation and cache acceptance before proceeding with hosted checks.

## Historical handover · 22.6

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

## P22-06 · Recovery at the 22.6 boundary

Recovered uncommitted changes based on b8d4ea9. Read the [issue tracker](PHASE_22_ISSUE_TRACKER.md) and [operating notes](PHASE_22_6_EVIDENCE.md) before continuing. Changes span apps/accounting, industry, trading, tenants, subscriptions, signup, website, integrations and POS, production settings, middleware, workspace and receipt templates, scripts, migrations, tests, OpenAPI and documentation. No new package or production deployment.

The local demo was backed up to before-operations-20261221100607.dump under the existing private demo directory. The dump index was readable. Applied trading.0006 and industry.0003–0004 without a reset. Django check and migrate --check passed. Loopback port 8000 served home, redirected /app/ and /platform/ to login and denied anonymous warehouse API access with 403. Existing plans retain their original feature set.

Reproduce from the project virtual environment using `python scripts/check_postgres.py --audit --rollback`, then `python scripts/check_browser.py` with CHROME_BIN set. Use `python scripts/check_postgres.py --release-gates` for targeted checks. Keep customer and production databases out of these tests.

Next P22-06A needs an authorized staging target with independent reviewers. Record isolation, revocation and cache evidence for F05, then follow the tracker. No approval to deploy, conduct a real pilot or start another phase.

## Prior handover through 22.5

## P22-05 · F11 performance

Started from clean main at 68ead02. Reviewed AGENTS, issue tracker, status, backlog, handover, prior performance measurements and the books API contract. Changed cart pricing and variant selection, subscription lookup, report context, filters, snapshot handling, download writers, legacy JSON generation, the local benchmark runner, regression tests and operating documentation. No schema or dependency change. No data reset or deployment. The localhost demo passed Django and migration checks. Reloaded the loopback server and verified public home, authenticated entry points and denial of anonymous warehouse access.

P22-05 · [Performance](PERFORMANCE_REPORT.md) measured locally from 68ead02. Average SQL per request fell from 20.2 to 15.6. With ten active slots and 100 queued or active sessions, p95 fell from 9122.0 to 8312.4 ms. Ten-session results varied. F11 High P0 remains open. Initial profiling fixture hit a duplicate combination constraint before measurement. Recreated distinct synthetic products in the test fixture and reran the baseline before editing application code. 800 successful requests per build and 300 additional ten-session requests. The 40-line preview went from 170 queries to 12. The one-line median increased from 24.93 to 28.83 ms. Compare [all samples, memory definitions and limitations](PERFORMANCE_REPORT.md) before sizing any host.

Run from the activated project environment on a private workstation with PostgreSQL tools and Chrome. Run each benchmark separately. Baseline supplemental probes use an archive of 68ead02 with the updated harness files only.

```powershell
python scripts/check_postgres.py --performance
python scripts/check_postgres.py --repeat-ten
python scripts/check_postgres.py --hot-paths
python scripts/check_postgres.py --report-checks
python scripts/check_postgres.py --audit --rollback
$env:CHROME_BIN="C:\Program Files\Google\Chrome\Application\chrome.exe"
python scripts/check_browser.py
```

PostgreSQL passed 261 tests in 283.35s, including 56 focused checks also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger import, HTTPS redirect, static assets and log redaction passed locally. No migration drift. HSTS warnings W005 and W021 await domain review. Focused cases overlap the full suite. Full export authorization is rechecked after generation. Regression tests include revocation of export, warehouse and subscription access before delivery, concurrent posting, mixed tiers and tax, and forced temporary file rollover.

Next task P22-05H requires operator and API-owner agreement on latency, memory, worker and temporary storage budgets, client credential lifecycle, representative datasets and authorization for staging. Include large PDF and print exports and concurrent posting. No load testing of shared infrastructure. Stop at Phase 22.5. **NOT READY**.

## P22-04 · Interrupted session recovery

Started at e47dbdb. The working tree held the accounting runner option and an untracked regression file. No corresponding service repair or migration existed. The baseline reproduced eight missing rejections with ten passes. Three subsequent failures compared list and tuple shapes. Corrected expected containers while retaining the monetary values. Extended the original tests and runner.

Updated accounting calendar and services, trading allocations and accounting.0003_posting_controls. [Controls, migration and independent calculations](ACCOUNTING_CONTROLS.md) detail seal checks, locked coverage, reversal integrity, day cutoffs and bank reconciliation. The demo had zero duplicate reversals and zero unsealed documents. Before applying 0003 we saved before-accounting-20261219192056.dump outside Git and verified its archive listing. Local migrate --check and Django check passed. A read-only check of six demo documents found zero stock discrepancies or missing positive non-order journals. The restarted loopback server returned the home page, directed anonymous workspace and operator access to login and rejected anonymous warehouse API access with 403.

Run from the activated environment with PostgreSQL tools and Chrome available.

```powershell
python scripts/check_postgres.py --accounting
python scripts/check_postgres.py --audit --rollback
$env:CHROME_BIN="C:\Program Files\Google\Chrome\Application\chrome.exe"
python scripts/check_browser.py
```

PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. Focused cases overlap the full suite. The disposable database migrated 0003 → 0002 → 0003. The local demo stayed on 0003. No deployment. Next action is P22-04F, independent finance review of the documented fixtures and outstanding scope. Stop at 22.4. **NOT READY**.

## P22-03 · F05 MFA

Started at clean a0bc1b3. Changes cover authentication models, account pages, middleware, session API, settings, migration, CLI, dependency notices, OpenAPI, tests, browser harness and manuals. [MFA guide](MFA.md) includes activation, recovery, deployment and rollback. Keep MFA_MASTER_KEY stable and separate from the database and Django secret. Staff and superusers must enroll on next sign-in. No account was pre-enrolled in the demo.

The first Chrome run stopped at enrollment because no-referrer caused a null origin on POST. Same-origin preserved CSRF validation. The first full run had 236 passes and two failures. The entry-point test now verifies forced pairing on promotion. The API challenge uses a DRF POST endpoint matching the OpenAPI contract. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. The focused test count overlaps the full suite. The Chrome run exercised a synthetic administrator with a generated TOTP. Physical phones and external recovery operations remain untested.

Repeat in the configured environment with python scripts/check_postgres.py --mfa, python scripts/check_postgres.py --audit --rollback and python scripts/check_browser.py. Dependency and Django checks passed. The local PostgreSQL demo dump index was checked before applying authentication.0002_mfa. The development server restarted on 127.0.0.1 port 8000 with a new private demo-only key in the existing local settings outside Git. Home returned 200. Anonymous MFA, app and platform requests redirected to sign-in. No live deployment.

Stop after 22.3. F05 remains open pending hosted cache and session tests, rollout and independent review. Next proposed work is F07 finance fixture agreement and posting controls, subject to instruction.

## Phase 22.2 history

## P22-02 / P16-08

Started at clean 8b2b4d2. See [warehouse rules, operating steps and commands](WAREHOUSE_ACCESS.md). The tenants app owns assignment persistence, membership edits and scope queries. Updated trading, POS, corrections, accounting, industry, engagement, integrations, workspace navigation and owner configuration export. Updated regression fixtures for explicit grants, including separate reviewer access to both transfer endpoints.

The first audit run reported 227 passes and two failures. The messaging scope was too broad in its warehouse requirements and a serial transfer reviewer lacked the new destination. Separated message reconciliation from full-branch feeds and explicitly assigned the reviewer. Additional checkout history, count, adjustment and warranty checks were added. Final local checks passed 231 PostgreSQL tests in 244.79 seconds, including the 22 focused tests also run separately, and 23 Chrome workflows. Upgrade inherited the legacy location. Restored stock and journal checks, eight cron commands, prior-code reads, log redaction, Passenger, static assets and HTTPS redirects passed in disposable environments. Deployment warnings W005 and W021 remain.

Backed up the loopback demo outside Git and checked the dump index before applying tenants.0005. One expected location assignment matched. Migration check and Django check passed. Local Django launched with manage.py runserver 127.0.0.1:8000 --noreload. Public home returned 200, app, platform and member form redirected to login and anonymous warehouse API returned 403. No live deployment.

Stop after 22.2. F05 stays open for MFA, hosted session and cache checks and independent review. Proposed next task is F07 finance fixture approval and posting review, subject to user direction. Keep release and pilot on hold.

## Phase 22.1 history

P22-01 · Documentation only at 356da62. Reconciled 13 Phase 21 findings to the 15 original audit tasks excluding locally accepted F04 and F06. [Tracker](PHASE_22_ISSUE_TRACKER.md) records priorities, blockers and proposed tests. [Interim report](PHASE_22_FINAL_REPORT.md) records scope. No new runtime tests or migrations. Previous recovery results below remain historical.

Stop after 22.1. On authorization resume P16-08 under F05. Confirm mapping for existing users, owner access and source versus destination authority before implementing explicit warehouse grants. Keep PostgreSQL. No hosted deployment, customer contact or release.

## Phase 21 history

## P21-R01 recovery

Local main and GitHub main matched 5f06285 at intake. Both diffs and the untracked list were empty. Only Markdown changed since d65ce49. The rc.3 ZIP matched its SHA-256 companion, commit comment and 411 tracked paths. CRC validation passed. Keep it tied to 5f06285. This recovery changes six continuity files only. No release tag or deployment.

The first migration plan timed out while the existing demo cluster was stopped. Started it on 127.0.0.1 port 59233 using its existing data directory. With the local demo environment and virtual environment loaded, `python manage.py migrate --plan` showed no pending operations, `python manage.py makemigrations --check --dry-run` found no model drift and both `python manage.py check` and `python -m pip check` passed. No reset or reseed.

Repeat with `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set to installed Chrome. 223 tests passed in 283.79 seconds and 23 Chrome workflows passed. Restore, eight cron commands, prior-code rollback reads, Passenger, HTTPS redirect, static assets and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain pending domain review. These checks use disposable PostgreSQL databases.

The marker scan in apps, config, scripts, tests and templates found inherited model classes, exception types and a provider protocol declaration. No interrupted implementation surfaced. Trading warehouse choices and posting still use business and branch scope. Correction transfers select destinations from accessible branches. Confirm owner rights, legacy assignments, unassigned staff and transfer authority under P16-08. Then test same-branch restrictions and revocation in views, APIs, exports and queued jobs before reassessment.

## Previous assessment

P21-01 · 2026-12-14 · **NOT READY**. [Commercial release review](COMMERCIAL_RELEASE_REPORT.md) prepared for internal package 1.0.0-rc.3. Local regression passed 223 PostgreSQL tests and 23 Chrome workflows. Deployment checks retain W005 and W021. No application or schema change. [Thirteen parent findings](FINAL_KNOWN_ISSUES.md) remain open, seven at P0. No professional legal approval or real pilot acceptance was documented. Next P16-08 under F05. No tag, public release or deployment.

The input was ca4a576 with application code at d65ce49. Phase 21 adds release documentation only. The evaluation ZIP and SHA-256 companion are local ignored artifacts. Match the ZIP comment to the documentation commit and verify the digest through a trusted channel. Do not treat the earlier rc.2 archive as current. See [verification instructions](INSTALLATION_GUIDE.md) for PostgreSQL audit, Chrome, performance and the full Git history needed for historical rollback.

Resume with warehouse rights for assigned and unassigned staff, owner scope and both sides of transfers. Test revocation across views, APIs, exports and jobs. Preserve every other blocking item and collect approvals outside Git. Reassess the candidate after changes.

## Historical Phase 20

P20-01 · 2026-12-14 · [Controlled pilot preparation](PILOT_TEST_PLAN.md) documented. **HOLD**. No real customer testing, deployment, customer data import or pilot approval. Local PostgreSQL regression passed 223 tests and Chrome passed 23 synthetic workflows. No application change or migration. [Thirteen open items](pilot/FINDINGS.md) include seven P0 gates. Next P16-08 requires an approved warehouse access matrix and revocation tests.

Start with docs/PILOT_TEST_PLAN.md. The sixteen documents under docs/pilot/ contain role guides, private-copy templates, acceptance and incident procedures and the findings register. No Phase 19 sign-off was inferred. Keep the authoritative system and fallback agreed in writing. Entry approval and separate named-store authorization are pending.

Reproduce with python scripts/check_postgres.py --audit --rollback and python scripts/check_browser.py using CHROME_BIN. Review W005 and W021 on the authorized host. Keep actual case evidence outside Git. If a defect is reported, reproduce with synthetic data before any patch.

## Historical Phase 18

P18-01 · 2026-12-14 · Local hardening checks complete. **NOT READY**. [Security review](SECURITY_AUDIT.md) and [load measurements](PERFORMANCE_REPORT.md) record 223 PostgreSQL tests and 23 Chrome workflows passed. Both measured runs completed 800 requests each with zero HTTP errors after fixing benchmark connection retention. Updated 100-client p95 was 5.75 s with ten processing slots. W005 and W021 remain. All 13 open audit items including seven P0 gates carry forward. Next P16-08 requires the warehouse grant matrix and revocation tests.

Changed accounting queries and optional inventory paging, production logging and release checks. Trading 0005 builds trade_branch_date_idx concurrently. It passed the isolated upgrade and local demo validity check. Use python scripts/check_postgres.py --audit --rollback, python scripts/check_browser.py with CHROME_BIN set and python scripts/check_postgres.py --performance separately. Capture sanitized stderr and verify alerts before staging. Review hosted PostgreSQL connection limits, index validity, private media and privileged access before requesting any pilot.

## Historical Phase 17

P17-01 completed on isolated PostgreSQL. [Six-business simulation](BUSINESS_SIMULATION_REPORT.md) matched 110 journals, 236 pairs, stock, subledgers, profit and balance sheets. All 30 foreign invoice substitutions returned 404. Full regression passed 219 tests in 183.98 seconds. Chrome passed 23 workflows. No runtime changes or migrations. Commercial release remains NOT READY with 13 open audit items including seven P0 gates. Next pending work is P16-08 warehouse access rules and revocation tests.

Run python scripts/check_postgres.py --simulation for tests/test_business_simulation.py. The browser runner scripts/browser_smoke.mjs captures two synthetic screenshots with SIMULATION_SCREENSHOTS=1. See the report for exact commands, calculations, fixture corrections and limitations. Earlier phase instructions below are historical. No simulated transactions persist.

## Phase 16 · NOT READY · 2026-12-13

F04 and F06 passed local acceptance. 13 of 15 audit items remain open, including seven P0 gates. F05, F07, F08, F10 and F11 have partial fixes. Earlier status and next-step entries below are historical.

218 PostgreSQL tests and 23 Chrome workflows passed after P16-07. No migration drift. The isolated restore ran eight cron commands and prior Phase 12 code read restored invoice and stock. Passenger import, redirect and static checks passed locally. W005 and W021 remain pending domain review. Django check, migrate --check and pip check passed on the local demo environment.

Local demo migrations pos.0004, trading.0004 and tenants.0004 are applied. Existing seller roles retain receipt access. Review pos.print and assign independent pos.review before operational use. Log into /app/ for business operations or /platform/ as an authorized operator. No deployment.

From the activated environment run python manage.py check, python manage.py migrate --check, python -m pip check and python scripts/check_postgres.py --audit --rollback. Set CHROME_BIN to the Chrome executable and run python scripts/check_browser.py. Use disposable fixtures. No live provider or physical printer was exercised.

Next P16-08 under F05. Agree the warehouse access matrix, including unassigned staff, existing grants, transfers and owner access. Verify revocation across branch views, APIs, exports and queued jobs. Do not deploy or enroll customers.

P16-07 · Label estimated churn and explain missing suspension history. 218 PostgreSQL tests passed in 206.13s and 23 Chrome workflows passed. No migration. Correlation, job alerts and platform load tests remain open. Next P16-08 warehouse access matrix. Commercial release remains blocked.

P16-06 · Separate POS receipt permission and distinguish invoicing from delivery. Applied tenants.0004 locally. 218 PostgreSQL tests and 23 Chrome workflows passed. Existing seller rights preserved. Three paper formats enforce revocation. No new shipment workflow. Hosted controls and real printers remain unverified. Next P16-07 disclose churn limitations. Commercial release remains blocked.

P16-05 · Owner-approved customer group pricing through POS and returns. Applied trading.0004 locally. 46 PostgreSQL tests passed including cross-business rejection, staff denial, minimum, branch, quantity, promotion, stale total and original refund after reassignment. First run had one stale fixture write, corrected without relaxing validation. Next P16-06 receipt access. Commercial release remains blocked.

P16-04 · Meter one unit per successful new POS sale across branches per coverage term. 54 PostgreSQL tests passed including contention, failed posting rollback, replay, collections, expiry and changed limits. No migration or historical backfill. Two provisional tests for a discarded sales freeze had fixture errors before the owner defined the billable event. Original billing tests restored. Next P16-05 owner-assigned customer pricing. Commercial release remains blocked.

P16-03 · Bound ledger API pages and recheck access after nonblocking report reads. 19 PostgreSQL ledger, reporting, accounting and contract tests passed. 31 rows split 25 and 6 with stable balances, full authorized export, 28 HTML queries and zero business row locks. Concurrent posting and revocation passed. No migration. Production load evidence remains open. Next P16-04 prevent sale of unsupported usage caps. Commercial release remains blocked.

P16-02 · Independent immutable approval for closed shift variances. Local pos.0004 applied. PostgreSQL passed 31 variance, POS, accounting and correction tests including concurrent replay. Only the variance review portion is complete. No automatic financial adjustment. Next P16-03 ledger API and read contention. Commercial release remains blocked.

P16-01 · Private responses use no-store by default. PostgreSQL passed 26 release, ledger, tenant and hardening checks. No migration. Proxy verification is open. Next P16-02 independent shift review. Commercial release remains blocked.

## Historical Phase 15 handover

Started clean at 6269e92. Added [final audit](FINAL_AUDIT_REPORT.md), [remediation register](FINAL_FIX_TASKS.md) and tests/test_phase15_audit.py. Updated status, task tracking, release checklist, known issues and changelog. No settings, application, schema, live data or dependency changes.

Reproduce with python manage.py check, python manage.py migrate --check, python -m pip check, python scripts/check_postgres.py --audit --rollback and python scripts/check_browser.py with CHROME_BIN configured. At baseline the PostgreSQL audit passed 205 in 166.39 seconds and Chrome passed 23 workflows. After adding the probes, set PYTEST_ADDOPTS to "-s tests/test_phase15_audit.py" and run python scripts/check_postgres.py on disposable PostgreSQL. Three passed in 25.58 seconds. Clear the variable before a full run. The initial query observation read the log after the next client request had cleared it. The final probe snapshots the queries immediately and measured 23. Read the printed observations even on a green run.

The four crawls saw 439 successful GET responses. They do not exercise every POST or role combination. The ledger API returned the same 31 rows for pages one and two. Treat P15-F05 and P15-F11 as release blockers alongside P14-10B. No commercial sign-off. Await separate authorization before staging or Phase 16.

## Historical handover · Phase 14.10 · 2026-12-13

Clean main 39cb18b through code a18438d. Changed website metadata, discovery endpoints, templates, production settings, signup routing and subscription policy, engagement signing, release scripts and regression tests. Updated project contracts, operator guidance and checklist. No dependencies or migrations added. The local PostgreSQL demo remains migrated through subscriptions.0010. No CMS publications, customer changes or live deployment.

Run python manage.py check, python manage.py migrate --check, python manage.py makemigrations --check --dry-run and python -m pip check. All passed. Run python scripts/check_postgres.py --audit --rollback on disposable PostgreSQL. 205 passed in 194.29s. The audit also exercised eight commands on restore, historical upgrades, prior Phase 12 reads, 43 static files and Passenger startup. HSTS W005 and W021 remain. Run python scripts/check_browser.py with CHROME_BIN set. 23 Chrome workflows passed.

Following the trial copy adjustment and production-mode signup test, set PYTEST_ADDOPTS to "tests/test_phase14_release.py tests/test_signup.py tests/test_website.py tests/test_engagement.py" for python scripts/check_postgres.py. 33 passed in 53.78s. Clear this variable for full runs. Reloaded only localhost. Anonymous /, /robots.txt, /sitemap.xml, /signup/ and /help/?lang=bn returned 200. /app/ and /platform/ returned 302 with noindex.

Stop. Next P14-10B requires explicit approval for an isolated cPanel staging destination. Follow RELEASE_CHECKLIST.md. Do not enable public trials or live payments from these results. Historical K-037 corrected locally. K-039 and K-040 remain.

## Historical handover · Phase 14.9 · 2026-12-13

Started from clean 451bdc2 after verifying Phase 14.8 and applied PostgreSQL migrations through subscriptions.0009. Code cd07a73 modifies apps/subscriptions and apps/website, templates, static/website.css, scripts/browser_smoke.mjs and tests/test_support_analytics.py. See [operating guide](SUPPORT_ANALYTICS.md). Existing owner and platform guards, CMS publication and announcements remain in place.

Local demo applied subscriptions.0010_support_center using python manage.py migrate --noinput. Run python manage.py check, python manage.py migrate --check, python manage.py makemigrations --check --dry-run and python -m pip check. All passed. Reloaded the existing loopback server. Anonymous /help/ returned 200. /platform/support/ and /platform/analytics/ returned 302.

Run python scripts/check_postgres.py --audit --rollback with PostgreSQL tools available. 200 tests passed including upgrade, restore, prior-code read, cron and Passenger checks in the audit process. Deployment checks reported HSTS W005 and W021. After adding the concurrent refund and churn test, a disposable PostgreSQL run with PYTEST_ADDOPTS set to "tests/test_support_analytics.py tests/test_platform_workflows.py tests/test_subscriptions.py" passed 23 overlapping tests. Set CHROME_BIN and run python scripts/check_browser.py. Final result was 23 passing workflows including mobile help search, support and verified collections. No external settlement, CMS publication on the local demo or live deployment.

Review K-038 and existing K-037 before rollout. Stop here. After explicit instruction begin P14-10 by inventorying public SEO metadata and private indexing protections.

## Historical handover · Phase 14.8 · 2026-12-13

Started from clean 27a904b. The existing localhost PostgreSQL cluster was stopped. Started the existing data directory without initialization, then verified the baseline. Added signup demo, acquisition and sales views, platform sales links, public forms, consent constraints, signup attribution, operator templates, styles, demo expiration command, PostgreSQL and browser tests. See [operating guide](DEMO_AND_SALES.md).

Local signup.0002_demo_and_acquisition applied. Use `python manage.py migrate --noinput`, `python manage.py migrate --check`, `python manage.py makemigrations --check --dry-run`, `python manage.py check` and `python -m pip check`. The first check caught a reverse relation collision with merchant FollowUp. Renamed the new platform model SalesNote before generating the migration. No model drift. Local `python manage.py expire_demos` removed zero expired demo shops. Schedule this separately from expire_signups. No new dependency, credentials, CMS publications or deployment.

Local /demo/, /demo/request/ and /contact/sales/ responded 200. /platform/sales/ redirected anonymous visitors to login and returned 200 in a rolled-back operator check. No visible trial offers were present in the local database. Use the existing approval process in SIGNUP.md for real trial enrollment.

Verification commands are `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. Initial audit passed 195 and failed two new operator fixture setups because the test user factory requires a password. Supplied the existing test password. The next audit passed all Phase 14.8 tests and 196 overall, with a separate tenant CRM retry failure. A controlled clock check reproduced K-037 without dispatching anything. The final Chrome run passed 21 workflows including mobile demo sale, reset, inquiry, operator code creation and follow-up.

Code commit 711828b reached GitHub main. The unchanged final PostgreSQL rerun passed 197 tests in 142.13 seconds. Restore, prior-code read, four existing cron commands, 43 static files and Passenger checks passed. HSTS W005 and W021 remain. The pass does not resolve K-037.

Stop at 14.8. Next only after instruction is P14-09, customer support and platform sales analytics. Reuse the existing support tickets, subscription settlement records and verified trial cohort. K-037 needs separate tenant CRM work.

## Historical · Phase 14.7

Started from clean 02e0dd8. Changed subscription models, API, billing, forms, policy, views, portal templates, document snapshots, styles and Chrome checks. Added plans.py, portal.py, reminders.py, send_subscription_reminders, migration 0009_owner_portal, tests/test_subscription_portal.py and the [owner and cron guide](SUBSCRIPTION_PORTAL.md).

Local PostgreSQL migration applied. Verify with `python manage.py migrate --check`, `python manage.py makemigrations --check --dry-run`, `python manage.py check` and `python -m pip check`. A rolled-back demo check used in-memory email and created two notices with zero emails. Owner billing returned 200. The restarted local server redirected anonymous workspace and billing requests to login. No live deployment.

Verification used `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. Initial run had one fixture failure because the proposed downgrade also removed unrelated caps. Separate mixed-change and downgrade assertions now pass. Final run passed 191 in 266.63 seconds and 19 Chrome workflows. Upgrade, isolated restore, prior-code read, four existing cron jobs, Passenger and static checks passed. Deployment warnings W005 and W021 remain. Follow K-035 for hosted SMTP and cron verification. K-034 is unchanged.

Stop at P14-07. On instruction begin P14-08 with demo session isolation and external-effect controls.

## Historical · Phase 14.6

Started from clean fb3142b. Added subscriptions gateway adapters, reconciliation services, sandbox views and routes, models and migration, owner and operator templates, a management command, configuration example, PostgreSQL tests, Chrome fixtures and [acceptance guide](SUBSCRIPTION_SANDBOX.md). The manual billing service is unchanged. No new dependency or deployment.

The local demo has subscriptions.0008_sandbox_reconciliation applied. Check with `python manage.py migrate --check`, `python manage.py makemigrations --check --dry-run`, `python manage.py check` and `python -m pip check`. The new command `python manage.py reconcile_subscription_sandbox --limit 1` processed zero demo attempts. The queue returned 200 for an active superuser in a rolled-back check and redirected anonymous requests to login. No credential or real payment data was added.

Run `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. Initial audit had one IPN test failure because the test sent multipart data. The corrected test checks rejection of multipart and tampered forms and acceptance of a signed URL-encoded form. Final audit passed 180 tests in 155.57s plus upgrade, restore, prior-code read, four existing cron commands, static and Passenger checks. Chrome passed 18 workflows including mock initiation and operator visibility. W005 and W021 remain.

Next within P14-06 is P14-06B authorized test merchant onboarding and hosted callback verification under K-034. Keep paid activation disabled. Do not begin 14.7 without instruction.

## Historical · Phase 14.5

GitHub main includes a1869bb for signup and onboarding and c37b072 for manual checkout. Previous delivery blockers below are historical. No production deployment. Changed subscriptions models, billing, forms, views, API, routes, templates, shared website image validation, browser fixtures, subscription tests and operating documentation. See [manual checkout](MANUAL_CHECKOUT.md).

Run `python manage.py migrate --noinput`, `python manage.py migrate --check`, `python manage.py makemigrations --check --dry-run`, `python manage.py check` and `python -m pip check`. Local subscriptions.0007_manual_checkout applied. No drift or dependency issues. The local demo returned 200 for owner checkout, redirected anonymous requests to login and has one sellable price. Both payment methods remain disabled until authorized instructions are saved.

Verification used `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. After a startup timeout Chrome exposed missing GET defaults. Fixed the unbound form and verified all 17 workflows. First full run had 161 passes and three failures involving JPEG handling and the previous unconfigured browser form fixture. Updated the validator and portal test. Focused subscription tests passed 17 cases. Final full run passed 164 in 134.43 seconds. W005 and W021 remain.

Stop here. Next only after approval is P14-06. Begin by reviewing official provider sandbox requirements and existing integration contracts before wiring automatic payment verification.

## Historical · Phase 14.4

P14-04 completed locally. Preserve both unstaged phases including apps/signup and apps/onboarding. Git delivery remains pending following the earlier review described below. No deployment. Added onboarding model, migration, services, forms, workspace route, templates and CSS, shared industry defaults, signup reuse, POS default tax, tests/test_onboarding.py and scripts/browser_smoke.mjs coverage. See [owner instructions](ONBOARDING.md).

With PostgreSQL configured, run `python manage.py migrate --noinput`, `python manage.py migrate --check`, `python manage.py makemigrations --check --dry-run` and `python manage.py check`. Local onboarding.0001_initial applied. No pending changes. Run `python scripts/check_postgres.py --audit --rollback` and with CHROME_BIN set run `python scripts/check_browser.py`. Results were 161 passed in 143.49s and 16 Chrome workflows passed after correcting the browser harness to navigate home after logout. Local demo restarted without reseeding. Anonymous setup redirects to login and demo owner access returned 200 in a rolled-back check.

Stop at 14.4. On approval start P14-05 by reviewing existing subscription invoice and manual verification services for idempotent checkout. See K-032 and deployment warnings before release.

## Historical · Phase 14.3 recovery

Git delivery remains pending. Automatic approval review rejected the combined commit and direct push to main before execution because of the scope and default-branch impact. Local HEAD remains 69df272 with the Phase 14.3 files unstaged, including untracked signup files. Preserve those files and verify Git status before continuing. No remote update was made.

Last pre-recovery commit 69df272. Sixteen tracked changes and fifteen untracked files were present, including apps/signup, signup.0001_initial, registration templates and tests/test_signup.py. The prior PostgreSQL run had no recoverable final output. Reviewed the services, routes, identity and subscription changes, browser fixtures, test cases and migration. No outstanding TODO markers or migration mismatch found in the inspected Python code. Preserved the implementation and completed missing operator, deployment, security, schema, status and release documentation.

The local PostgreSQL cluster and Django demo had stopped. Restarted the existing seeded instance on loopback without reinitialization. Public /pricing/ and /signup/ returned 200. Unauthenticated /platform/offers/ and /app/ redirected to login. No existing internal package or legal draft was published. See [SIGNUP.md](SIGNUP.md) for the setup prerequisites.

Use the project virtual environment. Run `python manage.py showmigrations signup subscriptions website`, `python manage.py migrate --plan` and `python -m pip check`. On a new configured database apply `python manage.py migrate --noinput`. Recheck with `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. The recovery run passed 156 PostgreSQL tests and 15 Chrome workflows. No new dependency. Schedule `python manage.py expire_signups` in the intended hosting environment. Live messaging and host controls remain unverified.

Stop here. Next after explicit approval is P14-04. Start with membership-protected progress storage and resume rules. Reuse the existing provisioned branch, warehouse, units and register. Do not create duplicate defaults.

## Phase 14.2 history

P14-02 began on clean c0e97fc. Changed apps/website including migration, selectors, editors, public views and services, apps/subscriptions/urls.py, settings, platform navigation, website templates and CSS, tests/test_cms.py, browser scripts and project documentation. No new package. Follow [the editor guide](WEBSITE_CMS.md). The local demo at /platform/website/ was restarted after applying website.0001_initial. Existing accounts and tenant records were preserved. No demo posts were published to this database.

Run `python manage.py migrate --plan`, `python manage.py migrate --noinput` and `python manage.py migrate --check` on a configured development database. Run `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. Results were 144 tests and 14 Chrome checks passing. Review K-030 for field preview, review responsibilities and archive growth. The previous HSTS warnings remain.

Stop at 14.2. After explicit instruction P14-03 starts with public eligibility for pricing editions. Preserve the existing signup and onboarding services and never derive payable amounts or entitlements from CMS copy.

## Phase 14.1 history

Started from clean e6b70f9. P14-01 adds apps/website, templates/website, website CSS/JS, two local vendor assets with licenses, tests/test_website.py and browser coverage. Changed URL configuration, authentication landing destination, tenant redirects, subscription names, navigation templates, test paths and project contracts. PostgreSQL and Passenger remain unchanged. No migration.

Follow-up from aecddb2 adds three feature guides and related industry links in apps/website, templates/website/page.html and static/website.css. apps/subscriptions/policy.py shares initial trial eligibility with public presentation. Existing terms are preserved. Regression checks live in tests/test_website.py and scripts/browser_smoke.mjs. No new dependencies.

Run `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN configured. Final results were 132 passing tests and 13 Chrome workflows. In a configured development environment run `python manage.py runserver 127.0.0.1:8000`. Confirm public /, authenticated /app/ and operator /platform/. The existing local demo launcher was restarted, preserving its data. Refresh old workspace bookmarks to /app/.

Stop at 14.1. Next P14-02 after instruction. Start with CMS revision storage and platform-only draft editing, publication audit and tests that unpublished data stays private. Migrate both languages from apps/website/content.py and template copy. Keep current legal copy in draft and exclude unauthorised endorsements. See K-028 and the open audit gates.

## Phase 13 history

## AUD-001 · 1.0.0-rc.2

Use rc.2 for isolated staging. Starting revision 9537dd8. Changed apps/integrations/services.py and views.py to check current permissions and provider scope, tests/test_hardening.py for two regressions, README, changelog, decisions, issues, tasks, status, checklist and this handover. No schema or dependency change. PostgreSQL passed 123 tests, Chrome passed 11 checks. See [verification commands and open gates](RELEASE_CHECKLIST.md). Run browser tests with CHROME_BIN set. Build with `git archive --format=zip --prefix=SmartHisab-ERP-1.0.0-rc.2/ --output=SmartHisab-ERP-1.0.0-rc.2.zip HEAD` at the audited commit.

Next AUD-002 · obtain finance and product decisions for independent shift variance approval and usage metering. Require tests for self-approval denial, duplicate events, quota enforcement and audit records. P13-V01 needs a separately authorized host. No live operations performed.

## Historical rc.1 evidence

The 1.0.0-rc.1 source candidate adds passenger_wsgi.py, production settings and .env.example changes, scripts/check_release.py and the extended PostgreSQL runner. Installation, onboarding, license inventory, recovery, release notes and gate status are linked from README.md. Use a new private release directory with a dedicated static root. Existing hosts must explicitly opt into HSTS subdomains after domain review.

In the Git checkout run `python scripts/check_postgres.py --audit --rollback`, `python scripts/check_browser.py` with CHROME_BIN configured, and `python -m pip check`. Results are in PROJECT_STATUS.md. Rebuild with `git archive --format=zip --prefix=SmartHisab-ERP-1.0.0-rc.1/ --output=SmartHisab-ERP-1.0.0-rc.1.zip HEAD` at the candidate revision. Verify the archive comment against the expected commit and compare the supplied digest before extraction.

## Phase 12 history

Started from clean da02b61. Changes cover catalogue import checks, POS barcode lookup, integration stock projection, job listing queries, webhook validation, tests/test_hardening.py, scripts/check_postgres.py and scripts/audit_restore.py. No application migration is required. Database settings and tests use PostgreSQL exclusively.

Run `python scripts/check_postgres.py --audit` with pg_dump, pg_restore and the existing PostgreSQL tools on PATH. Set CHROME_BIN and run `python scripts/check_browser.py`. Check `python -m pip check` and `npm audit --prefix scripts --package-lock-only --ignore-scripts`. See PROJECT_STATUS.md for actual measurements and KNOWN_ISSUES.md for the remaining staging work.

## Phase 11 history

Started at clean cf79bf9. New code is under apps/industry and templates/industry. Existing trading, corrections and POS posting call the tracking allocator in their original atomic transactions. The POS receipt shows sold identifiers. Table billing uses normal checkout. Changes also cover tenant grants, subscription features, workspace navigation, printable KOT, the API contract and PostgreSQL/Chrome fixtures.

With a configured PostgreSQL environment run `python manage.py migrate` for industry/0001_initial and industry/0002_trace_guards. Existing businesses start with no profile, rules or synthetic historical serials. To opt in, grant the edition features and use the branch Industry operations page. [Industry setup and operator workflows](INDUSTRY.md)

Run `python scripts/check_postgres.py` for migrations, historical-data checks and pytest. Set CHROME_BIN to the local Chrome executable and run `python scripts/check_browser.py`. Both use disposable PostgreSQL fixtures. Current results are in PROJECT_STATUS.md. Physical equipment, legacy-stock onboarding and optional manufacturing/payroll remain recorded separately.

## Phase 10 history

Phase 10 began from clean main at af4fec1. Changes are in apps/integrations, subscription features and tenant grants, the branch workspace, URL configuration, templates, API contracts, regression and browser fixtures. Migration integrations/0001_initial creates the scoped connection, job, mapping and mock-provider tables. An upgrade leaves historical businesses disconnected until an authorized operator enables the feature and creates a connection.

With the project PostgreSQL environment configured, run `python manage.py migrate`. Give the edition the integrations feature, grant integrations.manage, open a branch and use Integrations. The runbook documents per-connection secrets, fixture scope, acceptable outcomes and cron commands. Run `python scripts/check_postgres.py`, then `python scripts/check_browser.py` with CHROME_BIN set to Chrome. See [integration operations](INTEGRATIONS.md) and [verification results](PROJECT_STATUS.md).

## Phase 09 history

Recovery began at b2c94db with 16 tracked working-tree edits and the engagement app, two migrations, templates and seven regression tests outside the last commit. POS pricing/posting, corrections, the chart and the browser runner already contained Phase 09 changes. The task backlog and handover still described Phase 08. Recovery preserved those files, guarded stale consent edits and key rotation replays, added reverse SQL to the ledger-guard migration, checked the local email/SMS paths and updated the contracts.

Install the repository requirements. Apply engagement/0001_initial and engagement/0002_scoped_ledgers through normal Django migrations. Check for reserved chart conflicts under K-016 before upgrading a persistent database. No new packages are needed. Existing subscriptions require explicit entitlement changes. apps/engagement owns branch CRM, consent, rewards, commissions, publication and the notification queue. The POS and return services call its benefit posting hooks inside the original transaction. Deployment settings, default simulated delivery and cron commands are in CPANEL_DEPLOYMENT.md.

Run `.\.venv\Scripts\python.exe scripts/check_postgres.py`. For browser acceptance, set CHROME_BIN to the Chrome executable and run `.\.venv\Scripts\python.exe scripts/check_browser.py`. Both runners create isolated databases. See PROJECT_STATUS.md for actual results and KNOWN_ISSUES.md for live-provider and hosting checks.

The December 12 recovery found 48 staged files plus two unstaged continuity updates on the Phase 08 commit. Verification passed on disposable PostgreSQL and in Chrome. Resume with P10-001 after Phase 10 authorization. See PROJECT_STATUS.md for the test result.

## Phase 08 history

Recovery started at 3464be7. Seventeen tracked files had edits. Dashboard queries, PDF and spreadsheet rendering, font and chart assets, import batch migration, localized templates and regression tests were present outside the last commit. Project status and both backlog items still pointed to Phase 07 or pending work. Recovery retained the implementation, verified independent expired export/read policies and migration totals, serialized PDF font usage, preserved Excel precision and repaired an early click on a deferred return-form control. Apply catalogue/0003_productimport with normal migrations.

Use the accounting entitlement and books.view for the branch dashboard. Add books.export for downloads and the print route. Reports share the verified branch and date selectors. From Product catalogue → Import templates, upload the CSV or Products workbook, review errors, then apply a ready batch from the same branch as the same user with product.edit and product.import. Replaying the batch returns its recorded state.

Install the pinned requirements and preserve the vendored assets and notices. Run `.\.venv\Scripts\python.exe scripts/check_postgres.py` and, with CHROME_BIN set, `.\.venv\Scripts\python.exe scripts/check_browser.py`. Both use disposable PostgreSQL clusters. PROJECT_STATUS.md records the latest run. See K-014 for release-stage checks.

## Phase 07 history

Recovery started at 69d6c57 with nine modified tracked files and untracked accounting services, views, templates and two migrations. The backlog still showed both Phase 07 tasks pending. There were no accounting tests or Phase 07 handover. Recovery retained that work, checked posting guards, and added regression coverage for earlier business modules, migration upgrades, independent PostgreSQL sessions and Chrome.

The accounting app owns account metadata, fiscal years and periods, voucher reasons, bank statements and matches. Financial statements read posted trading journal pairs. POS, purchasing and corrections share period checks and the PostgreSQL document guard. Historical journals need no rewrite. Apply accounting/0001_initial and accounting/0002_period_guards with the regular migration runner. Existing subscription editions must explicitly include accounting for access.

From the repository root run `.\.venv\Scripts\python.exe scripts/check_postgres.py`. Set `CHROME_BIN` to the Chrome executable, then run `.\.venv\Scripts\python.exe scripts/check_browser.py`. Both use isolated PostgreSQL data directories. See PROJECT_STATUS.md for results and KNOWN_ISSUES.md for bank and staging constraints.

## Phase 06 history

Recovery began at b8d876e with the corrections models, proposal and posting services, and two uncommitted generated migrations present. The Phase 05 status and backlog still described P06-001 as pending. No correction routes, templates, receipt credit guard upgrade or Phase 06 tests existed. Preserve the original schema migrations and apply corrections/0002_posting_guards after corrections/0001_initial and pos/0003_receipt_credit.

apps/corrections owns approval, source allocations, settlement, movement planning, inventory cutoffs and custody transitions. The POS service applies linked exchange allowance and customer credit, recomputes collectible due and subtracts cash refunds from the drawer. Purchasing applies supplier credits and reduces the original payable by posted returns. Separate transfer document types keep incoming transfers out of purchasing. The web entry points, templates and static/corrections.js support full or partial proposals, eligible quantity lookup, approval, posting and credit note review. docs/API_SPEC.md and openapi.json describe the equivalent session API.

Use a subscription edition with corrections enabled, a branch warehouse and separate users for submission and approval. Assign correct.request, correct.approve and correct.post according to duties. An exchange also requires pos.sell and an open shift. Existing editions retain their published feature set. The PostgreSQL and Chrome commands in Reproduce exercise the complete local gate. scripts/check_postgres.py seeds a Phase 05 receipt before applying the recovered migrations; tests/test_corrections.py covers the financial and inventory invariants. PROJECT_STATUS.md records actual verification. No persistent PostgreSQL credentials were present for a shared-database migration.

## Phase 05 history


Started from clean commit 8fdc11d. The pos app owns register, shift, tax rule, saved cart and receipt models, the server pricing and posting services, and the POS web/API entry points. The trading ledger supplies stock movements, balances, control accounts, audit and outbox records. The catalogue supplies variations and applicable prices. Templates under templates/pos and static/pos.js and pos.css implement the cashier workflow. Financial input is recomputed on the server. Receipt numbers, component valuation and tender allocation are fixed at posting.

Apply trading/0003_movement_average_precision and pos/0001_initial and 0002_posting_integrity with normal Django migrations. Historical balances and purchase entries require no conversion. Run the PostgreSQL and Chrome commands below, then consult PROJECT_STATUS.md for accepted results. Enable the POS feature on the relevant subscription edition and grant pos.sell to cashiers. Setup staff also need pos.setup. Optional grants are pos.discount and pos.credit. Use a branch register attached to a stocked warehouse. Manual bank acceptance, physical device compatibility and staging load are recorded in KNOWN_ISSUES.md.

## Phase 04 history

The pre-Phase 05 database review confirmed that manage.py, WSGI, pytest and the browser runner all resolve to PostgreSQL. The historical local development file is outside Git and unused by Django. No persistent target database was supplied for transferring legacy data. See PROJECT_STATUS.md for the verification result.

Started from clean commit 1af4b73. The trading app contains models, posting services, session routes, contact forms and branch read views. Its two migrations add the schema and PostgreSQL protection for posted records. Templates under templates/trading and static/trade-lines.js support multiline orders and receipts. The tenant workspace, grants and subscription features expose the new workflows. tests/test_trading.py exercises valuation, rollback, idempotency, allocation, reversals, scope and independent PostgreSQL connections. The browser and migration runners now exercise the purchase flow and a populated catalogue upgrade respectively. Exact results are in PROJECT_STATUS.md.

For local acceptance use the project interpreter to run `scripts/check_postgres.py`. Install the existing locked browser QA dependencies, set CHROME_BIN, then run `scripts/check_browser.py`. Both create their own temporary PostgreSQL cluster. For an ongoing workspace, export PGHOST, PGPORT, PGUSER, PGPASSWORD and PGDATABASE for a dedicated PostgreSQL database before running the manage.py commands below. Select or publish an edition with purchasing, assign the relevant trade grants, choose a branch and open Stock and purchasing. Create a stock unit, product, branch warehouse and supplier before receiving goods.

## Phase 03 history

Recovery began at 2738a7f with an uncommitted catalogue app, browser workflows, tests and migrations. The development database already recorded both catalogue migrations. Review found stale handover and API documentation, a failing browser label decoder and invalid JSON shapes that could raise a server error. The fixes preserve the original migrations and business data.

The catalogue app owns models, migrations, scoped selectors, forms, mutation services, private image delivery, label generation, template validation, HTML views and session API. Its entry points are wired through config, workspace navigation, tenant grants and subscription features. Tests live in tests/test_catalogue.py and tests/test_contracts.py. The browser harness and its locked test-only dependencies live in scripts/. PROJECT_STATUS.md records the accepted results. To exercise the UI, select a business with the catalogue entitlement, add a unit under catalogue setup and create a product.

## Earlier implementation
The recovered application includes Phase 01 identity/tenancy and Phase 02 SaaS administration. Phase 04 switched development to PostgreSQL. Production requires PostgreSQL and TLS. Use PROJECT_STATUS.md for counts and KNOWN_ISSUES.md for unverified hosting work.

## Recovery and subscription files

Git history ended at bc07709 when recovery began. Untracked subscription code, portal templates and tests were present alongside modified tenant entry points. The migration recorder showed subscriptions 0001–0003 applied. Recovery preserved those files, added incremental migrations 0004–0006, and repaired billing history constraints, invoice withdrawal/replay, legacy conversion, metering maintenance and branch data visibility. No new packages were required.

apps/subscriptions/models.py defines package editions, prices, coverage, schedules, invoices, receipts, metering, support and audit. billing.py handles posting and review. policy.py enforces access and quotas. support.py owns the ticket/grant services. views.py, api.py, forms.py and templates/subscriptions expose operator and owner workflows. The management commands process due timestamps. The tenant forms, selectors, views and services apply effective entitlements. tests/test_subscriptions.py and tests/test_platform_workflows.py cover the new rules. The PostgreSQL runner now verifies an upgrade as well as fresh installation. Chrome exercises renewal through the owner form.

## Files and responsibilities
- manage.py, config/settings, config/urls.py, config/api_errors.py, config/wsgi.py, .env.example, requirements files and pytest.ini configure the application.
- apps/authentication owns User, normalized email login, database-backed throttling and password setup/reset. apps/tenants owns models, verified context, grants, forms, mutation services, audit, HTML/API views and migrations.
- templates and static supply accounts, workspace selection and management screens. tests exercise identity, tenant/branch boundaries, audit, HTTP contracts and PostgreSQL constraints. scripts/check_postgres.py starts and stops a disposable local cluster. scripts/check_browser.py and browser_smoke.mjs run a disposable Chrome browser workflow.
- README, CHANGELOG, THIRD_PARTY, ARCHITECTURE, API_SPEC, openapi.json, BUSINESS_RULES, DECISIONS, KNOWN_ISSUES, TASKS, TESTING and PROJECT_STATUS record the accepted baseline.

## Reproduce
From the repository root, activate the venv or call its interpreter directly. PostgreSQL verification requires initdb, pg_ctl, psql, createdb and a loadable libpq. Run as a regular OS user permitted to start a local server and create temporary files. The script uses a private temporary data directory, loopback port and generated credentials. It leaves the existing PostgreSQL instance untouched.

```powershell
git status --short --branch
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pip check
.\.venv\Scripts\python.exe manage.py check
.\.venv\Scripts\python.exe manage.py migrate --noinput
.\.venv\Scripts\python.exe manage.py migrate --check
.\.venv\Scripts\python.exe manage.py makemigrations --check --dry-run
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe scripts/check_postgres.py
$env:CHROME_BIN = 'C:\Program Files\Google\Chrome\Application\chrome.exe'
npm.cmd ci --prefix scripts --ignore-scripts
.\.venv\Scripts\python.exe scripts/check_browser.py
.\.venv\Scripts\python.exe manage.py runserver
```

The browser check uses Node 24+ as a local Chrome test client. Production uses Python/WSGI. For the deployment configuration check, export .env.example variables in the process environment and run `python manage.py check --deploy --settings=config.settings.production`. For sandbox Git ownership errors, pass a per-command safe.directory for this specific trusted checkout (K-004).

## Next implementation step
P13-V01 requires an authorized staging host. Follow RELEASE_CHECKLIST.md and record owner evidence before any live decision. P10-V01 awaits provider access and P11-002 awaits optional module requirements.

For local Phase 02 operator setup, run `python manage.py createsuperuser`, then open /platform/ and publish an offer. Select its trial in Platform settings. The owner billing page is available from the selected workspace. Run `python manage.py schedule_subscription_expiry --limit 200` and `python manage.py schedule_subscription_renewals --limit 200` with that environment's credentials. Live cron and provider-side payment verification were outside this local run.
