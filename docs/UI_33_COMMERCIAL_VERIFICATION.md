# UI-33.33 · Commercial verification

30 December 2026 · Local scope complete. **Pilot HOLD. Commercial release NOT READY.**

## Evidence

The first offer remains BDT, Dhaka time and manually verified subscription payments. Automatic payments, WooCommerce and courier are excluded. No merchant, real statement, legal attestation, customer records or live host used.

- Run `python scripts/check_postgres.py --billing-review` with PostgreSQL tools on PATH. Disposable PostgreSQL passed 78 tests in 115.72 s. Django checks and migration drift checks were clean. The suite covers statement matching, competing references, approval replay, renewal, expiry, private exports, refunds, stale sandbox configuration and CMS. The fixture asserts BDT 204.90 collected less 5.00 refunded equals 199.90 net, separate from shop accounting.
- Eight included cases exercised privacy, terms, refund and retention in both languages. A draft without approval stayed private, approved publication was language-specific and withdrawal removed public copy. The CMS approval checkbox records an operator decision. No professional review or actual published policy was verified.
- The prior staging archive 236602bbb06b contained Windows line endings in Bootstrap and Chart.js. Both files matched after line-ending normalization but failed exact inventory digests. The packaging command now disables automatic conversion for the archive invocation only. No global Git configuration or vendor files changed.
- From the QA environment run `python scripts/package_staging.py` then `python scripts/check_commercial_package.py <zip-path>` with its checksum alongside. Check the trusted checkout and archive together. Integrity checks cannot authenticate the publisher. Source c5dbdc5 produced 421 members, SHA-256 `6b196a38547545e42f61e4e10096fef98aa01cb901b55f0dbd35a54bbf2bc765`. No runtime files changed in this task. Extracted rehearsal passed PostgreSQL TLS 1.3, migration history, role checks, routing and ten cron commands. HSTS W005 and W021 remain pending host review.
- All 18 runtime pins had matching inventory entries. All 17 applicable local versions matched, with typing_extensions conditional on Python below 3.13. pip check passed. Four vendored asset digests and six notices matched including the bundled color library, Bengali font and PyOTP. With Django test settings configured, `python -m pytest -q tests/test_commercial_package.py` passed nine file-only tests in 0.40 s. No fresh online advisory scan, wheel redistribution audit or legal clearance is implied.

## Required independent evidence

1. F02 remains blocked. On an authorized isolated host verify real configured instructions, approved statement match, rejected reference, duplicate protection, receipt, refund and ledger reconciliation. Record reviewer, date, build and restricted evidence reference. Keep payment evidence and identifiers out of Git.
2. Obtain qualified review of both languages for all four policies, including operator contacts, cancellation, fees, refunds, retention periods and export. Record approved revision identifiers and review dates privately. Verify public pages, checkout wording and advertising against the approved offer before opening registration.
3. Obtain independent review of the actual distribution channel, dependency licenses, notices, bundled binaries if any and current advisories. Verify hosted TLS, recovery, monitoring, access and accounting controls. F15 still needs separately authorized pilot entry and documented customer acceptance. See [release checklist](RELEASE_CHECKLIST.md).
