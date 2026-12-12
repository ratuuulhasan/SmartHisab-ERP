# SmartHisab ERP 1.0.0-rc.1 · 2026-12-12

Decision — local staging candidate prepared. Commercial launch and live deployment remain unapproved. Identify the exact revision using the Git commit embedded in the archive and record its SHA-256 in the delivery register.

## Local evidence

- [x] Existing PostgreSQL migrations applied on fresh and populated fixtures. No model drift or new schema change.
- [x] 121 pytest checks passed in 95.00 seconds, including isolation, concurrent checkout and financial reconciliation.
- [x] Chrome completed 11 workflow checks on disposable demo businesses, including denied business switching, printed output, sales, reports, integrations and restaurant setup.
- [x] Passenger module loaded with production settings. HTTPS redirect and invalid host, storage and environment rejection passed. Collected 37 static files. Deployment check emitted W005 and W021.
- [x] Subscription expiry, renewal, engagement and integration commands ran on a restored fixture. PostgreSQL dump listing and restore succeeded. Previous revision 8277921 read the prior invoice and stock value. Current dashboard and ledger totals reconciled.
- [x] Installed pins, pip consistency, bundled asset hashes and [license inventory](THIRD_PARTY.md) checked. No new dependency.
- [x] [Installation](CPANEL_DEPLOYMENT.md), [onboarding and demo](ONBOARDING.md), [recovery](RECOVERY.md) and [release notes](../CHANGELOG.md) prepared.

## Outstanding release gates

- [ ] Hosting operator records staging host, interpreter, dependency install, Passenger start/restart, TLS and proxy evidence, host allowlist, PostgreSQL CA, static exposure and private-media denial. Resolve or formally accept both HSTS warnings.
- [ ] Operations confirms real cron scheduling, mail recovery, protected logs and alerts, encrypted off-site backup, media restore, recovery time, cutoff, prior-release restart and rollback rehearsal.
- [ ] Security and QA approve production-volume load, supported devices, access revocation, privileged controls, accessibility and language coverage. Review K-014 and K-019 through K-024.
- [ ] Product owner signs off plan limits, billing and expiry/export policy. Require real provider evidence before enabling offered integrations. Hardware tests remain open.
- [ ] Release owner approves exact artifact digest, final dependency advisory check, applicable redistribution notices, commercial terms, tax and privacy review, support contact and release tag.
- [ ] Record explicit authorization, release owner, date, destination and rollback operator before live deployment.
