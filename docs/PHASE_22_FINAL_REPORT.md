# Phase 22 report · Interim through 22.7

P22-07 · 21 December 2026 · **Local regression complete. Commercial release NOT READY.** [Phase 22.7 regression report](PHASE_22_7_REGRESSION.md). PostgreSQL passed 280 tests in 672.06 s, including the five new cases. The separate accounting run passed 24 tests with migration round trip. Chrome passed 25 scenarios. No migration drift. W005 and W021 remain.

F08 stays resolved by scope, eight findings remain partial and four blocked. Twelve unresolved including seven P0. No external approval or pilot. Hold at 22.7.

## Previous checkpoint · 22.6

**NOT READY** · 21 December 2026 · P22-06 · [Evidence and remaining gates](PHASE_22_6_EVIDENCE.md). F08 resolved by approved scope. Eight partial findings (F05, F07, F11, F09, F10, F13, F14, F12) and four externally blocked (F01, F03, F02, F15) leave 12 unresolved including all seven P0.

PostgreSQL audit with rollback passed 275 tests in 715.95 s. No migration drift. Eight cron commands, prior-code reads, restored private JPEG hash and dashboard, Passenger import, HTTPS redirect, static files, invalid configuration rejection and log redaction passed locally. Deployment warnings security.W005 and security.W021 remain. Chrome passed 25 checks on retry after the original 90-second timeout and a Windows profile cleanup error.

## Historical report through 22.5

19 December 2026 · **NOT READY** · Local controls and performance measured through P22-05

[Issue tracker](PHASE_22_ISSUE_TRACKER.md) covers all 13 outstanding findings. Zero resolved and 13 unresolved. Four of those 13 are classified as externally blocked for closure (F01, F02, F03, F15). Nine remain open for work, some also require policy decisions or independent review. All seven P0 gates remain.

- Verification scope — compared IDs, original text, priorities and acceptance criteria with both registers and inspected tenant migrations, selectors and tests. P22-02 added [warehouse enforcement](WAREHOUSE_ACCESS.md) and tenants.0005. Final local checks passed 231 PostgreSQL tests in 244.79 seconds, including the 22 focused tests also run separately, and 23 Chrome workflows.
- Security — local tests cover explicit assignments, same-branch denials, cross-tenant isolation and revocation. P22-03 added [MFA](MFA.md) and authentication.0002_mfa. Final local checks passed 240 PostgreSQL tests in 246.90 seconds, 16 focused checks also run separately and 24 Chrome workflows. Hosted proxy and session checks, recovery operations and independent review remain open. W005 and W021 require domain review.
- Accounting — P22-04 · [Accounting controls](ACCOUNTING_CONTROLS.md) verified locally. PostgreSQL passed 254 tests in 325.02s, including 24 focused tests also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger, static assets, HTTPS redirect and log redaction passed locally. No migration drift. Deployment warnings W005 and W021 await domain review. F07 High P0 remains open for finance rules and independent sign-off.
- Historical regression — [P21-R01](HANDOVER.md) recorded 223 PostgreSQL tests and 23 Chrome workflows passed. These results predate Phase 22.
- Performance — [P22-05 measurements](PERFORMANCE_REPORT.md) show SQL/request down 22.8% and 100-session p95 down 8.9% in one local run. Ten-session results varied. F11 remains open. PostgreSQL passed 261 tests in 283.35s, including 56 focused checks also run separately. Chrome passed 24 workflows. Restore, prior-code reads, eight cron commands, Passenger import, HTTPS redirect, static assets and log redaction passed locally. No migration drift. HSTS warnings W005 and W021 await domain review.
- Staging — BLOCKED pending authorized infrastructure and operational evidence. No deployment.
- Pilot — PENDING. Use the [pilot plan](PILOT_TEST_PLAN.md) only after approval for 2–5 businesses. No customer acceptance documented.

Stop at 22.5. Update this report with fresh results after authorized remediation. No release, staging or pilot approval.
