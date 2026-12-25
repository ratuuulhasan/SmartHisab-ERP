# SmartHisab ERP · Remaining work · 24 December 2026

UI-32 update · Baseline 17.3 verified locally. 29.3 now verified locally for rate groups and input VAT. Unknown historical differences are shown separately. 26.3 now has owner-reviewed monthly bills. See [scope](UI_32_RECURRING.md). 08.3 verified locally for [platform health](UI_32_HEALTH.md). F.3 is now partial. [bKash sandbox code](UI_32_GATEWAYS.md) verified locally only. Native Nagad and hosted provider verification are outstanding. Other UI-31 findings remain as recorded.

[UI-31 feature verification](UI_31_VERIFICATION.md) · 150 checks across 40 modules and 10 site/portal areas. 113 verified locally, 20 partial, 5 missing, 8 unverified, 4 excluded by scope. Local preview http://127.0.0.1:8013/. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

**Commercial release NOT READY. Pilot HOLD.** This summary uses the latest [release tracker](PHASE_22_ISSUE_TRACKER.md), [feature matrix](FEATURE_MATRIX.md) and UI evidence through UI-31. No new full release audit. Issue counts are release decisions, not a completion percentage.

## Product and usability

- UI-30 · See the [quality review](UI_30_QUALITY_REVIEW.md) for localized titles, task navigation and physical acceptance limits.
- UI-29 · Physical phone, soft keyboard, scanner and consenting cashier observations pending. Follow [cashier test](UI_29_CASHIER_TEST.md) in an isolated test shop. No device acceptance or release approval.
- UI-23 owner reports finishing the sample demo. No per-step outcomes, help level, device or timings were supplied. Leave staff comprehension, physical phone, assistive technology and production POS acceptance open.
- UI-24 public website brand mark and favicon verified locally. CMS overrides retain precedence. No trademark clearance implied.
- UI-25 local cashier, branding and navigation checks passed. Browser evidence covers partial checkout and receipt. PostgreSQL simulation covers size exchange, collection, stock, journals and access denial. Observe a consenting cashier on a low-cost device before acceptance. UI-26 adds product photos, grouped filters and read-only warehouse balances. Confirm usability and photo transfer performance on low-cost phones.
- Follow up on English-only secondary forms, guided help, field examples, confirmations, report tables and other browsers. Test actual 58/80 mm printouts and A4. Document which actions are page-only.
- Scope decisions before new backend work include cross-record search, separate wallet reconciliation, bulk sales exports and additional shop presets. Plan these separately. Offline sales, voice and AI are future options.

## Seven high-priority release gates

|Finding|Status|Evidence still required|
|---|---|---|
|F05 Access|Partial|Independent P22-08-R1A export and access review following the local fix. Verify warehouse boundaries, MFA, sessions and proxy behavior on the target.|
|F07 Finance|Partial|Independent review of discounts, VAT, payment accounts, landed costs, returns, approvals and source-to-ledger reconciliation.|
|F11 Capacity|Partial|Agree latency and resource limits, test concurrent sessions on authorized staging and verify external credential revocation.|
|F01 Hosting and policy|Blocked|Authorized cPanel PostgreSQL host, Passenger, TLS, SMTP, schedules, monitoring, rollback rehearsal and qualified policy review.|
|F03 Recovery|Blocked|Independently verify export scope and practice coordinated database and private media restore against agreed time and loss targets.|
|F02 Payments|Blocked|Provider approval, actual settlement, failure and replay handling and reconciliation for every advertised method.|
|F15 Pilot|Blocked|After entry approvals, obtain permission for 2–5 businesses, document daily reconciliations, incidents and independent exit decisions.|

## Other release findings

Partial F09 reports need dated source checks and expiry definitions. F10 needs alert, retention and queue recovery evidence. F13 covers translations, browsers, hardware and staff checks. F14 needs role-by-action positive and negative tests including database effects. F12 needs independent payroll, manufacturing cost and correction review. F08 alone is closed by the agreed order and invoice scope, excluding shipment and delivery.

The next independent release review is P22-08-R1A. Staging needs separate authorization. Follow [pilot entry rules](pilot/ACCEPTANCE.md). Passing local UI tests cannot replace these gates.
