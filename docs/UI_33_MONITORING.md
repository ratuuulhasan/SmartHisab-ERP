# UI-33.4 · Operational audit correlation · 08.2

UI-33.32 · [Read-only recovery_status probe](UI_33_BACKUP_MONITORING.md) checks the stored monitor and recovery outcomes alongside queue and error counts. External delivery and a missing-probe alarm remain host responsibilities.

## Local scope

The server generates one request ID for a request. The X-Request-ID header and DRF error body use that ID. Client headers, URLs and submitted fields do not supply the trace ID. The context resets even when a handler raises. The existing access channel logs writes and HTTP errors. HTTP response classes describe transport only. A redirect or a rendered form does not establish that an invoice posted.

For authorized investigations, use the protected server log. Find the request ID and then the stream and numeric row ID in smarthisab.operations.trace. Follow the same stream and row ID across worker processes, using the same environment and database generation. A restore can reuse identifiers. Worker status lines need no original request object. An actor ID on a job refers to the recorded operator or scheduler. It does not identify the person sending a webhook. Check the actual ledger or protected event row for the business action and its timestamp.

|Stream|Row identity and coverage|
|---|---|
|access|Tenant AccessEvent created through model save|
|platform|Subscription Event created through model save|
|integrations|Job enqueue, claim, review, pause and final lease-checked outcome|
|messages|Delivery scheduling, claim and guarded worker result|
|sandbox|SandboxAttempt state saves, including verification results|
|reminders|ExpiryNotice delivery saves|
|expenses|ExpenseDraft creation, independent of expense posting|

Only committed records are emitted. Rolled-back callbacks are discarded. Scope is model saves and explicit worker updates. Bulk updates, direct SQL, deduplicated requests that create no new row and processes killed before logging may have no trace. The log is best effort. It cannot replace the durable audit and accounting records. No new customer-visible log reader, permissions, secrets, database schema or provider integration.

## Operator procedure

1. Use an authorized platform superuser to inspect /platform/health/. Follow [the health runbook](UI_32_HEALTH.md) for protected cron scheduling. Keep stderr in an access-controlled destination outside the web root.
2. Run python manage.py job_health --record on the monitored installation. A queue needing review emits a WARNING with stream, attention and count. A zero count emits INFO and clear for that queue only. The existing nonzero exit on backlog remains. A plain job_health invocation does not record a sample.
3. Check missed heartbeats separately. An absent log does not mean the system recovered. Inspect uncertain messages and provider state before a retry. Never replay a payment based on a log entry.
4. Reproduce locally with python scripts/check_postgres.py --monitoring. The production handler test uses synthetic fields and captures subprocess stderr. No external notification is sent.

The health console shows up to 40 recent buckets in a 168-hour window. Hourly aggregates reuse 168 slots per kind when new observations arrive. Slots with no replacement may physically remain. HTTP error totals cover 24 hourly buckets. These windows do not delete audit records or host logs.

## Hosted acceptance outstanding

On an authorized host, verify restricted collection of both Passenger and cron stderr, a synthetic warning routed to the designated recipient, acknowledgement, recovery notification, failed and late cron detection, clock alignment and access review. Agree retention, rotation, protected storage and deletion evidence for host logs separately. Record actual results without copying raw logs or private identifiers into the repository. Local results do not certify external alerts or retention.

## Local result

UI-33-04 · 2026-12-25 · 08.2 local correlation and monitoring verified. PostgreSQL suite 83 passed in 221.26s. Separate production stderr check 1 passed in 1.54s. Django check clean and no migration drift. Coverage includes a signed simulated order leading to review, warning and clear counts, committed and rolled-back audit events, message success and uncertain delivery, private health access, slot reuse and a separate production logging subprocess. No hosted acceptance.
