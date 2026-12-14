# Maintenance guide

Assign an operations primary and backup before any traffic. Agree service hours, capacity limits, recovery objectives and alert routing in writing. The following cadence is proposed for rehearsal.

|When|Role|Control and response|
|---|---|---|
|At shift start and handover|Operations|Check HTTPS, 5xx, latency, connection headroom, disk and queue age. Compare with approved limits. Pause expansion if unknown or breached.|
|Each cron interval|Job operator|Compare last run, exit code, processed count and oldest waiting item. Investigate missed intervals and duplicate schedules before catch-up.|
|Daily|Billing and support|Review pending references, independent verification, future terms, reminders, disputed receipts, delivery failures and aged tickets. Never retry an uncertain provider charge blindly.|
|Daily close|Finance and owner|Use the [daily worksheet](pilot/DAILY_CLOSE.md). Reconcile invoices, returns, taxes, shift variances, stock, dues, bank and trial balance. Escalate any unexplained difference.|
|Daily and before changes|Backup operator|Check off-host copy, authenticated checksum, matching private files, key recovery, retention and age. Preserve prior good backups.|
|Weekly|Security and operations|Review privileged accounts, inactive membership, support grants, expiring credentials, protected logs and unhandled job failures. Confirm the alert recipient can respond.|
|Before release and after recovery changes|Independent reviewer|Repeat isolated restore, callback reconciliation, regression, access and rollback drills. Check advisories, asset hashes and license notices.|

Use the exact commands and wrapper in [cPanel operations](CPANEL_DEPLOYMENT.md). Production schedules include session cleanup. Sandbox reconciliation belongs only in the isolated acceptance installation. The eight-command restore smoke test is not proof of scheduled execution.

On disruption, record impact and last confirmed posting, preserve evidence, stop the affected operation and follow [incident response](pilot/INCIDENT_RESPONSE.md). Record the reviewed recovery decision and next verification. A green process exit alone cannot establish that queued work or customer delivery succeeded.
