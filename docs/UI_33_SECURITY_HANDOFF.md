# UI-33.35 · F05 independent security review

30 December 2026 · **High P0, partial. Pilot HOLD. Commercial release NOT READY.** This packet contains local engineering observations. No independent assessment, customer enrollment or live test was performed.

## Candidate and boundaries

Source c5dbdc5, review baseline 330c3c0. Git diff across the staging source allowlist was empty. The local ZIP SHA-256 matched `6b196a38547545e42f61e4e10096fef98aa01cb901b55f0dbd35a54bbf2bc765`. This step changes tests and documentation only. Record the exact test commit as well as the package digest. Repeat affected checks after any change to the candidate or hosting configuration.

Run `python scripts/check_postgres.py --access-review` in the QA environment with PostgreSQL tools on PATH. Use only isolated synthetic shops. Keep actual customer data, account details, authentication secrets, export contents and payment proof outside the review record.

## Reviewer worksheet

Use a private copy. For every row record reviewer alias, date, environment, build, role, business and branch aliases, expected versus observed result, evidence reference, unresolved risk and retest decision. Verify both allowed and denied behavior.

|ID|Review and expected observation|Evidence to reproduce|
|---|---|---|
|SEC-01|Only a selected active owner obtains a business export. All staff grants, a platform-only account and a different selected shop do not confer ownership. Revocation before delivery prevents download.|test_export_review.py, test_owner_portability.py and the [export field list](UI_33_EXPORT_FIELDS.csv)|
|SEC-02|Check pending, approved and rejected payments in both export modes. No proof bytes, hashes or verification notes. Only the customer-facing rejection reason may be present. Verify ticket attachments remain scoped.|phase22_acceptance.py and test_support_analytics.py. Review [P22-08-R1A](UI_33_EXPORT_REVIEW.md) independently.|
|SEC-03|A verified operator receives the normalized proof with sandbox and nosniff headers and one successful view event. Repeating the request after demotion, account disablement or session expiry denies access with no second successful view. Both responses must be private, non-storable and excluded from indexing.|phase22_acceptance.py test_private_proof_rechecks_existing_session. This fixture begins with a verified session. Check the actual sign-in flow separately.|
|SEC-04|Confirm owner, staff and other-tenant scope for warehouse selection, stock, reports, transfer endpoints, checkout retries and print revocation. Confirm both transfer ends are authorized. Check API pagination and revocation before inventory delivery.|test_warehouse_access.py, test_api_review.py and test_receipt_access.py|
|SEC-05|Check password login, enrollment, single-use recovery, privilege changes and factor replacement. Capture the residual risk of optional MFA for privileged accounts. Where no factor or mandatory business policy applies, a password alone can grant platform access. Do not record any codes.|test_identity.py, test_mfa.py and apps/authentication/mfa.py|
|SEC-06|On a separately authorized staging host verify TLS and trusted proxy handling, direct private file denial, session expiry, sign-out and browser Back on a shared terminal. Confirm the proxy does not serve a cached response to another session. Check downloaded files and print queues separately.|Hosted evidence pending. Django headers cannot retract an already saved file or printed receipt.|

If any private data is visible outside its permitted scope, stop the affected activity and follow the [incident procedure](pilot/INCIDENT_RESPONSE.md). Obtain an independent decision on the privileged MFA risk and actual deployment controls. Record the F05 security reference in the private [pilot register](UI_33_PILOT_ENTRY.md) only after acceptance. F15 and store authorization remain separate.

## Local results

- pip check and Django system check clean. No migration drift. The isolated PostgreSQL access suite passed 131 cases in 137.73 seconds with zero failures or skips. The temporary server stopped.
- All three new proof checks passed. No proof bytes or additional successful audit event were observed on the second request. The suite also ran three receipt access cases, eight warehouse cases and eleven MFA cases. These counts are included in the total, which also includes business workflow regressions.
- No runtime defect was reproduced in this scope. Browser history, external caches, device handling, reviewer independence and deployment controls remain unverified. F05 remains partial. Pilot HOLD and release NOT READY.
