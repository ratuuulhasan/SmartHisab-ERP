# Open issues

UI-33.39 · 30 December 2026 · [Release gap review](UI_33_RELEASE_GAPS.md). 81 release-scope tests passed. 8 partial, 4 blocked, 1 resolved by scope. All seven P0 gates remain open. Pilot HOLD. Commercial release NOT READY.

UI-33.38 · 30 December 2026 · [Payroll and production review](UI_33_WORKFORCE_REVIEW.md). 42 local PostgreSQL cases passed in 35.02 s. F12 partial pending independent HR, inventory, finance and correction acceptance. Pilot HOLD. Release NOT READY.

UI-33.37 · 30 December 2026 · [Device and role review](UI_33_ROLE_DEVICE_REVIEW.md). Device suite 40 passed, navigation suite 88 passed with overlap, 78 Chrome checkpoints passed. F13 and F14 partial. Pilot HOLD. Release NOT READY.

UI-33.36 · 30 December 2026 · [Finance review packet](UI_33_FINANCE_HANDOFF.md). 94 local PostgreSQL tests passed in 77.82 s. F07 and F09 partial pending independent accounting and report definition acceptance. Pilot HOLD. Release NOT READY.

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

UI-33.34 · 30 December 2026 · [Pilot entry review](UI_33_PILOT_ENTRY.md). Candidate 6b196a385475. File checks 23 passed. Blank register returned HOLD with 19 reference slots outstanding. No independent approvals supplied or customer days observed. Pilot HOLD, commercial release NOT READY.

UI-33.33 · 30 December 2026 · [Commercial verification](UI_33_COMMERCIAL_VERIFICATION.md). 78 PostgreSQL and 9 packaging tests passed. Use local ZIP 6b196a385475 instead of 236602bbb06b for future rehearsals. F02 and F15 blocked. Pilot HOLD. Commercial release NOT READY.

UI-33.32 · [Local recovery evidence](UI_33_BACKUP_MONITORING.md) does not close hosted storage, key custody, offsite verification, alert delivery, recovery objectives or independent review. No live schedule installed. A host must drain all writers before capture. Use private encrypted scratch storage and a filesystem supporting hard links.

UI-33.31 · [Hosting gaps](UI_33_HOSTING_CAPACITY.md). No authorized staging target. HSTS subdomain and preload decisions, actual proxy, mail, Passenger, cron, private aliases and capacity remain open. The local 100-session p95 was 7.285 seconds. No service guarantee.

UI-33.30 · 38.3, D.3 and F13 still require physical hardware and observed first use. No actual printer, Android or first-time participant results. [Observation sheet](UI_33_DEVICE_ACCEPTANCE.md).

UI-33.29 · F13 and F14 remain partial. [Navigation coverage](UI_33_NAVIGATION.md) does not certify every grant, state or device combination. No independent or customer acceptance. Earlier staging ZIPs lack the latest website.js.

UI-33.28 · F07 remains partial. The two synthetic business dates do not establish provider settlement, tax compliance or independent accounting approval. No unexplained difference in the [new case](UI_33_FINANCE_CLOSE.md).

UI-33.27 · [Access review](UI_33_ACCESS_REVIEW.md) leaves independent assessment of owner data and optional privileged MFA open. Host proxy, cache, session and direct media tests require an authorized target. F05 partial and F03 blocked.

UI-33.26 · [Commercial gaps](UI_33_FINAL_READINESS.md) remain open. Archive 6b9bf9aade6c predates the refund fix. Current staging rehearsal 69128a6c93a7 has W005 and W021 pending target-domain policy. No hosted acceptance.

UI-33.25 · D.3 and 38.3 remain open. No observed first-time owner or physical device run. The loopback launcher works on its host only. Separate synthetic transactions are required for the card and wallet device exercises. No pilot approval.

UI-33.24 · [Local refund fix](UI_33_BILLING_REVIEW.md) applies before new writes. Historical direct-service data has not been inspected. Check any legacy untrimmed or conflicting refund references against an independent register before accepting live totals. No provider, real payment or pilot verification.

UI-33.23 · [Local recovery](UI_33_ENCRYPTED_RECOVERY.md) uses disposable same-machine keys, in-memory register and small fixtures. No verified hosted backup job, encrypted offsite retrieval, independent key custody or cutover. F03 remains open.

UI-33.22 · [Local rehearsal](UI_33_HOSTING_REVIEW.md) cannot prove host Python and Passenger support, edge access, HTTPS, SMTP, cron delivery, encrypted recovery, monitoring or approval. HSTS subdomains and preload await domain review. No live authorization.

UI-33.21 · [Local F11 sample](UI_33_API_REVIEW.md) shows high queue latency at 100 sessions. Full inventory JSON and PDF remain size-dependent. Hosted limits, real printing and external API credentials unverified.

UI-33.20 · F07 requires independent signed review of the [finance worksheet](UI_33_FINANCE_REVIEW.md), VAT and variance treatment, settlement and approval evidence. No actual merchant or customer acceptance here.

UI-33.19 · Four table omissions listed below addressed in the [local candidate](UI_33_OWNER_PORTABILITY.md). Independent sign-off remains pending on the current projection, free-text and nested data, retention and deployment controls. Owner downloads can contain personal and financial information. Restore readiness remains separate.

UI-33.18 · F03 and F05 remain open. [Owner export review](UI_33_EXPORT_REVIEW.md) identifies missing dedicated tables for expense schedules, drafts, wallet requests and stock thresholds. Decide portability and minimization before expansion. Staging cache, session behavior and independent review still pending.

UI-33.17 · [Open evidence](UI_33_RELEASE_ROADMAP.md) includes authorized staging, encrypted host recovery, alerts, physical devices and first owner. Published CMS claims and actual manual settlement still require independent verification. Deferred provider work remains unverified.

UI-33-16 · Setup and POS now have same-owner browser evidence. No first-time participant or physical device observation. D.3 remains open. [Observer form](UI_33_FIRST_OWNER.md).

UI-33-15 · 38.3 remains open pending real Android and shop laptop checks. Browser-native dialog captions and keyboard behavior depend on the device. The switch guard does not intercept refresh or other navigation. [Device checklist](UI_33_DEVICE_CHECKS.md).

UI-33-14 · Manual per-receipt settlement only. Separate wallet approvals. One payout per return. No processor, automatic bank verification, chargeback, bulk deposit or generic card settlement reversal. [Boundaries](UI_33_CARDS.md).

UI-33-13 · Existing shop ledger supports only BDT and Asia/Dhaka. No historical posting dates were reviewed or changed. [Local scope](UI_33_BUSINESS_DATE.md).

UI-33-12 · WooCommerce uses local simulation. Independent store read-back and actual webhook delivery remain unverified. No historical orders were rewritten. [Open checks](UI_33_WOO.md).

UI-33-11 · Scheduled dates do not establish that contact occurred. Follow-ups use the current lead link. A new profile revision hides prior messages. Restricted warehouse access omits reversals of accounting collections. [Timeline limits](UI_33_TIMELINE.md).

UI-33-10 · Historical access reconstruction relies on recorded actions and default initial access. Unrecorded changes that later cancel out cannot be detected. Production history completeness and scale unverified. Keep the trailing estimate separate.

UI-33-09 · D.3 needs first-time human owner observation. Existing active variants and prior receipts can satisfy steps 9 and 10. Stale guided opening links require reopening the step. See [acceptance steps](UI_33_SETUP.md).

UI-33-08 · Physical phone and shop laptop language acceptance remains open. Browser-native prompt buttons follow device settings. The discard warning applies only to covered edited forms and the in-app language button. New or unmapped validation may still require translation. [Device checks](UI_33_LANGUAGE.md).

UI-33-07 · Status checks reflect local configuration only. No adapter import, customer lookup, network test, delivery proof or merchant approval. Native Nagad unavailable. Production verification remains open.

UI-33-06 · Legacy free text cannot establish damage versus expiry. Unclassified adjustments remain separate. Expiry requires recorded batch dates. No automatic disposal. Report consumers should match headers and handle the added summary table. No human pilot or hosted validation.

UI-33-05 · Manual wallet verification only. No live merchant evidence, automated payout, top-up or hosted migration rehearsal. Card remains under Bank. Pending checkout reserves no stock and blocks shift close. Reconcile any external payment before resubmission. See [operating limits](UI_33_WALLETS.md). Release NOT READY.

UI-33-04 · 08.2 remains partial. Direct SQL and bulk changes are outside model save hooks. Log delivery is best effort. [Hosted alert and retention checks](UI_33_MONITORING.md) need an authorized host and reviewer.

UI-33-03 · [Recovery scope](UI_33_RECOVERY.md). Issue 39.3 still needs an authorized host, independent encrypted backup and key recovery, representative volume, objective thresholds and a timed cutover. The local check uses a quiescent synthetic database. No customer backup or hosted recovery is certified.

UI-33-02 · Maintenance gates new writes at authorization. Drain in-flight requests and stop cron separately before migration or recovery. Check upstream retry behavior for WooCommerce 503 responses. Hosted queues, provider acceptance and exhaustive route coverage remain unverified. See [operator instructions](UI_33_MAINTENANCE.md).

UI-33 · See [UI-33 partial feature review](UI_33_PARTIALS.md) for 17 remaining original partials. Host recovery and provider acceptance remain unverified. No new migration. UI-32.5 Nagad protocol and provider access still pending separately.

UI-32.5 · [F.3 remains partial](UI_32_GATEWAYS.md). No merchant profile, approved HTTPS callback environment or provider acceptance. bKash v2 transport and callback compatibility require provider testing. Native Nagad blocked on official merchant integration documentation. No live payment or automatic activation.

UI-32.4 · The console requires working Django, sessions and PostgreSQL. It cannot diagnose its own total outage. No host CPU, RAM, uptime, provider backup verification or external alert delivery is claimed. Use independent monitoring. See [operations guide](UI_32_HEALTH.md).

UI-32.3 · No daily or weekly cycles, advance payment, accruals or auto-pay. Stopping is permanent, a replacement needs another name. The same bill entered separately in the manual expense form cannot be matched reliably. Cron needs hosting setup. Review catch-up drafts following interruptions or renewal. See [owner guide](UI_32_RECURRING.md).

UI-32-02 · Historical amounts without a matching stored rate can appear as Unallocated. Review original bills and the journals before interpreting differences. Report estimates do not establish legal eligibility, filing amounts or tax payment status. No statutory review, live deployment or pilot approval.

UI-32 · Tax grouping by rate verified locally in UI-32-02. Statutory treatment remains unverified. Resolve custom 1350 or Input VAT conflicts before upgrading. Do not mix worker versions when returning adjusted receipts. UI-29 and independent review remain open.

[UI-31 feature verification](UI_31_VERIFICATION.md) · F14 remains partial. Dynamic links, conditional control combinations, external integrations and real devices need separate evidence. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

UI-30 · Dynamic validation copy, assistive technology, physical input, non-Chrome browsers and custom palette checks remain partial. Read [UI-30 review](UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.

UI-29 · Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.

UI-28 · Chrome viewport emulation does not verify physical Android or iOS keyboards, older browsers, handheld scanners or real staff acceptance. No release approval.

UI-27 · Merchant names, authored content, identifiers and references stay as entered. Unmapped validation messages, some operation headings and dynamic statuses can still appear in English. Native password hints and real-device readability need human review. Local evidence does not approve a commercial release.

UI-26 · Product-level photos only. POS filters the current lookup page (up to 40 results). Narrow by name or SKU before filtering. Quantities are not reservations. No derived balance for combos or services. No physical terminal or high-volume image-load certification.

UI-25 · Option choices reflect only the current 40 lookup results. Narrow by name or SKU for more. Cart must be held or completed before language switching. Physical phone, printer and staff observation remain unverified. Error pages can fall back to the bundled mark when branding context is unavailable.

AUTH-01 · High risk for privileged accounts without MFA. A compromised password can expose platform controls. Strongly recommend voluntary enrollment and independent review under F05 before production use.

UI-23 · Owner reports completing the demo. No step-level observations supplied. The public demo models sample stock and sales only. Physical device, assistive technology, cashier comprehension and real shop acceptance remain unverified.

UI-22 · Real Bangla input methods, screen readers and first-time shop staff on low-cost phones still need observation. Browser emulation checks selected screens only.

UI-21 · Invoice and receipt downloads are printable HTML. Live provider approval, real transfers and mail delivery remain external. Some original service errors, provider statuses and administrator-entered instructions remain in their source language.

UI-20 · The wizard guides a real owner in BDT and Asia/Dhaka only. It does not provide a practice register or seed products and transactions. Existing stock receipts and active memberships can satisfy their respective checks. Owners still need to verify quantities, prices and staff assignments.

UI-19 · Assignments require a registered active account. The role editor lists grant capabilities independently of plan availability. Entitlements and warehouse scope still constrain effective access. No invitation flow or automatic role presets were added. Some server validation messages remain English.

UI-18 · Overview lists the first 50 pending payments and open tickets with independent counts and the latest 30 events. Additional payments are accessible via business history. No creation-date estimates, weekly activity statistics, backup status or server monitoring were added. Some underlying configuration field labels, service messages, feature codes and event names remain English.

UI-17 limitations · Combined daily sales and purchases show dates with recorded activity. Stock and dues use the end date. Existing accounting data labels and export formats are unchanged. Physical print output and independent financial sign-off remain unverified.

UI-16 · Cash and bank are posted ledger balances. Physical cash counts and live bank balances require independent comparison. Reconciliation uses manual statement lines. No live bank connection or money movement. Stored account names stay verbatim. High-volume performance and real operator acceptance remain unverified.

UI-15 · Accounting account names still follow stored ledger names. On partial warehouse grants visible balances may differ from branch totals. A POS cashier only sees their own eligible receipts, so authorized ledger and receipt totals can differ. Physical phones and high-volume directory query costs remain unverified.

UI-14 · Catalogue covers use the existing private JPEG endpoint with lazy loading. No separate thumbnail service or POS image feed. Users with trade access alone retain SKU-based inventory access. Batch expiry needs enabled tracking. Real printers, low-end phones and production-scale inventory query costs remain unverified.

UI-13 · There is no separate external supplier invoice number or file upload in this workflow. The supplier list is a selector, not a full-text search. Target hosting load, physical phone usability and the remaining mixed-language accounting labels need review.

UI-12 · No authorized bulk CSV/XLSX sales-list export contract. Only individual receipt print and Save PDF are offered with pos.print. Check the customer selector and filtered totals at production volume. The return editor still requires separate full localization.

UI-11 · Product lookup supplies text variants and prices without authorized thumbnails. Cash, recorded bank/card, existing store credit and authorized dues remain available. Separate bKash and Nagad tenders need settlement and reconciliation contracts. Physical scanners, printers, budget Android devices and cashier acceptance remain unverified.

UI-10 · Target hosting load and physical phone usability remain unverified. Stock warnings require a balance or saved limit. They do not detect a missing size within a stocked product. Quantity leaders compare base units across products, independent of revenue. Port 8001 may still run older code.

Retail UI · UI-09A. [Feature boundaries](FEATURE_MATRIX.md) include remaining English legacy labels and errors, page-local table controls, limited examples, partial advanced disclosure and manual keyboard, hardware and assistive technology checks. Shop search covers tasks. Stock warnings, unified record lookup, best sellers and new wallets require scoped server work. The home dashboard requests several independent reports. Measure these on the target host. Mobile width probes cannot certify field usability.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. Retire any pre-fix rehearsal package from use. Next P22-08-R1A needs independent export and access review. P22-09H needs an authorized staging target. Keep P22-10P blocked until all [entry conditions](pilot/ACCEPTANCE.md) and business-specific approvals are recorded. Stop within Phase 22.

## Historical state

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

P22-10P needs hosted acceptance, independent approvals and separate consent. See [findings](pilot/FINDINGS.md).

## Earlier issues

## P22-09 · Hosted staging unavailable

The owner confirmed there is no staging host and requested local work only. No cPanel, Passenger process, public certificate, private DNS, mail capture, scheduled job or offsite recovery has been verified on a provider. The [local staging rehearsal](PHASE_22_9_STAGING.md) documents local evidence and infrastructure prerequisites. P22-08-R1 still fails both owner payment privacy assertions. Domain warnings W005 and W021 remain.

## Prior open findings

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md). Release gates returned 69 passes and two failures. W005 and W021 require domain review. No incident involving actual customers was established.

## Prior checkpoints

P22-07-R1 · Low · Resolved locally. The December 9999 target filter now renders without overflowing. Invalid month returns 400. [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7. HSTS warnings remain.

## Previous findings

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

Outstanding risks include unverified hosting and recovery, incomplete external provider and credential lifecycle, accounting policies and independent reconciliation, translations and devices, incomplete control coverage and pilot approval. Payroll deductions need settlement and correction rules. Production is restricted to untracked materials. New plans require explicit grants and features.

## Earlier findings

P22-05 · F11 High P0 remains open. [Local benchmarks](PERFORMANCE_REPORT.md) exclude hosted network, TLS, sustained checkout writes and partial grants under load. Full legacy JSON still requires client memory and disk space. PDF, print and aggregate reports can still materialize large datasets. Agree capacity targets, external API credential lifecycle and authorized hosting tests before closure.

P22-04 · F07 High P0 remains open. [Local checks](ACCOUNTING_CONTROLS.md) cover selected postings. Historical records need independent review. Supplier discounts, input VAT, distinct tender ledgers and recurring expense approval require signed rules and fixtures or explicit exclusions. No release approval.

P22-03 · F05 MFA local regression passed. Initial pairing relies on existing password control. Supervise privileged rollout and verify identity independently. Physical authenticator apps, host clocks, reset operator procedures, proxies and session handling require staging acceptance. Key loss invalidates authenticators and recovery digests. Follow [MFA recovery](MFA.md).

P22-02 · F05 warehouse controls now have [local regression evidence](HANDOVER.md). Privileged MFA, independent verification and hosted proxy/session tests remain open. Removing a warehouse while a shift is open also removes the cashier’s close access. Plan reassignment and supervised reconciliation. Earlier descriptions of branch-only access refer to the pre-migration build.

P22-01 · [Phase 22 inventory](PHASE_22_ISSUE_TRACKER.md) retains all 13 open findings. F01, F02, F03 and F15 require external evidence for closure. No change to severity or release decision.

P21-R01 · 2026-12-19 · The local migration timeout cleared after starting the existing demo cluster. F05 remains High P0. Branch-scoped warehouse lists in apps/trading/views.py and lookups in apps/trading/services.py and apps/corrections/services.py cannot enforce distinct staff assignments within one branch. Existing tenant and branch regression results do not certify that separation. All 13 parent findings remain open.

P21-01 · See [the 1.0.0-rc.3 issue summary](FINAL_KNOWN_ISSUES.md) for the current severity, limitations and acceptance evidence. Historical entries below remain for traceability.

P20-01 · The [pilot findings register](pilot/FINDINGS.md) carries forward all 13 open items. No observed customer runs. No customer defect was verified or closed. Host HSTS review remains open.

P18-01 · High · F05 and F11 still block release. Ten worker slots did not prevent connection exhaustion when simulated clients held idle sessions. Explicit per-request teardown fixed the benchmark. Real pool sizing, per-warehouse rights and hosted controls remain unverified. See [security review](SECURITY_AUDIT.md).

P17-01 found no new discrepancy in the tested cycles. Same-branch warehouse grants, finance approval, staging and the other [open audit items](FINAL_FIX_TASKS.md) still require acceptance. W005 and W021 persist.

P16-07 · Label estimated churn and explain missing suspension history. P15-F10 still requires broader acceptance.

P16-06 · Separate POS receipt permission and distinguish invoicing from delivery. P15-F05 and P15-F08 still requires broader acceptance.

P16-05 · Owner-approved customer group pricing through POS and returns. P15-F06 verified on disposable fixtures.

P16-04 · Meter one unit per successful new POS sale across branches per coverage term. P15-F04 verified on disposable fixtures.

P16-03 · Bound ledger API pages and recheck access after nonblocking report reads. P15-F11 still requires broader acceptance.

P16-02 · Independent immutable approval for closed shift variances. P15-F07 still requires broader acceptance.

P16-01 · Private responses use no-store by default. P15-F05 still requires broader acceptance.

## Historical Phase 15 observations · see P16-01 and P16-03 for verified local corrections

The ledger API returned identical 31-row results for page 1 and 2. The ledger HTML request locked a business row. Neither ledger response supplied Cache-Control on the local client. No shared-cache disclosure or duplicate financial posting was observed. See [findings](FINAL_AUDIT_REPORT.md) and [acceptance tasks](FINAL_FIX_TASKS.md).

## K-039 · High · Hosted acceptance pending

Public registration needs approved visible offers, independently approved legal pages and actual verification delivery. This local demo has zero visible offers, no published policy pages and a file mailbox. K-034 and K-022 through K-024 still require hosted evidence. K-026 metering and variance controls passed locally under P16-04 and P16-02. Finance sign-off remains open. Do not enable customer traffic until these gates and independent reviews are resolved.

## K-040 · Medium · Discovery and delivery verification

Check the primary hostname, proxy response headers, sitemap retrieval and search console results after authorized staging. Language overrides apply to individual pages. Reassess sitemap splitting before reaching crawler size limits. Rehearse consent revocation and retry behavior with the real messaging adapter.

## K-038 · SaaS reporting scope and support operations

Reconcile recorded refunds against external statements manually. Churn uses historical coverage dates without historical suspension flags. Sector grouping reflects current classification. Review screenshot retention, backup access and storage growth, and load-test the in-memory current-term summary at target business count before rollout.

## K-037 · Corrected locally in P14-10 · SMS opt-out payload

The same delivery key formerly produced different SMS opt-out links when the second changed. Delivery-specific signing now keeps the link stable across a changed clock. The regression checks a second attempt and unsubscribe. Legacy timestamped links remain accepted. External messaging is unverified.

## K-036 · Demo and acquisition operations

The demo covers sample sales and stock only. Hosted cleanup cadence, proxy source address handling, inquiry retention and privacy terms require operator acceptance. Referral codes track attribution only and do not create rewards. A public signup needs an eligible offer and published terms. See [operations](DEMO_AND_SALES.md).

## K-035 · Owner reminder operations

Hosted SMTP delivery, mailbox placement and cPanel job timing need operational acceptance. Missed 24-hour notice windows are not replayed. Inspect stale sending and review states before manual follow-up. Changes are next-term only. No mid-term proration. The existing workspace export covers workspace configuration and membership only. K-034 still limits automatic checkout.

## K-034 · Gateway acceptance pending

No merchant sandbox credentials or authorized HTTPS callback host were provided. SSLCommerz and aamarPay need hosted verification. Native aamarPay signed delivery is unconfirmed. bKash and Nagad require official merchant contracts and credentials. No live activation. See [acceptance steps](SUBSCRIPTION_SANDBOX.md).

## K-033 · Manual checkout operations

Local demo has no authorized transfer instructions. Configure them in Platform settings before accepting submissions. Independent statement matching, proof retention policy and target-host acceptance remain operational gates. Image hashing cannot detect modified copies. Legacy invoice names fall back to current labels. See [manual checkout](MANUAL_CHECKOUT.md).

## K-032 · Setup scope

Only BDT and Asia/Dhaka are supported. Progress confirms conditions when saved and does not monitor later deletions or stock depletion. Existing receipts can satisfy the stock step. A zero location allowance blocks required location creation. Hosted browser acceptance remains outstanding.

- K-031 (High, public activation gate). Public pricing and signup are implemented locally. No offer or terms were published in the recovered demo. An authorized operator must approve the exact price edition and publish independently reviewed terms per language. Verify SMTP, optional SMS delivery and cleanup cron on staging. The development mailbox and test SMS adapter cannot certify live delivery. Without SMS enforcement the phone is self-reported. Trial controls do not prove one human per account. Remaining limits include BDT and Asia/Dhaka shop defaults, incomplete translation of feature names and validation errors, and later checkout work. This supersedes the public pricing and signup portions of K-028.

- K-030 (Medium, operational). The 14.2 editor previews saved fields and normalized images, not a full staged page. Platform controls are English with separate English and Bangla content libraries. Legal and testimonial attestations record the publisher's confirmation. Collect independent approvals outside the product. Archived revisions including images remain in PostgreSQL. Set retention and monitor capacity before onboarding editors. Test host upload caps, reverse proxy cache policy, long translations and actual mobile devices. CMS work supersedes the content-management limitation in K-028. No legal copy, testimonials or provider integrations were approved by this change.

- K-029 (corrected in P14-01). Initial coverage previously checked only the trial duration, even for future or withdrawn editions. The existing creation service now checks the same eligibility as public pages. Existing terms are unchanged. If an operator previously assigned a future or retired trial, review historical grants separately.

- K-028 (Medium, public launch gate). 14.1 supplies a product tour and pricing guidance only. Editable CMS, public offers, new signup and checkout, live demo and sales contact capture require later subphases. Existing registration still uses the email password link. No approved testimonials or public support address supplied. Policy text is an unreviewed draft. Browser coverage uses Chrome emulation, not physical devices. Recheck typography, translations, assisted navigation and mobile browsers before public launch.

- K-025 (High, corrected locally). A stale role could supply the messaging grant during reconciliation. A publication service could receive an unrelated connection and a queued operation could retain stale connection state. Regression coverage in tests/test_hardening.py exercises fresh permission and destination checks. Do not use the older rc.1 bundle for pilot evaluation.
- K-026 (historical, superseded by P16-02 and P16-04). FR-014 records shift variance without a dedicated independent variance approval record. FR-005 meters image bytes and enforces explicit meter calls, but no production operation emits usage_units. Product and finance owners must define billable events and an approval workflow. Do not sell usage-based plans or rely on automatic shift variance approval.
- K-027 (Medium, open). FR-023 has partial localization. FR-021 lacks uniform outcome and correlation identifiers. Warehouse scope is branch-based. The release matrix lists further feature and browser coverage gaps.

- K-023. 1.0.0-rc.1 requires hosting acceptance. Django deployment checks report security.W005 and security.W021 with default settings. The domain owner must validate subdomain HTTPS coverage and separately decide on preload. The application tests use local HTTP fixtures and offline production checks. Passenger process management, proxy headers, trusted PostgreSQL CA, SMTP and real cron scheduling await staging.
- K-024. The encrypted backup runbook requires host tools and independent recovery keys. Local PostgreSQL restoration covers synthetic database records. GnuPG encryption, off-host retention, private file recovery, point-in-time objectives and switching live traffic were not exercised. Customer legal text is placeholder material. See the release checklist for release owners and remaining decisions.

- K-021. Release operations must measure recovery time, backup encryption, private media recovery, production-sized exports and concurrent checkout latency on the target host. The local drill covers a synthetic PostgreSQL database and scoped read profile. It cannot establish production capacity or recovery objectives.
- K-022. Security review covered repository controls and controlled regression fixtures. Release owners must confirm reverse-proxy request limits and TLS, deployed secrets and log redaction, privileged MFA policy, supported environments and provider-specific acceptance before sign-off. K-005 tracks HSTS preload.

- K-019. Historical SKU balances require a separately designed physical identification and migration process before enabling tracking. This release supports one tracking mode per variant, one identifier per serialized unit and whole identified units. Dual-IMEI devices and external registry validation are outside this acceptance.
- K-020. Kitchen printing uses the browser. Physical printers, routing tickets to multiple stations and hardware acceptance are unverified. KOT billing supports full cash settlement. Paid repairs can be invoiced as existing POS service products. Manufacturer reimbursement, parts costing and automatic repair invoicing are outside the service case workflow.

- K-017. Phase 10 uses credential-free provider doubles. WooCommerce installation and webhook activation, Stripe test-account capture, courier addresses/rates/labels/tracking, real SMS/SMTP delivery and cPanel scheduling await provider-hosted testing. There is no live HTTP transport for WooCommerce, Stripe or a carrier. Mock payment reconciliation supports BDT receipt balances. Automatic fulfilment, platform subscription settlement and bank posting are outside the simulation.
- K-018. WooCommerce publication supports whole-unit stock and requires a supported fulfilment mapping for combos. The worker refreshes explicitly mapped products. Provider volume limits, backlog retention and end-to-end latency require staging measurements.

- K-015. On December 12 the suite verified the local email transport, simulated SMS dispatch, opt-outs and ambiguous delivery handling. Live SMTP delivery, SMS provider acceptance, delivery receipts, cPanel cron timing and privacy/consent wording need staging review. A worker crash or ambiguous provider response requires operator reconciliation. Messages already accepted by a provider cannot be recalled by a later unsubscribe. Links contain unsubscribe credentials and must be redacted from proxy logs.
- K-016. Gift cards are BDT, branch-issued and convertible to named customer store credit. Cash issuance uses back-office cash. Commissions are accruals; payroll and payout processing belong to separate work. Pre-upgrade custom accounts that conflict with reserved codes 2210, 2220, 5210 or 5220 require chart review. A secret rotation can only reproduce an issued card code while the original key is configured as a Django fallback. The recipient's original code remains redeemable.

- K-014. CSV/XLSX imports cover new products and first variants, up to 500 rows and 2 MiB per upload. Report exports are rendered synchronously. Size large historical exports on the target cPanel host before commercial rollout. Bengali/English coverage in this phase targets reporting, import and shared navigation; some earlier operational screens and validation text remain English. Physical print output, assistive-technology acceptance and production-volume limits require staging.

- K-013. Phase 07 reconciles one BDT Bank control balance per branch against manually entered statements. The first statement starts from zero and includes the opening deposit. Subsequent statements continue the previous closing balance. Separate external bank accounts, automated feeds and statutory filing require additional scope or review. Finalized statements and period locks are permanent. Confirm branch mappings, opening balances, reporting volume and operating procedures in staging.

- K-012. Bank refunds are manual records. Confirm provider settlement outside the ERP before recording a bank refund. Quarantined quantity and recoverable value are recorded on the return lines. A subsequent quarantine repair or disposal workflow is outside Phase 06. Cross-branch transfers are received from the destination branch. After receipt, initiate a separately approved transfer for stock that physically moves back.

- K-011. POS records cash and manually acknowledged bank/card payments in BDT. Browser printing and PDF output can be exercised locally. Each physical thermal printer, driver, roll length and scanner still needs a device test. Live acquiring, fiscal certification and returns have separate acceptance gates. Count discrepancies are retained for review.

- K-009. Phase 04 supports BDT, stock-unit receipts, same-supplier freight and manually recorded Cash/Bank payments. External bank settlement, supplier returns, period locking and tax configuration have separate phase gates. Staging performance at peak purchase volume has not been measured.
- K-010. The development profile now requires PostgreSQL environment variables. Verification uses disposable clusters. An existing development database requires its owner's connection settings before applying migrations there. Historical SQLite files are preserved.
Phase 02 recovery reconciled the stale Phase 01 handover with the working tree and local migration recorder. The interrupted terminal result could not be recovered. Replacement test runs are recorded in PROJECT_STATUS.md.

- K-007. Production cron cadence, backlog monitoring and bank reconciliation procedures require staging/operator validation. Manual receipt approval records the operator's decision. Payment-provider verification belongs to Phase 10.
- K-008. Storage-byte and usage-unit limits have a transactional metering service and tests. Future upload and transaction modules must call it when they produce billable usage. The owner export currently contains Phase 01 workspace configuration.

|ID|Impact|Resolution evidence|
|---|---|---|
|K-007|Phase 03 browser label output is verified on Chrome with digital decoding. Printer margins, thermal contrast and physical scanner compatibility remain unverified.|Record printer and scanner models and verify actual A4 and 58 mm output under K-003 before advertising device compatibility.|
|K-001 (resolved locally)|Authenticated PostgreSQL 19.0 role, schema migrations and isolation constraints verified.|Reproduce from a fresh cluster with scripts/check_postgres.py. Hosting credentials and TLS remain staging checks under K-002.|
|K-002|Hosting provider capabilities and capacity are unknown.|Confirm Python/Passenger, PostgreSQL connectivity/TLS, cron, private storage and backup access before staging.|
|K-003|Live provider accounts, printer hardware, tax treatment and legal text have no acceptance evidence.|Record sandbox and hardware results, commercial/legal review and applicable release limitations.|
|K-004|Windows sandbox and interactive user use different Git ownership identities.|Use a per-command safe.directory for this exact trusted workspace when crossing identities. Keep global Git settings unchanged.|
|K-005|Production settings deliberately leave HSTS preload disabled. Django deploy check emits security.W021.|The hosting owner must verify domain and subdomain policy before opting into browser preload.|
|K-006|Password links tested with local test mail. SMTP delivery and proxy configuration depend on the host.|Complete a staging password reset over HTTPS with the production email sender.|
