# Phase 18 security and reliability audit

UI-33.35 · 30 December 2026 · [Security review packet](UI_33_SECURITY_HANDOFF.md). 131 local PostgreSQL tests passed in 137.73 s. F05 partial, P22-08-R1A independent review, privileged MFA risk decision and hosted browser/proxy checks pending. Pilot HOLD. Release NOT READY.

## Phase 22 payment export retest

**P22-08-R1 · Local fix verified at ccf6fcc.** The owner JSON v2 export omits proof bytes and hashes. Its reason is empty unless the payment was rejected. All 77 release checks passed in 156.04 s, including both previous failures and six new status and download cases. P22-08-R1A still requires independent security review. The authenticated operator proof route retained no-store and recorded a proof access event. The tests exercised selected business scope with a second business owned by the same user. Separate expiry and foreign-tenant cases remain in the gate suite. Prior downloaded files cannot be recalled by this change. Review any actual prior exposure privately under the incident process.

## Pre-fix findings

## Phase 22.8 update

**P22-08-R1 · High P0 · Open under F03 and F05.** A synthetic owner export included platform-only payment proof and the internal approval note. Direct proof access correctly returned 403. No cross-business disclosure was demonstrated. Block release until export minimization, status and permission regression tests and independent review. See [22.8 audit](PHASE_22_FINAL_REPORT.md).

## Previous security evidence

## Subsequent local controls

[Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) covers trusted peers, enrollment approval, restricted provider simulations, export boundaries and operation permissions. Original audit remains historical. Independent hosted review is outstanding.

P22-05 · Revalidate scoped grants and subscription policy before sending completed exports. Close temporary responses on denied access. Verify OS temporary directory isolation, quotas, cleanup and private file delivery before deployment. Session authentication remains required. No external token lifecycle added.

P22-04 · Local PostgreSQL regressions cover malformed and unsealed journals, duplicate and incorrect reversals, closed periods and invalid bank references. [Scope](ACCOUNTING_CONTROLS.md). Independent audit remains pending.

P22-03 · Supersedes the privileged MFA gap in the historical table for local execution. [Second-factor controls](MFA.md) protect both password entry points, reject stale sessions on elevation and serialize counter and recovery consumption. Two concurrent submissions of the same recovery code produced one 200 and one 403. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. No hosted or independent acceptance.

P22-02 · The [warehouse matrix](WAREHOUSE_ACCESS.md) supersedes the branch-only observation below. Tests cover hidden references, grant revocation in an existing session, payment and receipt access, POS retry, transfers, correction requests, warranty records and queued publication. See [results](HANDOVER.md). Privileged MFA, proxy behavior and independent review remain open.

P22-01 · [F05 plan](PHASE_22_ISSUE_TRACKER.md) retains warehouse, revocation, MFA and proxy checks. Static review confirmed branch-scoped warehouse selection. No runtime security retest or closure in 22.1.

14 December 2026 · P18-01 · Base 835438b · **NOT READY for commercial release**

## Scope and evidence

This is a local defensive review of Django code, authorization paths, configuration, repository contents and automated behavior. All application testing used disposable PostgreSQL databases. No production host, shared hosting account or live integration was exercised. The target database is PostgreSQL throughout. A passing test is evidence only for the exercised case.

The full regression passed **223 tests in 188.84 seconds** and Chrome passed **23 workflows**. No migration drift. Production-equivalent deployment checks retained W005 and W021. The isolated release script passed the three log redaction probes, Passenger import, HTTPS redirect, static asset and invalid configuration checks.

Run `python scripts/check_postgres.py --audit --rollback` and `python scripts/check_browser.py` with CHROME_BIN set. Use `python scripts/check_postgres.py --performance` separately for the [load report](PERFORMANCE_REPORT.md). No production deployment is authorized.

## Access and identity

|Control|Local evidence|Boundary|
|---|---|---|
|Tenant and object scope|Tenant resolution checks active user, business, membership, branch grants and role business. The six-store simulation rechecks 30 foreign receipt IDs under valid local paths, authorized own receipts, blocked switches and refused foreign warehouse orders. tests/test_tenants.py also covers membership revocation and composite relationships.|These cases cannot prove isolation for every endpoint.|
|Branch and warehouse|Scoped warehouse listing requires warehouse.view and entitlement. Wrong-branch edits, inbound transfers at the source branch and hidden private media are tested.|Operational selectors such as trading workspace and POS register selection are branch scoped. No distinct per-person assignment for every warehouse inside a branch is established.|
|Operator access|The billing guard requires an authenticated active superuser. CMS revocation and ordinary staff denials are exercised. A platform superuser needs membership for tenant actions.|No privileged MFA acceptance or hosted session revocation rehearsal.|
|Authentication and sessions|Django database sessions, eight-hour cookie age, secure production cookies, HTTP-only session and Lax policy. Identity tests cover login, logout and CSRF. tests/test_phase18.py exercises the one-hour reset cutoff, reuse denial and invalidation of an already authenticated browser after password change.|No live mailbox or proxy verification.|
|Abuse controls|The login regression rejects attempt 13. The database limiter uses ten-minute identity and source buckets. Browser and API login share the limiter.|Confirm REMOTE_ADDR represents the actual client behind the deployed proxy. NAT and proxy aggregation may affect unrelated users.|

## Request and data handling

- **CSRF and APIs.** Session authentication and authenticated DRF defaults are combined with explicit object checks. API login and switch without a CSRF token are denied in the identity tests. Reviewed CSRF exemptions in integration callbacks and sandbox return/notification views. The sandbox return renders a fixed message and does not activate subscriptions. Signed callback tests cover mismatch, replay, concurrent initiation, expiry and disabled configurations. External-client authentication remains a separate acceptance gate.
- **Output encoding and query handling.** CMS tests reject markup, unsafe destinations, unsafe asset formats and invalid themes. The new literal search regression uses an apostrophe, ampersand, percent and angle brackets, checks exact matching and verifies HTML escaping. The application search uses Django ORM filters. The runtime cursor statement found in the reviewed app code sets a constant read-only snapshot isolation level. No request-built SQL was identified in the inspected paths. This is bounded evidence, not a guarantee for future or third-party code.
- **Uploads and private files.** Product uploads are limited to JPEG, PNG and WebP at 5 MiB and 8 megapixels. They are decoded, normalized and re-encoded. Regression coverage includes private image isolation on business switch, archive validation, CMS publication, private support attachments and payment evidence access. Production storage separates static and private directories with restrictive default file permissions. Check direct web-server aliases and backups separately.
- **Subscriptions and money.** Tests cover expiration without a cron run, read/export policy, usage limits, competing last-unit sales, manual proof duplication, separate review, and sandbox payment mismatch and reconciliation. No merchant settlement or live provider approval occurred.
- **Transactions.** POS, purchase and correction posting use atomic business locking and bounded retries for PostgreSQL 40001 and 40P01. Independent connections verify NOWAIT lock contention (55P03) and post-commit release. A controlled exception with PostgreSQL deadlock SQLSTATE after the first posting verifies rollback and one successful replacement posting. It simulates the retry path, not a measured live deadlock frequency. Real concurrent POS, duplicate key, rollback, accounting and stock checks run in the full suite.
- **Jobs and recovery.** Integration workers claim available connections using skip_locked. Tests cover duplicate events, competing workers, retries, revoked access and ambiguous delivery. Eight management commands were exercised on a restored database. A custom-format PostgreSQL dump and restore and a prior Phase 12 reader check cover synthetic invoice and stock data. They do not show that encrypted private files can be restored or that every schema change can be reversed without lost data.

## Secrets, dependencies and operations

A filename-only scan of tracked content at baseline checked private key markers, common token formats and credential-bearing PostgreSQL URIs. No matching text file was reported. The tracked environment file pattern returned .env.example only. Ignored files, binary archives, git history and host secrets were outside the scan. No credential values were exported.

The installed environment passed pip check. pip-audit was unavailable. Release-specific [PyPI JSON](https://docs.pypi.org/api/json/) returned zero listed vulnerabilities for 23 Python pins, including the conditional Python 3.12 dependency. npm audit reported zero advisories for the QA lock. The npm bulk advisory response was empty for Bootstrap 5.3.9, htmx.org 2.0.11 and Chart.js 4.5.1. Their local hashes matched docs/THIRD_PARTY.md. These are point-in-time registry observations. Repeat before distribution and check hosting OS, PostgreSQL, native libraries and bundled transitive code separately.

Production uses explicit hosts, TLS verify-full for PostgreSQL, secure cookies, no debug output, HTTPS redirection, one-year HSTS and opt-in proxy trust. Local deployment checks use synthetic host and mail settings. They do not handshake with the production database or host. See [Django error reporting](https://docs.djangoproject.com/en/5.2/howto/error-reporting/) for why raw reports require care. The new production formatter emits time, severity, logger, validated route name, status and exception type as available. It discards message strings, URL parameters, request bodies and tracebacks. Django request, security CSRF and server logger checks use a synthetic marker. Warning and error output goes to stderr. Operators must configure restricted collection and alerts. Django admin error emails are no longer the fallback. Command output, reverse-proxy access logs and provider dashboards are independent surfaces.

## Prioritized residual findings

No Critical defect was confirmed in this bounded run. High findings include unverified controls as well as missing functionality. A gap is not evidence of a successful disclosure.

|Severity|Finding|Required acceptance|
|---|---|---|
|High · F05|Same-branch warehouse authority, privileged MFA and session controls remain incomplete.|Approve the warehouse matrix and verify revocation across reads, postings, queued work and exports. Exercise privileged login, recovery, expiry and cache behavior on the real proxy.|
|High · F01/F03|Hosted private file routing, client address handling and full encrypted recovery are unproved.|Rehearse on authorized staging with secret rotation, SMTP, database TLS, matched media hashes, off-host recovery and rollback timings.|
|High · F02/F11|Live settlement, external-client credentials and capacity under production traffic are unverified.|Reconcile real provider sandbox evidence, scope and revoke client access, set resource budgets and retest.|
|High · F07/F15|Independent finance, security and operations sign-off remains outstanding.|Do not enroll paying customers pending the existing release gates.|
|Medium · F10|Sanitized stderr needs operational forwarding, correlation, job failure alarms and tested recovery.|Verify redaction beyond Django, alert receipt and operator response.|
|Medium · F11|Large unpaged inventory requests and exports can still consume substantial memory. Connection exhaustion occurred during benchmark calibration.|Use pagination, worker limits and deployment-specific connection budgets. Test large exports separately.|
|Low · W005/W021|HSTS subdomain inclusion and preload remain disabled.|Review HTTPS on every subdomain and domain ownership before enabling either option.|

See [the remediation register](FINAL_FIX_TASKS.md) for dependencies and remaining commercial blockers. No parent audit finding is closed by this review alone.
