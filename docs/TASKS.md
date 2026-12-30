# Task backlog

UI-33-39 · Review complete. UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

UI-33-38 · Local verification complete. UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY.

UI-33-37 · Local scope complete. UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY.

UI-33-36 · Local review preparation complete. UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY.

UI-33-35 · Local handoff complete. UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

UI-33-34 · Local preparation complete. UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

UI-33-33 · Local checks complete. UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY.

UI-33-32 · Local scope complete. UI-33.32 · 30 December 2026 · [Backup and monitoring](UI_33_BACKUP_MONITORING.md). Local archive 236602bbb06b from 55891fb. Monitoring 92 passed, snapshot and legacy restore 20 passed each. F03 blocked, F10 partial, 39.3 and 08.2 open. Pilot HOLD. Commercial release NOT READY.

UI-33-31 · Local scope complete. UI-33.31 · 30 December 2026 · [Local hosting review](UI_33_HOSTING_CAPACITY.md). Archive a984dc052121 from d75cce1, 52 assets matched, 30 deployment tests passed, 800 local requests without HTTP errors. No authorized host. F01 blocked, F11 partial, pilot HOLD and commercial release NOT READY.

UI-33-30 · Local scope complete. UI-33.30 · 30 December 2026 · [Device and receipt preparation](UI_33_DEVICE_ACCEPTANCE.md) passed 40 PostgreSQL tests and 76 Chrome checkpoints on rerun. Local scope only. Physical devices, printer and first-time participant evidence still outstanding. Pilot HOLD, commercial release NOT READY.

UI-33-29 · Local review complete. UI-33.29 · 30 December 2026 · [Navigation review](UI_33_NAVIGATION.md) passed 78 PostgreSQL tests and 75 Chrome checkpoints with a 420 s suite watchdog after two 240 s timeouts. Fixed public menu focus on resize. Both CMS destination tags and six bilingual role walks verified. F13 and F14 remain partial. Pilot HOLD, release NOT READY.

UI-33-28 · Local engineering checks complete. UI-33.28 · 29 December 2026 · [Two-day reconciliation](UI_33_FINANCE_CLOSE.md) matched. PostgreSQL finance suite 88 passed in 250.18 s. Expanded case rerun individually passed in 84.47 s. No Django issues or migration drift. F07 independent sign-off outstanding. Pilot HOLD, release NOT READY.

UI-33-27 · Engineering regression complete. UI-33.27 · 28 December 2026 · [Local access review](UI_33_ACCESS_REVIEW.md) passed 125 tests in 162.94 s. No Django check issues or migration drift. Independent P22-08-R1A and hosted verification pending. Pilot HOLD, release NOT READY.

UI-33-26 · Review complete. UI-33.26 · 28 December 2026 · [Commercial review](UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment. Next independent P22-08-R1A and F07 sign-offs.

UI-33-25 · Local scope complete. UI-33.25 · 28 December 2026 · [Local practice session](UI_33_DEVICE_SESSION.md) ready. 59 tests passed, 74 Chrome checkpoints passed and two synthetic HTTP registrations verified English and Bangla. D.3 and 38.3 still require human and physical device evidence. Pilot HOLD, release NOT READY.

UI-33-24 · Local review complete. UI-33.24 · 28 December 2026 · [Manual billing review](UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY. Proposed UI-33.25 · prepare a supervised physical device and first-owner acceptance session against an isolated test shop, subject to participant and device availability.

UI-33-23 · Local implementation complete. UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY. Proposed UI-33.24 · F02 local manual subscription payment reconciliation and first-release control evidence. No live provider calls.

UI-33-22 · UI-33.22 · 28 December 2026 · [Local hosting review](UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY. Proposed UI-33.23 · F03 local encrypted backup and recovery readiness review. No hosted actions.

UI-33-21 · Local checks and PDF optimization complete. UI-33.21 · 28 December 2026 · [Local F11 review](UI_33_API_REVIEW.md) finished. 52 PostgreSQL tests passed in 85.82 s. Django checks clear, no migration drift. Separate 800-request run had zero HTTP errors but 100-session p95 was 7816.1 ms. F11 open, pilot HOLD, commercial release NOT READY. Proposed UI-33.22 · F01 review of production configuration and staging prerequisites, local only.

UI-33-20 · Local worksheet and regression complete. UI-33.20 · 27 December 2026 · [Finance review](UI_33_FINANCE_REVIEW.md) passed 87 tests in 73.13 s on disposable PostgreSQL. Fifteen vouchers, stock, open items and reports reconciled locally. Django checks clear, no migration drift. F07 independent finance sign-off pending. Pilot HOLD, release NOT READY. Proposed UI-33.21 · F11 local API pagination, access revocation and export performance evidence. No hosted load tests.

UI-33-19 · Local implementation and regression checks complete. UI-33.19 · 27 December 2026 · [Owner export](UI_33_OWNER_PORTABILITY.md) adds four tenant-scoped projections and bilingual privacy guidance. Disposable PostgreSQL --export-review passed 82 tests in 84.58 s. Django checks clear, no migration drift. P22-08-R1A independent review remains open. Pilot HOLD, release NOT READY. Next proposed UI-33.20 · prepare F07 finance review with independent expected amounts for purchases, VAT, landed cost, returns, payment fees and recurring expenses.

UI-33-18 · Local [P22-08-R1A evidence pack](UI_33_EXPORT_REVIEW.md) complete. 46 tests passed. Independent sign-off pending. UI-33-19 proposed · F03 portability decisions for four omitted tenant models.

UI-33-17 · Local scope controls and [roadmap](UI_33_RELEASE_ROADMAP.md) complete. 81 targeted checks passed. J.2, 39.3, 08.2, 38.3 and D.3 remain open. Proposed UI-33-18 · prepare P22-08-R1A review pack.

UI-33-16 · 2026-12-27 · First-owner local acceptance and manual preparation complete. Disposable PostgreSQL 59 passed in 200.42s, Django clean, no migration drift. Chrome 74 checkpoints plus independent receipt, inventory and journal checks. D.3 requires observation of an actual first-time owner. 11 original partials open. Release NOT READY. [Observer form](UI_33_FIRST_OWNER.md). Next proposed UI-33.17 · confirm release scope for the 11 open criteria and identify available external evidence. Do not close D.3 or 38.3 from automated checks.

UI-33-15 · 2026-12-27 · Local language guard checks passed. PostgreSQL 92 passed in 120.51s. Chrome 73 checkpoints including touch and keyboard cancellation, focus, discard and empty deposit history. No migration. 38.3 still requires physical Android and shop laptop evidence. 11 original partials open. Release NOT READY. [Checklist](UI_33_DEVICE_CHECKS.md). Next record real device results. Proposed UI-33.16 · D.3 observe first-time owner setup in an isolated test shop.

UI-33-14 · 2026-12-26 · 25.3 manual card and wallet controls verified locally. Disposable PostgreSQL 73 passed in 66.00s including concurrent confirmation and schema round trip. Chrome 72 checkpoints including separate card and bank controls. Django clean, no migration drift. Inventory 1587 controls, 148 routes, 121 models. 11 original partials open. Release NOT READY. [Local acceptance](UI_33_CARDS.md). Next proposed UI-33.15 · 38.3 verify language switching and validation on physical Android and shop laptop. 38.2 currency scope still awaits confirmation.

UI-33-13 · 2026-12-26 · BDT and Dhaka midnight behavior verified locally. PostgreSQL 58 passed in 80.86s, Chrome 71 checkpoints, Django clean, no migration. 38.2 remains open pending owner confirmation of release scope. 12 original partials open. Release NOT READY. [Evidence](UI_33_BUSINESS_DATE.md). Next confirm 38.2 before changing currency or cutoff policies. Proposed UI-33.14 · 25.3 decide whether card settlement needs a separate account.

UI-33-12 · 2026-12-26 · Local WooCommerce verification complete. PostgreSQL 30 passed in 34.40s, Django check clean, no migration drift. Variable orders without a variation now require review. 33.1 and 33.2 remain blocked on real transport and an authorized isolated store. 12 original partials open. Release NOT READY. [Evidence](UI_33_WOO.md). Next proposed UI-33.13 · 38.2 confirm whether the BDT and Asia/Dhaka scope remains sufficient. No change to currency or financial cutoffs authorized.

UI-33-11 · 2026-12-26 · 30.3 customer history verified locally. Disposable PostgreSQL 60 passed in 65.91s. Django checks clean, no migration drift. Chrome 70 checkpoints including bilingual history at four widths. Inventory 1565 controls, 147 routes, 121 models. 12 of 20 UI-33 original partials remain open. Release NOT READY. [Scope](UI_33_TIMELINE.md). Next proposed UI-33.12 · 33.1 / 33.2 WooCommerce round trips require an authorized isolated store. Hosted recovery, merchant and pilot evidence remain outstanding.

UI-33-10 · I.3 [monthly comparison](UI_33_RETENTION.md) locally verified. 13 of 20 UI-33 criteria remain open. Next proposed UI-33.11 / 30.3 define permitted customer timeline events, consent and branch scope.

UI-33-09 · [Local shop setup navigation](UI_33_SETUP.md) verified. D.3 awaits real owner acceptance. Next proposed UI-33.10 / I.3 clarify subscription churn, suspension and reactivation across month boundaries before changing metrics.

UI-33-08 · [Local validation and switching](UI_33_LANGUAGE.md) verified. 38.3 remains partial pending physical devices. Next proposed UI-33.9 / D.3 owner onboarding, product and stock return paths. Real owner acceptance remains separate.

UI-33-07 · Local 07.3 [provider indicators](UI_33_CONFIGURATION.md) completed. Next proposed UI-33.8 / 38.3 bilingual validation and language switching. Device acceptance needs real devices.

UI-33-06 · Completed local 22.3 [stock loss controls](UI_33_LOSSES.md). Next proposed UI-33.7 / 07.3 operator configuration status without secret values. Await scope approval.

UI-33-05 · Completed defined local wallet scope. [Evidence](UI_33_WALLETS.md). Next proposed UI-33.6 / 22.3 structured damage and expiry adjustments. Await authorization.

UI-33-04 · Local [operational monitoring](UI_33_MONITORING.md) completed. 08.2 remains partial. Hosted alert delivery and log retention remain unverified. Next proposed UI-33.5 / 25.3 define shop wallet settlement, fees and returns before ledger work.

UI-33-03 · [Local recovery and cutoff drill](UI_33_RECOVERY.md) verified including restored checkout replay. Hosted 39.3 and J.2 blocked. Next proposed UI-33.4 / 08.2 local audit correlation and monitoring coverage.

UI-33-02 · Completed local maintenance checks (06.3) within [documented scope](UI_33_MAINTENANCE.md). Next proposed UI-33.3 / 39.3 private media and database recovery drill using isolated fixtures. Hosted proof still blocked.

UI-33-01 · Completed local scope for 34.3 catalogue controls and 09.3 gross profit and financial cards. 01.3 already covered. [UI-33 partial feature review](UI_33_PARTIALS.md) lists 17 open tasks by dependency. UI-33-02 proposed for 06.3 maintenance coverage.

AUTH-01 · completed locally · Password login, optional enrollment, active policies and stale privilege session rejection verified. 27 PostgreSQL tests and 47 Chrome checkpoints passed.

Allowed states are pending, in-progress, blocked and completed. Set blocked only with an issue and an unblock condition. Each row is a work package; split into smaller uniquely numbered tasks before implementation when needed. Within a phase task 002 depends on 001. Phase gates and required tests are in [ROADMAP.md](ROADMAP.md).

|ID|State|Deliverable|
|---|---|---|
|UI-00|completed|Audit, feature classification, sitemap and baseline at 0aa0eb8.|
|UI-01|completed|Shared navigation, separate operator presentation and scoped home. See IMPLEMENTATION_PLAN.md and TESTING_CHECKLIST.md.|
|UI-02|completed|Local regression for existing dashboard, POS, reports, billing, onboarding and operator paths.|
|UI-09|completed|Shared design system, navigation groups, panel controls, keyboard and responsive checks. See [progress](../PROGRESS.md).|
|UI-09A|pending|Validate remaining secondary form translations, assistive technology and staff comprehension on inexpensive devices with actual operators. Record per-screen acceptance.|
|UI-12|completed|Scoped sales history, invoice search, date and payment filters, individual receipt printing, returns navigation and cashier tests.|
|UI-13|completed|Scoped purchases, receiving, supplier payments and return navigation. Local verification in PROGRESS.md.|
|UI-14|completed|Product and stock workspace, warehouse alerts, label selection and responsive navigation. See PROGRESS.md.|
|UI-15|completed|Verified contact directory, branch dues, ledger filters, invoice selection and payment navigation locally.|
|UI-16|completed|Money overview, cash and bank history, entry forms and reconciliation guidance verified locally.|
|UI-17|completed|Bilingual reporting, scope-preserving navigation, financial highlights and help verified locally.|
|UI-18|completed locally|Verified bilingual operator dashboard, business directory, payment review, support, analytics and confirmations.|
|UI-19|completed|Verified local staff task cards, grouped role permissions and branch and warehouse assignment forms.|
|UI-20|completed|Verified local guided owner setup, industry previews, saved and deferred counts, validation and first-sale review.|
|UI-21|completed|Owner subscription, billing, payment status, documents and support portal verified locally.|
|UI-22|completed|Local cross-screen regression and polish. 56 PostgreSQL tests and 45 Chrome checkpoints passed. UI-09A remains separate.|
|UI-23|in-progress|Owner reports demo finished. Per-step outcomes unknown. Staff and physical-device acceptance pending under UI-09A.|
|UI-24|completed|Public SVG brand and favicon defaults, CMS overrides, responsive checks and remaining work register.|
|UI-25|completed|Local cashier workflow, option picker, guarded partial payment, common logo, one-click language and shared theme. Physical acceptance separate under UI-09A.|
|UI-26|completed|Private product photos and warehouse stock views verified locally. 31 PostgreSQL tests and 50 Chrome checkpoints passed. Physical devices remain under UI-09A.|
|UI-32-01|completed|17.3 receipt terms, returns and VAT activity. 77 PostgreSQL tests and 58 Chrome checks passed. [Details](UI_32_PURCHASES.md).|
|UI-32-05A|completed|[bKash v2 sandbox code and local wallet tests](UI_32_GATEWAYS.md). 37 PostgreSQL checks passed.|
|UI-32-05B|blocked|F.3 native Nagad requires current official merchant protocol. Both wallets require approved profiles and hosted verification before live integration.|
|UI-32-04|completed|08.3 [system health and alerts](UI_32_HEALTH.md) verified locally. External monitoring remains unverified.|
|UI-32-03|completed|26.3 monthly drafts and owner approval verified locally. [Setup and limitations](UI_32_RECURRING.md). Hosting Cron verification pending.|
|UI-32-02|completed|29.3 VAT by recorded rate and period, returns, reversals, unmatched amounts, bilingual UI and exports. [Local checks](UI_32_PURCHASES.md).|
|UI-31|completed|Local evidence reconciliation. See [UI-31 feature verification](UI_31_VERIFICATION.md). F14 and UI-29 remain open.|
|UI-30|completed|Local quality review and targeted fixes. See [scope and remaining gaps](UI_30_QUALITY_REVIEW.md). Physical acceptance stays under UI-29.|
|UI-29|in-progress|Chrome touch and keyboard checks passed. Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.|
|UI-28|completed|Responsive shell, forms, tables and POS shortcuts. See PROGRESS.md for dimensions and limitations.|
|UI-27|completed|Secondary forms and plain-language labels. See PROGRESS.md for test coverage and remaining language gaps.|
|UI-11|completed|Bilingual POS controls, touch and keyboard checkout, permission and receipt regression. Images and wallet accounting require separate backend work.|
|UI-10|completed locally|Branch dashboard, warehouse limits, net best sellers and 30-day expiry. See PROGRESS.md. Search, POS thumbnails and tenders remain separate.|
|P22-10|completed|Assess pilot entry, document rehearsal and evaluate all 30 commercial areas. See PHASE_22_10_PILOT.md.|
|P22-10P|blocked|F15 needs independent entry approval, authorized host, consent and a separately approved real cohort. Require signed reconciliations and exit assessment.|
|P22-09|completed|Local-only staging scope. Verify archive, TLS, separate roles, configuration rejection, static files, migration history and tests. See PHASE_22_9_STAGING.md.|
|P22-09H|blocked|F01 and F03 need a separately authorized staging target, private cPanel access, PostgreSQL TLS, domain, mail sink, cron monitoring and recovery owner. No host available. P22-08-R1 still blocks exposure.|
|P22-08|completed|Reaudit all 13 findings on 607f1fa. Publish PHASE_22_FINAL_REPORT.md and inventory. NOT READY. The review is complete and remediation remains open.|
|P22-08-R1|completed|Local fix only. Omit payment proof, hashes and approval notes and preserve public rejection reasons. All 77 release gates passed including six additional status and delivery cases.|
|P22-08-R1A|blocked|Independent security review of the corrected build and hosted retest required under F03 and F05. Provide authorized environment and reviewer evidence before exposure.|
|P22-07|completed|Local PostgreSQL regression, accounting migration round trip, rollback and Chrome workflows. See PHASE_22_7_REGRESSION.md. External acceptance remains under P22-06.|
|P22-07-R1|completed|Use calendar month end in target reporting. Verify 9999-12 renders and 2026-13 returns 400.|
|P22-06|in-progress|Recover local controls and retained F12 workflows, verify migrations and regressions. Track unresolved acceptance in PHASE_22_6_EVIDENCE.md.|
|P22-06A|blocked|F05 first. Obtain authorized staging scope and independent revocation, isolation and cache evidence. Coordinate P22-04F and P22-05H before exposure.|
|P22-06B|blocked|F01 hosting, qualified review and mail proof before matched F03 recovery and F02 provider acceptance. Require operator authorization.|
|P22-06C|pending|Verify F09 report definitions, F10 alert delivery, F13 devices, F14 role and action matrix and F12 payroll and production reconciliation with reviewers.|
|P22-06D|completed|F08 owner excludes shipment and delivery. Retain orders and invoicing only.|
|P22-06E|blocked|F15 requires earlier gates, signatures and approved real pilot evidence.|
|P22-05|completed|Measure baseline and updated local workload, batch pricing, reduce report queries and export contention, spool large responses and verify access. See PERFORMANCE_REPORT.md.|
|P22-05H|blocked|F11 needs operator-approved latency, memory, worker and temp storage limits, external client lifecycle and authorized representative hosted tests. See KNOWN_ISSUES.md.|
|P22-04|completed|Recover and verify local posting, allocation, reversal, reconciliation and calendar controls. See ACCOUNTING_CONTROLS.md.|
|P22-04F|blocked|F07 requires independent finance sign-off on examples, scope and exclusions after P22-04. See KNOWN_ISSUES.md.|
|P22-03|completed|Local MFA enrollment, staff enforcement, session API, policy, audited recovery and tests. See MFA.md. F05 hosted checks pending.|
|P22-02|completed|Phase 22.2 warehouse grant migration, owner UI, scoped operations and regression suite. See WAREHOUSE_ACCESS.md and HANDOVER.md. Parent F05 open.|
|P22-01|completed|Phase 22.1 inventory and resolution plan. Verify original wording, severity and dependencies against both registers. See PHASE_22_ISSUE_TRACKER.md.|
|P21-R01|completed|Recover Phase 21 state, verify rc.3 archive, demo migration plan and disposable PostgreSQL and Chrome checks. See HANDOVER.md. Release approval remains blocked.|
|P21-01|completed|Internal 1.0.0-rc.3 commercial review and operating documentation. See COMMERCIAL_RELEASE_REPORT.md.|
|P21-02|blocked|Commercial promotion requires the unresolved release gates, real pilot exit evidence, independent reviews and separate release authorization.|
|P20-01|completed|Pilot preparation documents, daily controls and local verification only. See PILOT_TEST_PLAN.md.|
|P20-02|blocked|Real-customer pilot requires the entry evidence in pilot/ACCEPTANCE.md, closure of critical and high security risks and separate written authorization. No customers enrolled.|
|P18-01|completed|Local hardening, PostgreSQL regression, Chrome, deployment checks and 10/50/100 session measurements. Hosted release remains blocked under F01–F15.|
|P17-01|completed|Six isolated operating cycles, independent control totals, access denials and Chrome evidence. See BUSINESS_SIMULATION_REPORT.md. Hosted release gates remain open.|
|P16-08|completed|Local warehouse matrix and revocation checks delivered under P22-02. Hosted checks remain under F05.|
|P16-07|completed|Label estimated churn and explain missing suspension history. P15-F10 remains open.|
|P16-06|completed|Separate POS receipt permission and distinguish invoicing from delivery. P15-F05 and P15-F08 remain open.|
|P16-05|completed|Owner-approved customer group pricing through POS and returns. P15-F06 locally verified.|
|P16-04|completed|Meter one unit per successful new POS sale across branches per coverage term. P15-F04 locally verified.|
|P16-03|completed|Bound ledger API pages and recheck access after nonblocking report reads. P15-F11 remains open.|
|P16-02|completed|Independent immutable approval for closed shift variances. P15-F07 remains open.|
|P16-01|completed|Private responses use no-store by default. P15-F05 remains open.|
|P15-A01|completed|Independent repository and application audit. See FINAL_AUDIT_REPORT.md and FINAL_FIX_TASKS.md for the 15 original remediation items. No release approval.|
|P14-01|completed|Responsive public architecture, three feature guides, six solution pages and shared initial trial policy. 132 tests and 13 Chrome workflows passed. See K-028 and K-029.|
|P14-02|completed|Website CMS. Verified operator scope, drafts, publication, media, sanitization and audit. 144 tests and 14 Chrome workflows passed. See K-030.|
|P14-03|completed|Recovered and verified opt-in public editions, contact verification, concurrent trial activation and atomic defaults. See SIGNUP.md and K-031.|
|P14-04|completed|Twelve setup steps, scoped defaults, industry templates, resume, skip and revisit. 161 PostgreSQL tests and 16 Chrome workflows passed locally. See K-032.|
|P14-05|completed|After P14-03/04 verified fees, coupons, proof privacy, approval replay and one receipt per settlement. 164 PostgreSQL tests and 17 Chrome workflows passed. See K-033.|
|P14-06|blocked|Local work passed. Hosted verification and merchant contracts pending under K-034.|
|P14-06A|completed|After 14.5 test local adapters, signed notification replay, reconciliation, scope and no paid activation. 180 PostgreSQL tests and 18 Chrome workflows passed.|
|P14-06B|blocked|K-034 requires authorized merchant credentials, official outstanding provider contracts and approved HTTPS test host for end-to-end acceptance.|
|P14-07|completed|Owner portal verified locally against manual settlement and sandbox isolation. 191 PostgreSQL tests and 19 Chrome workflows. See K-034 and K-035.|
|P14-07A|completed|Owner details, next-term changes, invoice history, preferences, export control and cancellation requests|
|P14-07B|completed|Concurrent notice deduplication, opt-in email tests, suppression, renewal and entitlement boundaries|
|P14-08|completed|Session-isolated demo stores, consented sales inquiries, referral management and verified conversion counts. Local checks passed. See K-036 and unrelated CRM finding K-037.|
|P14-09|completed|Private support, searchable published help, subscription analytics and confirmed refund tracking. PostgreSQL and Chrome passed locally. See SUPPORT_ANALYTICS.md and K-038.|
|P14-10|blocked|Local checks complete. Hosted acceptance pending under K-039 and K-040.|
|P14-10A|completed|Verify public discovery, private indexing, enrollment, owner access, checkout, onboarding, entitlement boundaries, recovery, cron and Passenger locally.|
|P14-10B|blocked|After explicit host approval, verify production-like cPanel HTTPS, access, mail, cron, restore, approved provider sandbox and independent release sign-offs. See K-039 and K-040.|
|P00-001|completed|Initialize Git and isolated interpreter|
|P00-002|completed|Define requirements, architecture, verification and continuity|
|P01-001|completed|Pin reviewed Django 5.2/DRF/driver/test tools, configure environments and create initial custom User migration|
|P01-002|completed|Implement login/reset, membership, roles, branches, warehouses and authorized switching|
|P02-001|completed|Implement platform portal, versioned packages, invoices, trials, quotas and lifecycle|
|P02-002|completed|Implement manual verification, coupons, support grants, tickets, announcements, branding and maintenance; pass recovery acceptance|
|P03-001|completed|Implement tenant catalogue, conversions, configurable attributes, combos, variants and private metered images|
|P03-002|completed|Verified price resolution, scoped lookup, Chrome label printing and decoding, and CSV/XLSX template validation on the P03-001 foundation. Results in PROJECT_STATUS.md.|
|P04-001|completed|Verified contact credit, tenant control accounts, paired journal legs, immutable movements, rollback and weighted-average balances on PostgreSQL|
|P04-002|completed|Verified openings, partial receipts, freight, concurrent posting, payments, branch ledgers and Chrome purchase workflow; see PROJECT_STATUS.md|
|P05-001|completed|Verified registers, shifts, credit, quotations, orders, delivered invoices and customer collections on the Phase 04 ledger|
|P05-002|completed|Verified scanner cart, hold/resume, discounts, taxes, split tender, atomic journal/stock posting, replay, last-stock races and all three receipt sizes on PostgreSQL and Chrome|
|P06-001|completed|Verified linked full/partial sales and purchase returns, rounding residuals, credit redemption, drawer refund and atomic exchange settlement on PostgreSQL|
|P06-002|completed|Verified independent approval, transit custody, competing receipt and recall, adjustments and physical count cutoffs on PostgreSQL|
|P07-001|completed|Verified chart maintenance, period and year close, reversals, vouchers, allocations and bank matching on PostgreSQL|
|P07-002|completed|Verified dated financial statements, stock, tax, AR/AP reconciliation, branch scope and historical upgrade. Chrome posted and reported an expense.|
|P08-001|completed|Verified posted dashboard totals, financial and stock reports, date and branch filters, pagination, English/Bengali reporting controls and responsive charts|
|P08-002|completed|Verified product dry-run, atomic application, stale batches and replay; authorized full-result CSV/XLSX/PDF and print; verified independent expiry policies|
|P09-001|completed|Verify CRM, membership consent, promotion pricing, return offsets, concurrent gift-card redemption and POS credit|
|P09-002|completed|Verify immutable commissions, dispatch authorization, retries and opt-outs, public QR privacy and upgrade compatibility|
|P10-001|completed|Accept local payment and courier adapters, SMS/SMTP evidence reconciliation, worker authorization and replay checks|
|P10-002|completed|Accept local WooCommerce variation, price, stock, order/customer mapping and conflict/retry flows|
|P10-V01|blocked|Provider-hosted acceptance requires authorized WooCommerce, payment, courier and messaging test environments. Verify credential rotation, remote operations, signed delivery and reconciliation before live enablement (K-017).|
|P11-001|completed|Accept opt-in restaurant tables, modifiers, KOT to POS billing, and sale-linked warranty and repair workflows|
|P11-002|pending|Optional manufacturing/payroll workflows await a prioritized template and acceptance requirements. No enabled template includes either module.|
|P11-003|completed|Reconcile batch/expiry and serial/IMEI identifiers across posting, returns, transfer and reversal; verify competing sales on PostgreSQL|
|P12-001|completed|Local browser, tenant security, dependency, migration, PostgreSQL locking and concurrency suites|
|P12-002|completed|Local barcode plan and load profile, fixes, isolated database restore and financial reconciliation. Hosting checks remain in K-021 and K-022.|
|P13-001|completed|Prepare pinned requirements, Passenger entry point, production settings, static/media and cron runbook|
|P13-002|completed|Local upgrade, isolated restore and previous-code rollback drill, license inventory, release notes, demo and acceptance evidence|
|P13-V01|blocked|Authorized staging host required for Passenger, TLS, cron, encrypted backup and media restore, rollback and operational sign-off|
|AUD-001|completed|Commercial readiness review, integration authorization corrections and candidate retest. Open gates in RELEASE_CHECKLIST.md|
|AUD-002|pending|Finance and product owners define independent variance decisions and usage billing scope, then implement and verify the approved rules before offering those workflows|
|AUD-003|pending|Record independent security, accounting and operations reviews and pilot scope with the staging evidence before wider release|
