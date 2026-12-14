# Production deployment checklist

1.0.0-rc.3 · **All production gates below are pending.** Complete a restricted copy with reviewer, date, candidate hash, environment alias and evidence ID. Local automation cannot check a production box.

## Before any traffic

- [ ] Written target authorization, signed release scope, independent security, finance and operations reviews and approved incident contacts. Record current release and rollback owner.
- [ ] Confirm [all blocking items](FINAL_KNOWN_ISSUES.md) have evidence. Require legal approval for the actual terms, privacy, refund, retention and customer-facing support commitments. Confirm distribution rights and required notices.
- [ ] Rehearse the exact build on approved staging. Verify archive hash, supported Python, libpq, PostgreSQL roles, verified TLS and storage limits. Observe realistic sustained posting and reporting with cron active.
- [ ] Confirm dedicated secrets in Passenger and cron, explicit canonical host, HTTPS certificate chain, HTTP redirect, trusted proxy headers, actual client address, secure cookies, private cache response and HSTS domain decision.
- [ ] Verify static alias, protected media and denied direct access to private files, backups and environment. Verify platform MFA, branch and warehouse rights and revoked access.
- [ ] Approve SMTP sender, support mailbox, approved offers and public revisions. Keep sandbox credentials out of production. Confirm every enabled integration with matched test settlement or delivery evidence.
- [ ] Route sanitized logs to protected storage. Test real alerts for 5xx, failed jobs, payment gaps, database capacity and backup age with named responders.
- [ ] Restore encrypted database and matching files on an isolated host. Verify checksums, permissions, recovery time and data gap. Rehearse the exact prior-release rollback.

## Authorized change window only

- [ ] Follow [upgrade controls](UPGRADE_GUIDE.md). Drain writes and jobs, capture a recovery point, check pending migrations and available disk. No automatic data resets.
- [ ] Run deployment checks, migrations, concurrent index validity checks, static collection and Passenger restart using [cPanel instructions](CPANEL_DEPLOYMENT.md). Verify the selected release, public site, login, platform restrictions and private assets.
- [ ] Confirm balances, inventory and invoice continuity. Enable schedules once, observe queue progress and reconcile uncertain callbacks before retrying. Stop and invoke rollback on any failed gate.
- [ ] Obtain separate written pilot approval before named-store enrollment. Keep broad traffic and indexing closed. Require actual [pilot exit](pilot/ACCEPTANCE.md) and a new approval before any wider release.

Change ID _____ · Window _____ · Operator _____ · Reviewer _____ · Rollback evidence _____ · Decision _____
