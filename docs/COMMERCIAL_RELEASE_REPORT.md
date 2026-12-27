# SmartHisab ERP commercial release review

UI-33.26 · 28 December 2026 · [Commercial review](UI_33_FINAL_READINESS.md) complete. Pilot HOLD, commercial release NOT READY. Eight partial, four blocked, F08 resolved by scope. All seven High P0 findings open. Release scope 81 passed after correcting test clock setup. No deployment.

**27 December 2026 · Pilot HOLD · NOT READY.** [UI-33.17](UI_33_RELEASE_ROADMAP.md) narrows the offer to BDT, Dhaka time and manual subscription verification. Automatic subscription payment, WooCommerce and courier are excluded. Require independent checks of enforcement, published content and manual settlement. No new host or pilot evidence. Earlier review follows.

**Pilot HOLD · Commercial release NOT READY** · 21 December 2026. F08 is resolved by scope. Eight remain partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve unresolved, including all seven High P0 gates. No real customer enrollment, trading days, independent acceptance or staging host.

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. [Current commercial checklist](RELEASE_CHECKLIST.md). No version promoted.

## Earlier review

P22-10 · 21 December 2026 · **Pilot HOLD · Commercial release NOT READY.** No real customer participation, trading days, owner acceptance or hosted validation. Twelve unresolved parents including seven P0. [Pilot evaluation](PHASE_22_10_PILOT.md).

[Checklist assessment](RELEASE_CHECKLIST.md) includes all 30 areas. No approval or change to release version.

## Prior decisions

**NOT READY** · P22-08 · 21 December 2026 · Application baseline 607f1fa. Of 13 original findings, F08 is resolved by scope, eight are partial (F05, F07, F09, F10, F11, F12, F13, F14) and four blocked (F01, F02, F03, F15). Twelve remain unresolved, including all seven High P0 gates.

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md). 69 release checks passed and two confidentiality checks failed. No pilot, deployment, version promotion or release authorization. Reassess after remediation and independent acceptance.

## Prior decisions

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

## Historical decision

14 December 2026 · Phase 21 · P21-01 · Target 1.0.0 · Internal package 1.0.0-rc.3

## Verdict — NOT READY

Keep customer enrollment, paid distribution and deployment on hold. Seven P0 gates remain among thirteen open parent findings. No qualified legal approval or real customer pilot acceptance was documented. The archive version identifies a build for evaluation and grants no release authority.

The review began at ca4a5767afde4bd39d7dba8735aefb9b85299f55. Application, settings, templates, tests and scripts were unchanged from the Phase 18 implementation at d65ce49. Phase 20 and this review supply documentation. No Phase 19 sign-off was assumed. No external account, live host or real customer data was used.

## Evidence by decision area

|Question|Assessment|Release implication|
|---|---|---|
|Do all marketed features have acceptance evidence?|No. [SRS](SRS.md), [catalogue](FEATURES.md) and [original matrix](FINAL_AUDIT_REPORT.md) cover 40 module rows and ten web and portal areas. The 150 historical probes are grouped checks. They do not give a current completion percentage.|The default POS, stock and accounting guides have corresponding local journeys. Published CMS content and actual sellable plans still need a signed claim-by-claim review.|
|Is tenant and administrator access adequate?|Scoped membership, object access, denied switches, private files, operator guard and receipt grants have regression coverage. The six-store case includes 30 rejected foreign receipt substitutions.|Same-branch warehouse separation, privileged MFA and session and proxy controls remain High.|
|Are posting, stock and financial results accurate?|[Six synthetic stores](BUSINESS_SIMULATION_REPORT.md) reconciled 110 journals, 236 posting pairs, stock and open items against independently calculated results. The integrated scenario is part of regression.|This covers the selected examples. Independent accounting approval for real tax, cost and tender rules is outstanding.|
|Do subscriptions, renewals and payments work?|Synthetic invoices, operator-reviewed payments, duplicate prevention, term boundaries, grace, expiry and provider simulations are tested.|No live merchant settlement evidence. Native bKash and Nagad adapters are absent. No claim of automatic live collection.|
|Can owners register and onboard?|Browser tests exercised pricing, email verification with a test mailbox, provisioning, pause and resume, expiry preferences and renewal options.|Approved offers, final terms, deliverability and hosted sender configuration are unverified.|
|Are the public site and Super Admin ready?|Local public navigation, CMS preview and publishing, operator billing and support workflows passed within tested roles.|Review actual bilingual content, verified contact channels, maintenance behavior, production indexing and role/device coverage before invitations.|
|Can support serve paying customers?|Private tickets, replies, attachment access and help articles have local evidence.|No agreed staffed hours, emergency channel, response contract or incident drill with customers.|
|Is hosting configured and HTTPS enabled?|The production settings and offline Passenger checks cover redirects, explicit hosts, required secure settings and static assets.|No deployed certificate, actual TLS handshake, cPanel proxy trust, direct media denial or uptime evidence. W005 and W021 require domain review.|
|Are monitoring and error logs operational?|Sanitized Django stderr output is tested. Local job commands and retry paths run.|No observed production alert, cron reliability, queue recovery or on-call response.|
|Can we upgrade, recover and roll back?|Representative migrations, database restore, historical reads and the [rollback runbook](RECOVERY.md) exist.|No exact-host upgrade, encrypted database plus file restore, timed recovery, or safe post-cutoff replay proof.|
|Are software rights and legal terms cleared?|[Dependency inventory](THIRD_PARTY.md) records pinned components, licenses and notices. No qualified professional sign-off was supplied for redistribution, terms, privacy, refunds or retention.|Require independent review of the exact package, actual terms, rights and data practices before use.|
|Is customer acceptance documented?|[Pilot findings](pilot/FINDINGS.md) document zero enrolled businesses, zero observed trading days and no owner acceptance. [Pilot plan](PILOT_TEST_PLAN.md) is preparation only.|A real authorized pilot, reconciliation, incident review and signed exit decision are mandatory before wider release.|

## Scope reconciliation

Review the [current known issues](FINAL_KNOWN_ISSUES.md) alongside the [Phase 15 register](FINAL_FIX_TASKS.md). F04 metering and F06 customer pricing have local closure. Later changes also addressed invoice status, variance review, receipt access, private caching, ledger pagination, logging and churn wording. These corrections do not close the surrounding requirements.

- **01–12** — Subscription controls, billing and team access have local workflows. Health monitoring, transaction portability, support readiness, dashboard coverage, warehouse authority and supplier groups remain incomplete.
- **13–24** — Product, variant, pricing, checkout, inventory, returns and transfer results are bounded by fixtures. Restrict claims about real printing, aging, input taxes, purchase discounts, shipment lifecycle and courier fulfillment.
- **25–32** — General ledger, statements and selected rewards are exercised. Separate wallets, recurring expenses, input VAT, segmentation and production notification delivery require evidence.
- **33–40** — Do not advertise live synchronization, complete employee management, unrestricted localization, manufacturing, complete report coverage or comprehensive recovery. Validate the actual published catalogue and integrations separately.
- **A–J** — Local website and portal testing covers marketing pages, editing, signup, setup, manual billing, sandbox behavior, owner portal, acquisition, support and deployment checks. Merchant, device, legal, hosting and customer evidence remains external.

## Final local verification

|Command or check|Observed result on 14 December 2026|
|---|---|
|`python scripts/check_postgres.py --audit --rollback`|223 passed in 532.92 seconds. No migration drift. Representative legacy upgrades and the six-store scenario passed.|
|Restored database|Eight commands executed, prior Phase 12 reader verified invoice and stock. Synthetic dashboard matched BDT 25 net sales, 0 purchases, 21 profit and 8 stock.|
|Production-equivalent settings|Two deployment warnings, W005 and W021. 43 static files collected. Passenger import, HTTPS redirect, invalid configuration rejection and log redaction passed locally.|
|`python scripts/check_browser.py`|23 Chrome workflows passed, including onboarding, billing, POS, returns, support, CMS and PDF dimensions.|
|Dependency inventory|Python 3.13.17. pip check passed. All 22 applicable pins matched after package-name normalization. PyPI release JSON reported zero listed advisories and zero yanked releases across 23 pins. npm QA lock audit and direct Bootstrap, htmx and Chart.js advisory checks returned no findings. Chart.js, Bootstrap grid, htmx and Noto Sans Bengali SHA-256 values matched. This point-in-time review does not certify legal rights or future security.|

### Separate performance rerun

`python scripts/check_postgres.py --performance` passed in 164.11 seconds. All requests used synthetic sessions with at most ten concurrent application workers. Queue time is included. The mix was lookup, price preview, dashboard, ledger and inventory. Sustained write traffic and the actual host remain untested.

|Sessions|Requests|HTTP errors|Median ms|p95 ms|SQL per request|Requests/s|
|---|---:|---:|---:|---:|---:|---:|
|10|50|0|1206.0|1339.3|16|7.37|
|50|250|0|3791.7|6210.6|16|7.86|
|100|500|0|5209.7|11841.2|16|10.04|

The 100-session p95 increased from 5750.7 ms in Phase 18 to 11841.2 ms on the same application revision. Run-to-run variation is material. The cause was not isolated. Do not infer an acceptable hosting tier or a software regression from one run. Repeat on an authorized host with agreed thresholds and measured database resources.

The [security review](SECURITY_AUDIT.md) and [performance report](PERFORMANCE_REPORT.md) record the earlier scope and limitations. Local test success does not establish capacity or security on a production host.

## Handoff

1. Start with [release notes](RELEASE_NOTES.md), [installation](INSTALLATION_GUIDE.md), the [customer manual](CUSTOMER_USER_MANUAL.md) and [Super Admin manual](SUPER_ADMIN_MANUAL.md).
2. Review the [deployment checklist](PRODUCTION_DEPLOYMENT_CHECKLIST.md), [maintenance guide](MAINTENANCE_GUIDE.md), [upgrade guide](UPGRADE_GUIDE.md), [security policy](SECURITY_POLICY.md) and [support policy](SUPPORT_POLICY.md). Policies are internal drafts.
3. First resolve P16-08 under F05. Define owner, unassigned staff, source and destination warehouse access and prove revocation across reads, posting, exports and jobs. Resolve other gates with named reviewers and restricted evidence references. Run candidate checks again on the exact approved scope.
4. Seek separate pilot authorization only after the [entry checklist](pilot/ACCEPTANCE.md) is satisfied. Obtain real customer acceptance and independent final reviews before reconsidering commercial distribution. A version tag, external publication and deployment require separate authorization.
