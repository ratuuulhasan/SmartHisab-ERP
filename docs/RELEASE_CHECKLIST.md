# SmartHisab ERP commercial release checklist · 2026-12-21

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY.

UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY.

UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY.

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY.

UI-33.32 · [Operational checklist](UI_33_BACKUP_MONITORING.md). Verify the drain, fresh encrypted offsite copy, independent digest, actual recovery, missed heartbeat and failure and recovery notifications on an authorized host before closing any gate.

UI-33.31 · [Local rehearsal](UI_33_HOSTING_CAPACITY.md) completed. Require host-specific HTTPS, static and private routing, job, restore, rollback and agreed performance checks before hosted acceptance. Pilot HOLD.

UI-33.30 · [Record device, first-owner and print results](UI_33_DEVICE_ACCEPTANCE.md) separately. Retain the physical acceptance gates. Include the updated receipt template and pos.css in any future authorized build.

UI-33.29 · Review [rendered navigation and role evidence](UI_33_NAVIGATION.md), retain physical device and exhaustive control checks, rebuild any staging package and publish updated static assets only under future authorization.

UI-33.28 · F07 requires independent reconciliation and approval of [both finance exercises](UI_33_FINANCE_CLOSE.md). Verify actual settlement, retained fees, VAT and returns with authorized evidence before approval. No pilot entry.

UI-33.27 · [F05 and F03](UI_33_ACCESS_REVIEW.md) remain open. Obtain independent field and tenant decisions, privileged account risk acceptance, hosted session and proxy evidence and separate recovery sign-off.

UI-33.26 · [Current evidence and owners](UI_33_FINAL_READINESS.md). Hold pilot entry. Replace the older pre-refund package for rehearsals. Require independent export and accounting evidence, reviewed commercial terms, host verification including HSTS policy, device results, manual settlement review and authorized pilot sign-off.

UI-33.25 · [Local session guide](UI_33_DEVICE_SESSION.md). Leave D.3 and 38.3 unchecked pending consented first-use observations and physical device results. Pilot HOLD. Commercial release NOT READY.

UI-33.24 · 28 December 2026 · [Manual billing review](UI_33_BILLING_REVIEW.md) passed 57 tests on disposable PostgreSQL in 72.10 s. Fixed direct-service refund replay with padded references and validated precision. Django checks clean, no migration drift. F02 independent statement and publication review pending. Pilot HOLD, release NOT READY.

UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY.

UI-33.22 · 28 December 2026 · [Local hosting review](UI_33_HOSTING_REVIEW.md) complete. Extracted package 7794191 passed PostgreSQL TLS, production WSGI and ten runtime cron checks. Deployment suite 23 passed, recovery suite 9 passed with overlap. W005 and W021 remain. F01 and P22-09H blocked. Pilot HOLD, release NOT READY.

**27 December 2026 · Pilot HOLD · NOT READY.** [UI-33.17](UI_33_RELEASE_ROADMAP.md) narrows the offer to BDT, Dhaka time and manual subscription verification. Automatic subscription payment, WooCommerce and courier are excluded. Require independent checks of enforcement, published content and manual settlement. No new host or pilot evidence. Earlier review follows.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review.

After remediation, PostgreSQL passed 280 tests in 364.87 s and Chrome passed 25 scenarios. Eight cron commands, restore, prior-code reads, private JPEG verification, Passenger import, redirect and log redaction passed locally. No migration drift or new migrations. W005 and W021 remain. Test suites overlap.

Current matrix below includes the retest. Earlier 96919af failures are retained for traceability.

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

At 96919af PostgreSQL passed 280 tests in 310.55 s. Chrome passed 25 scenarios. The six-sector simulation passed in 93.36 s. Release gates separately passed 69 and failed 2 in 150.48 s under P22-08-R1. No migration drift. W005 and W021 remain.

## Commercial review of all 30 areas

This table supersedes earlier build-specific decisions below. **Local** means passing evidence for the stated isolated check. **Partial** leaves scope or acceptance evidence outstanding. **Blocked** requires unavailable infrastructure or independent evidence. Every row has an assessment. No row grants release authority.

|#|Area|Status|Evidence and required action|
|---|---|---|---|
|1|Tenant boundaries|Partial|Six synthetic businesses exercised receipt and switch denials. Independent tenant and export review remains due under F05.|
|2|Branch and warehouse|Partial|Warehouse assignments, revocation and both ends of transfers have local tests. Rehearse the real staff matrix on the approved host.|
|3|Authentication|Partial|Local privileged MFA, reset and recovery tests. Verify devices, operator custody, session expiry and proxy cache behavior.|
|4|Plans and limits|Partial|Sale usage, quota and duplicate checks exist. Approve actual package scope and exercise each enabled limit before signup.|
|5|Subscription payments|Partial|Approval evidence now excluded in local retests. F02 settlement and independent verification remain open.|
|6|Expiry|Local|Synthetic grace and expired POS denial and independent export-policy tests. Confirm host reminders and support escalation.|
|7|Products|Partial|Variants and customer group pricing exercised. Verify retained catalogue, industry settings and sample imports with the store.|
|8|Inventory|Local|Movement, quantity, valuation and Stock control reconciled for all six fixtures. Require signed physical opening and daily counts.|
|9|Concurrent checkout|Local|Independent PostgreSQL checkout and material races exercised. Verify F11 peak capacity on the actual worker configuration.|
|10|Duplicate checkout|Local|Same-key retries and transaction rollback covered. Observe reference matching without inducing failures in live accounts.|
|11|Purchases and sales|Local|Simulated receipts, supplier balances and cash, split and credit sales reconciled. Real source documents remain unobserved.|
|12|Returns and exchanges|Local|Linked corrections, cost and quantity tests passed. Confirm approved settlement paths with finance.|
|13|Transfers and adjustments|Local|Fixture dispatch, transit, receipt and correction checks. Require custody and stock count evidence for retained workflows.|
|14|Double entry and cash|Partial|110 synthetic journals balanced. F07 sign-off on accounting treatment, periods, drawers and variance decisions remains open.|
|15|Receivables and payables|Local|Each fixture ended with BDT 10 customer due and zero supplier due. Verify independent aging and signed cutover totals.|
|16|Reports|Partial|Synthetic profit, stock and balance sheets reconciled. Verify F09 filters, definitions and exception categories independently.|
|17|Tax and rounding|Partial|Fixture tax, landed cost and refund examples exercised. Require finance acceptance of discounts, input and output VAT and rounding.|
|18|Import and export|Partial|Payment redaction passed buffered and streamed cases for all three statuses. Confirm field inventory, recovery and permissions independently.|
|19|Uploads|Partial|Proof stays restricted to operator review in local fixtures. Verify every delivery path and private alias on the candidate host.|
|20|API authorization|Partial|Local session and permission tests cover scoped routes. Approve external credential lifecycle or keep external access disabled.|
|21|Webhooks|Partial|Sandbox verification, mismatches and replay tests exist. F02 requires live provider acceptance or enforced exclusions.|
|22|Recovery|Partial|Local restored data and JPEG hash checked. Require encrypted matched offsite restore, recovery time and cutoff proof and exact-build rollback.|
|23|PostgreSQL only|Local|Disposable PostgreSQL migration and concurrency tests. The prior 22.9 rehearsal verified local TLS and roles. Recheck on the actual host.|
|24|cPanel Passenger|Blocked|No staging host. Require P22-09H, real Passenger routing, certificate, proxy, aliases, secret rotation and W005/W021 decisions.|
|25|Cron|Partial|Eight commands tested on an isolated restore. Confirm actual schedules, missed runs, alerts and delivery recovery.|
|26|Responsive interface|Partial|Chrome includes narrow views. F13 and F14 still need device, keyboard, accessibility and conditional controls evidence.|
|27|Bangla and English|Partial|Bilingual navigation and POS validation sampled. Verify remaining messages and both languages with intended operators.|
|28|Invoices|Partial|Browser outputs and decoding tested. Verify receipts, labels, scanners and physical 58 mm, 80 mm and A4 printouts. F08 excludes fulfillment.|
|29|Dependencies and licenses|Partial|[Inventory](THIRD_PARTY.md) and local pin checks available. Review advisories, target wheels, notices and distribution rights for the final build.|
|30|Onboarding and support|Blocked|Synthetic onboarding and ticket workflows exist. No approved customer, staffed escalation drill, owner feedback or acceptance.|

### Commercial authorization

- [x] Both export confidentiality assertions passed together with six additional buffered and streamed cases.
- [ ] Security lead records independent isolation and export acceptance on the candidate.
- [ ] Operations completes the [deployment checklist](PRODUCTION_DEPLOYMENT_CHECKLIST.md) including monitoring, backup and rollback on an authorized target. Currently **blocked**.
- [ ] Product, finance and integration owners sign accepted scope, settlement evidence and accounting rules. Retained F12 workflows require independent acceptance. Currently **unverified**.
- [ ] Qualified reviewers approve applicable customer terms, refund, privacy and retention policies, licenses and support commitments. Currently **unverified**.
- [ ] Obtain separate written pilot authorization after entry approval. Record trading days, exceptions, reconciliation and exit signatures before commercial review. Currently **blocked**.

Use the [upgrade guide](UPGRADE_GUIDE.md), [recovery procedure](RECOVERY.md) and [staging report](PHASE_22_9_STAGING.md) only within an approved change window. Retain the previous release decision. No new version, tag or rollout is approved.

## Historical checklists

## P22-09 · Local preparation only · NOT READY

- [x] Verify committed source ZIP, checksum, local certificate enforcement, role separation, migrations, collected files and Passenger import. See [local staging rehearsal](PHASE_22_9_STAGING.md).
- [ ] Correct P22-08-R1 and retest both payment confidentiality cases with independent review.
- [ ] Obtain a separate approved staging target. Verify real proxy, TLS, static mapping, restricted access, private files, SMTP sink, timed cron, alert delivery and offsite restore before any pilot decision.

## Previous release decisions

## Phase 22.8 · NOT READY

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

- [ ] Resolve the two payment export failures. Run all release gates, broader regression and browser checks on the corrected candidate.
- [ ] Verify independent security and accounting review, hosting, recovery, providers, support readiness and operational budgets.
- [ ] Obtain separate authorization and documented customer acceptance before seeking commercial release.

## Earlier checklists

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

- [ ] Obtain signed security, accounting, operations, legal and hosting acceptance.
- [ ] Verify recovery cutoff, providers, monitoring, entitlement matrix, retained workflows and approved capacity.
- [ ] Record authorized customer pilot and independent decision before release.

## Prior checklist

- [ ] P22-05 · F11 requires agreed service budgets, private temporary file and worker limits, external client authentication review, representative large reports, concurrent writes and hosted verification. See [local measurements](PERFORMANCE_REPORT.md).

- [ ] P22-04 · F07 High P0. Obtain independent sign-off on [posting examples and outstanding scope](ACCOUNTING_CONTROLS.md), verify upgrade preflight and reconcile historical balances on an authorized copy.

P22-03 · Confirm [MFA](MFA.md) key custody, pre-upgrade backup, synchronized clocks, privileged pairing, physical devices, proxy handling, recovery identity review, old session rejection and access after restore on the approved host. Hosted evidence pending. **NOT READY**.

P22-02 · Check the [warehouse migration](WAREHOUSE_ACCESS.md), reconcile assignment counts and exercise grant withdrawal on the candidate host. Block old unrestricted binaries. F05 remains open for MFA, hosted session and cache behavior and independent review. Staging blocked and pilot pending.

P22-01 · **NOT READY**. [13 open findings](PHASE_22_ISSUE_TRACKER.md). Staging blocked pending authorized infrastructure. Customer pilot pending. No gate closed.

P21-01 · 2026-12-14 · **NOT READY**. [Commercial release review](COMMERCIAL_RELEASE_REPORT.md) prepared for internal package 1.0.0-rc.3. Local regression passed 223 PostgreSQL tests and 23 Chrome workflows. Deployment checks retain W005 and W021. No application or schema change. [Thirteen parent findings](FINAL_KNOWN_ISSUES.md) remain open, seven at P0. No professional legal approval or real pilot acceptance was documented. Next P16-08 under F05. No tag, public release or deployment. Use the [production checklist](PRODUCTION_DEPLOYMENT_CHECKLIST.md) for evidence collection. Earlier verification totals are historical.

P20-01 · [Pilot entry and exit checklist](pilot/ACCEPTANCE.md) prepared. Entry remains blocked. Record sign-off in a restricted register and review [open gates](pilot/FINDINGS.md) before any invitation.

P18-01 · 2026-12-14 · Local hardening checks complete. **NOT READY**. [Security review](SECURITY_AUDIT.md) and [load measurements](PERFORMANCE_REPORT.md) record 223 PostgreSQL tests and 23 Chrome workflows passed. Both measured runs completed 800 requests each with zero HTTP errors after fixing benchmark connection retention. Updated 100-client p95 was 5.75 s with ten processing slots. W005 and W021 remain. All 13 open audit items including seven P0 gates carry forward. Next P16-08 requires the warehouse grant matrix and revocation tests.

Phase 17 passed [six isolated local simulations](BUSINESS_SIMULATION_REPORT.md), 219 PostgreSQL tests including that simulation and 23 Chrome workflows. No change to release approval.

## Phase 16 · NOT READY · 2026-12-13

218 PostgreSQL tests and 23 Chrome workflows passed after P16-07. No migration drift. The isolated restore ran eight cron commands and prior Phase 12 code read restored invoice and stock. Passenger import, redirect and static checks passed locally. W005 and W021 remain pending domain review. Django check, migrate --check and pip check passed on the local demo environment.

P0 dependencies remain for F01 authorized staging, offers, localized policies and delivery, F02 verified provider settlement and sync, F03 complete tenant portability and encrypted media recovery, F05 warehouse controls, privileged sessions and proxy tests, F07 finance-approved VAT, landed costs, tenders and expense approval, F11 load budgets and external API access, F15 independent sign-off. F08–F10 and F12–F14 retain the sales, reporting, observability, industry, device and control coverage listed in the register.

No release tag or pilot approval. Rehearse on authorized staging with matched database and private files before scheduling production changes.

P16-04 supersedes the historical K-026 metering finding. One new POS sale counts once under the approved definition. P16-02 adds independent variance review. Finance sign-off remains pending.

## Phase 15 · NOT READY

Independent baseline audit and separate probes are recorded in [FINAL_AUDIT_REPORT.md](FINAL_AUDIT_REPORT.md). Track [P15-F01 through F15](FINAL_FIX_TASKS.md) and P14-10B before pilot consideration. No candidate was promoted.

## Phase 14.10 decision · NOT READY for commercial release

Use a18438d for isolated review only. No new release tag or production deployment. The older rc.2 evidence below is historical. Keep pilot access closed.

### Passed locally

- [x] 205 PostgreSQL tests covering tenant and branch permissions, owner recovery, checkout, payments, expiry, trial verification, onboarding and CMS publication. A separate focused run passed 33 overlapping tests including final trial changes. No test failures.
- [x] 23 Chrome workflows including mobile bilingual navigation, trial signup, resumable setup, operator payment review and subscription reports.
- [x] Verified sitemap visibility, withdrawal, canonical and Open Graph metadata, private noindex responses, CSRF denial, production member trial denial and clock-independent SMS retry links.
- [x] PostgreSQL upgrade, synthetic dump and restore, eight command invocations and previous-code reads. Offline Passenger import, HTTPS redirect, verified TLS database configuration, secure cookie flags, 43 static files and invalid configuration rejection. See [handover](HANDOVER.md) for exact commands.
- [x] pip check and advisory snapshot for 23 PyPI pins plus the npm test lock. See [inventory](THIRD_PARTY.md).

### Failed or incomplete gates

- [ ] High · K-039. Demo has zero visible offers, no published legal policies and a file mailbox. Obtain approved pricing, terms, refund, retention and privacy content. Test delivery and verification with consent before opening registrations.
- [ ] High · K-026. No defined production usage-unit emitter or independent shift variance approval. Exclude the affected promises until resolved and accepted.
- [ ] High · K-034. Manual approval is locally tested. SSLCommerz and aamarPay need authorized hosted sandbox testing. bKash and Nagad remain test doubles. Verify signed events, duplicate processing and reconciliation with each approved provider. Never infer paid coverage from sandbox success.
- [ ] High · K-022 through K-024. With staging approval rehearse PostgreSQL TLS, Passenger, CSRF, privileged access, private file protection, SMTP, real cron timing, encrypted off-host restore, private media and rollback. Obtain independent security, accounting, privacy and operations sign-offs.
- [ ] Medium · K-040. Review HSTS W005 and W021 with the domain owner. Verify search console, proxy caching, language selection, mobile devices and assistive navigation. Review K-038 reporting assumptions.

Use [installation](CPANEL_DEPLOYMENT.md) and [backup and rollback](RECOVERY.md). Record evidence and approve a controlled pilot separately. Wider commercial release requires a successful monitored pilot.

## Local addendum · 2026-12-13 · P14-09

- [x] 200 tests on full PostgreSQL audit, then 23 focused checks including a new concurrent refund case. Final 23 Chrome workflows passed. Local subscriptions.0010 applied.
- [ ] Review K-038, reconcile external refund statements, verify screenshot retention, publish reviewed bilingual guides and load-test reports. Existing operational and security gates remain open.

## Local addendum · 2026-12-13 · P14-08

- [x] 197 PostgreSQL tests and 21 Chrome workflows on final runs. Verified demo isolation and cleanup, opt-in attribution, paid trial deduplication and operator follow-ups. Upgrade, restore, prior-code read and Passenger checks passed.
- [ ] Verify proxy source handling, cPanel expire_demos schedule, inquiry retention and privacy policy. Review K-036 and HSTS W005 and W021. Resolve K-037 before live CRM SMS retries. No production deployment or commercial clearance.

## Local addendum · 2026-12-13 · P14-07

- [x] 191 PostgreSQL tests and 19 Chrome workflows. Plan changes, retained data, manual settlement, billing visibility, concurrent reminder creation and opt-in delivery tested. Upgrade, restore, prior-code read, cron smoke and Passenger checks passed.
- [ ] Verify owner email delivery, expiry timing and cron capacity on the authorized host. Review uncertain SMTP handoffs, K-034, K-035 and HSTS W005 and W021. See [portal deployment notes](SUBSCRIPTION_PORTAL.md).

## Local addendum · 2026-12-13 · P14-06

- [x] 180 PostgreSQL tests and 18 Chrome workflows. Local signed forms, relay replay checks, amount and currency mismatches, timeouts, duplicate transaction and no entitlement changes covered. Restore, prior-code read, four existing cron jobs and Passenger passed.
- [ ] K-034 merchant acceptance, bKash and Nagad native contracts, hosted callbacks, real cron timing, provider statement matching and credential rotation remain unverified. Keep sandbox settings disabled on commercial installations. HSTS W005 and W021 remain.

## Local addendum · 2026-12-13 · P14-05

Passed 164 PostgreSQL tests, 17 Chrome workflows, migration checks, isolated restore, four cron jobs, prior-code read, Passenger and 43 static assets. HSTS W005 and W021 remain. Before accepting money configure verified receiving accounts, check statement matching, review evidence retention and perform hosted acceptance. No live transfer or provider validation. See [operations and rollback](MANUAL_CHECKOUT.md).

## Local addendum · 2026-12-13 · P14-04

161 PostgreSQL tests and 16 Chrome workflows passed including onboarding. Restore, prior-code read, cron smoke, Passenger and static checks passed locally. Apply onboarding.0001_initial before serving POS. Verify owner resume, branch selection and product tax overrides on the target host. Review W005 and W021 with domain operators. No commercial clearance or hosted deployment.

## Unreleased changes after rc.2 · P14-03 recovery · 2026-12-13

- [x] Confirmed applied signup migration, clean model check, 156 passing PostgreSQL tests and 15 Chrome workflows. Price visibility, terms revocation, email codes, simulated phone delivery, duplicate completion and rollback exercised.
- [ ] Confirm approved prices, per-language legal text, mailbox and provider access, retention schedule and cleanup monitoring before enabling public signup. Verify W005 and W021 with the domain owner. No change to the commercial release verdict.

## Unreleased changes after rc.2 · P14-02

- [x] website.0001_initial applied locally. PostgreSQL upgrade and rollback checks, 144 passing tests, 14 Chrome workflows, 43 collected files and 72 editor pages per language verified.
- [x] Publication and withdrawal, draft visibility, operator-only controls, consent gates, audit events, image normalization and unsafe input regression coverage.
- [ ] Confirm publication owners, permissions for quotations, independent legal review, both languages, backup size, host request limits and proxy cache rules before staging acceptance. Review K-030. All earlier commercial release gates still apply.

## Unreleased changes after rc.2 · P14-01

- [x] PostgreSQL audit and restore, 132 passing tests, 13 Chrome workflows, 43 collected files, bilingual guides, tenant boundaries and shared initial trial eligibility.
- [x] Local grid and HTMX assets reviewed. Preserve both notice files in distribution.
- [ ] Complete remaining Phase 14 gates and K-028. Rehearse bookmarks, cache refresh and static collection on an authorized staging host. Require content and legal approval before launch.

## Historical rc.2 decision

**RELEASE CANDIDATE · 1.0.0-rc.2** for isolated staging only. Supersedes rc.1. Pilot and commercial deployment remain blocked. No live deployment performed. Record the archive commit and SHA-256 before use.

## Acceptance matrix

Reviewed against [SRS](SRS.md), [features](FEATURES.md), [architecture](ARCHITECTURE.md), [business rules](BUSINESS_RULES.md), [security](SECURITY.md) and [roadmap](ROADMAP.md). Pass covers the stated local scenario only. Partial includes unverified scope. Severity applies to the outstanding issue or the corrected defect. No confirmed Critical finding in this review. See [issues](KNOWN_ISSUES.md) for prior limitations.

|#|Area|Result and evidence|Remaining risk|
|---|---|---|---|
|1|Tenant boundaries|Pass · membership switching, scoped queries and denial tests in tenants and hardening suites|High K-025 corrected locally|
|2|Branch and warehouse|Partial · branch access and integration publication checked. Warehouse access follows branch grants|Medium · confirm whether individual warehouse grants are required|
|3|Authentication|Partial · login, throttling, CSRF and separation of platform privileges. Verify privileged MFA, idle logout and revocation on host|High K-022|
|4|Plans and limits|Failed FR-005 · grants, resource limits and image storage tested. No production usage_units producer|High K-026|
|5|Subscription payments|Pass · local manual verification and renewal tests. Live payments excluded|High if live processing enabled without acceptance|
|6|Expiry|Pass · subscription restrictions, grace and expiry commands. Sign off retention and export choices for each plan|Medium · policy approval|
|7|Products|Pass · catalogue variants, validation, SKU and barcode tests|Low · confirm label layout on device|
|8|Inventory|Pass · trading and corrections suites exercise cost, balances and movement history|—|
|9|Concurrent checkout|Pass · competing sales on PostgreSQL. Measure realistic peak load and lock waits|High K-021|
|10|Duplicate checkout|Pass · POS idempotency regression tests|—|
|11|Purchases and sales|Pass · trading and POS postings with stock and accounting effects|—|
|12|Returns and exchanges|Pass · corrections tests cover linked returns, quantities and original costs|—|
|13|Transfers and adjustments|Pass · dispatch, receipt, counts and adjustments in corrections suite|—|
|14|Double entry and cash|Failed FR-014 · balanced journals, reversals and period checks covered. Closing records variance without independent approval|High K-026|
|15|Receivables and payables|Pass · local allocations and subledger reconciliation. Require independent opening balance review|High · finance sign-off|
|16|Reports|Pass · accounting, reporting and restored fixture totals. Validate actual closing statements|High · finance sign-off|
|17|Tax and rounding|Partial · Decimal invoice and return calculations tested. Obtain jurisdiction-specific examples and sign-off|High · regulatory review|
|18|Import and export|Pass · catalogue validation, report permissions and spreadsheet safety checks. Size test on host pending|Medium K-021|
|19|Uploads|Partial · catalogue image checks and storage controls. Verify proxy limits and direct private file denial|High K-022|
|20|API authorization|Partial · scoped API and denied operations exercised. Recheck deployed routes and client credentials before external access|High K-022|
|21|Webhooks|Partial · signed fixture and replay tests. No provider certification|High K-017|
|22|Recovery|Partial · local PostgreSQL restore. Encrypted off-site recovery with media unverified|High K-024|
|23|PostgreSQL only|Pass · migrations, concurrent transactions and restore locally. Verify host version, CA and privileges|High K-023|
|24|cPanel Passenger|Partial · production module import, configuration rejection and redirect locally. Hosted restart unverified|High K-023|
|25|Cron|Partial · four commands run locally. Verify schedule, overlap handling, retries, alerts and mail delivery|High K-023|
|26|Responsive interface|Partial · Chrome workflow and narrow viewport checks. Test mobile devices, keyboard, screen reader, Firefox and Edge|Medium K-027|
|27|Bangla and English|Failed full coverage · bilingual reporting exists. Receipt text remains English in places|Medium K-027|
|28|Invoices|Partial · browser print output checked. Verify 58 mm, 80 mm and A4 paper, margins, glyphs and scanner readability|Medium K-020|
|29|Dependencies and licenses|Partial · local consistency, vulnerability data and inventory reviewed. Recheck advisories, redistribution and notices at release|High · distribution approval|
|30|Onboarding and support|Partial · demo and platform workflows. Rehearse first tenant, support escalation, expiry, password recovery and consent with operators|Medium · operational acceptance|

## Other findings and required manual checks

- [x] High K-025 · integration reconciliation now reloads grants under lock. Publication validates the enabled branch connection. Jobs reload the provider and reject mismatches. See apps/integrations/services.py, views.py and tests/test_hardening.py.
- [ ] High AUD-002 · finance and product must define who approves a variance, how rejection is recorded and which operations consume billable units. Implement and test those decisions. Exclude those offers until accepted.
- [ ] High · keep [integrations](INTEGRATIONS.md) disabled for real traffic pending credentials, provider approval, signed deliveries, retries, refunds and settlement reconciliation. WooCommerce, Stripe-style payments, courier and SMS simulations give no live assurance. Verify SMTP with a controlled mailbox.
- [ ] High · independent security, accounting, tax, privacy, terms and operations reviews remain open. Legal placeholders require review. Verify supported currency, fiscal calendar and Dhaka timezone assumptions before onboarding.
- [ ] Medium · FR-021 audit outcomes and correlation identifiers are incomplete. Confirm traceability and sensitive-data redaction. Review security.W005 and security.W021 with the domain owner before extending HSTS to subdomains or preload.
- [ ] Medium · exclude unaccepted catalogue scope from sales claims, including stock aging, dead stock, recurring expense approvals, platform refunds, delivery fees, dual IMEI, payroll and manufacturing. Verify CRM consent, loyalty, commissions and each enabled industry workflow with representative users. Require documented scope acceptance.

## Deployment, backup and rollback

1. Obtain explicit destination approval and name the operator. Follow [installation](CPANEL_DEPLOYMENT.md) in a fresh private directory. Verify digest, release revision, production environment, HTTPS proxy, PostgreSQL TLS, secrets and separate static and private paths. Run `python -m pip install -r requirements.txt`, `python manage.py check --deploy` and `python manage.py migrate --plan`.
2. Before changes pause writes and cron, drain requests and record cutoff and balances. Follow [recovery](RECOVERY.md) to create a custom pg_dump, check pg_restore --list, archive private media, encrypt, checksum and transfer off site. Verify independent key recovery. Restore only into a fresh isolated database and private path. Reconcile migration state, tenant counts, invoices, inventory, journals and files. Measure downtime and data loss against agreed targets.
3. After backup acceptance run `python manage.py migrate` and `python manage.py collectstatic --noinput`. Select passenger_wsgi.py, restart Passenger and verify HTTPS, login, tenant denial, reports and private storage. Enable the documented cron commands once, observe logs and alerts and run [onboarding](ONBOARDING.md).
4. On failed checks stop traffic and jobs. Preserve new data. Switch to a verified compatible prior build and matching assets only after schema and security review. Otherwise restore the isolated backup and reconcile post-cutoff writes before switching. Retest before reopening. Never roll back to a known unsafe build.
5. Record staging evidence under P13-V01. AUD-003 requires independent reviews and signed pilot scope. Wider commercial release requires a successful controlled pilot and independent security, accounting and operational verification.

## Local verification

- [x] python scripts/check_postgres.py --audit --rollback · 123 passed in 96.69s. Fresh and historical migrations passed, no model drift. Four cron commands ran on an isolated restore. Phase 12 read the restored invoice and inventory. Current totals in BDT were 25 sales, 0 purchases, 21 profit and 8 inventory.
- [x] Production configuration checks, Passenger import, HTTPS redirect and 37 static files passed with the two deployment warnings above.
- [x] python scripts/check_browser.py · 11 Chrome checks including split sale, PDF receipts, decoded barcode and QR, return approval and 19.95 BDT credit note.
- [x] python -m pip check passed. 22 applicable installed pins matched. PyPI metadata for 23 pins showed no active advisory or yanked release in this snapshot. npm audit --prefix scripts --package-lock-only --ignore-scripts reported zero vulnerabilities. Bundled chart and font hashes matched [inventory](THIRD_PARTY.md). These checks do not certify commercial licensing or future security.
