# UI-32.4 · Platform health

UI-33.4 · See [operational trace and queue alerts](UI_33_MONITORING.md) for the protected stderr and host acceptance procedure.

## Contract before implementation

Extend the protected platform UI only. Use the same four queue rules as job_health, aggregate monthly expense backlog separately, and preserve the existing read-only CLI behavior by default. Add a platform-only database record for bounded error counters, queue probe evidence and backup/restore status. Store only fixed event types, time buckets, counts and timestamps. Never store raw error messages, payloads, names, request identifiers, SQL or filesystem paths. Keep the sanitized stderr channel independent of this console. Alert inside the platform and via nonzero scheduled checks. No external messaging, live monitoring configuration, deployment or automated repair.

Acceptance covers private navigation, staff denial, non-caching, bilingual narrow screens, redaction, unknown and stale evidence, queue compatibility, failed outcomes, migrations and operational recovery. A reachable Django page does not prove host uptime, restore correctness or independent monitoring.

## Operator guide

Sign in as a platform superuser and open System health at /platform/health/. An alert on Overview links there when a check needs review or evidence is missing. Refresh reads current counts. No retries, payment requests, edits or downloads are triggered.

প্ল্যাটফর্ম অ্যাডমিন থেকে সিস্টেমের অবস্থা খুলুন। ‘তথ্য নেই’ মানে পরীক্ষার ফল পাওয়া যায়নি। ‘সময় যাচাই করুন’ দেখলে সর্বশেষ সময় ও Cron লগ দেখুন। পেমেন্ট বা বার্তা আবার পাঠানোর আগে আগেরটি পৌঁছেছে কি না মিলিয়ে নিন। ব্যাকআপের ফল ও তথ্য ফেরানোর মহড়া আলাদাভাবে যাচাই করুন।

- Responding means this authenticated Django request ran. PostgreSQL timing is a single SELECT 1 round trip. Neither proves continuous availability or host capacity.
- Jobs to review counts integration blocks and overdue work, failed/uncertain messages, reminders, sandbox payment review and active bill schedules due before today. Some overdue schedules may be ineligible under subscription rules. An owner reviewing a draft is not an error.
- The error total covers the current UTC hour and previous 23 buckets. The timeline shows up to 40 groups from 168 hours. HTTP counts are recorded 5xx responses from the Django boundary. Queue counts are the largest sampled backlog that hour, never a cumulative failure count. Unobserved failures, including outages before Django runs, cannot appear here.
- The error counter is best effort. A counter write failure keeps the existing sanitized stderr path and original HTTP response. No raw log viewer, machine identifiers or tenant rows are exposed. Configure external uptime, host, PostgreSQL and cron alerts independently.

## Hosting and recovery

Back up and run python manage.py migrate --plan, migrate and migrate --check before serving the new code. Collect static files and restart Passenger. Schedule python manage.py job_health --record every 10 minutes. A nonzero queue check still records its observation and requires review. This checks queue conditions, not each worker's liveness. Plain job_health remains read-only and preserves its four-key output.

The latest check is stale after 30 minutes. Report a completed and independently checked backup with python manage.py record_recovery backup success and a failed attempt with python manage.py record_recovery backup failure. Use restore instead of backup for an isolated restore drill, reporting its outcome to the monitored environment only after verification. Do not run a success command merely to clear an alert. These local operator commands record the observation time only. They do not create or validate an archive. Never submit paths, identifiers or secrets. Backup evidence expires after 26 hours and restore evidence after 90 days. Keep independent registers outside the backup being restored. Recheck all observations after a rollback.

Disable the new recording calls before reverting to the previous application version. Preserve the additive health table. Do not infer production readiness from a local test.

## Local verification

UI-32-04 · 2026-12-25 · 08.3 verified locally. python scripts/check_postgres.py --health passed 24 tests in 98.42s. No migration drift or Django check errors. python scripts/check_browser.py passed 61 Chrome checkpoints, including the private platform health and missing evidence workflow in English and Bangla (320, 390, 768 and 1366 px). UI inventory passed with 1504 controls, 144 routes and 118 models. No hosting, backup, external alert delivery, pilot or release approval.

The isolated PostgreSQL preview accepted subscriptions.0011_platform_health after the prior trading and accounting upgrades. No migrations pending. Home returned HTTP 200. Anonymous health access redirected to login. No success markers were created for live infrastructure.
