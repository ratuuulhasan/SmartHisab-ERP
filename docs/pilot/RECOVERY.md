# Backup and recovery guide

**For business owners.** সমস্যা হলে সময়, শেষ সঠিক নথির কোড ও অসম্পূর্ণ কাজের তালিকা নিরাপদে রাখুন। নতুন পেমেন্ট বা আমদানি থামিয়ে [জরুরি সহায়তা](SUPPORT.md) নিন। সাধারণ export দিয়ে সম্পূর্ণ ব্যবসা ফিরিয়ে আনা যায় না। নিজে পুরোনো ব্যাকআপ চালু করবেন না।

## Operations checklist

Use the [PostgreSQL recovery runbook](../RECOVERY.md) for commands. Restrict complete backups to authorized operators. A shared-database backup includes other businesses. Never deliver it to a customer, attach it to a ticket or place it in a web root.

1. **Before entry.** Agree the maximum acceptable age of recoverable data (RPO), maximum time to resume (RTO), backup frequency, retention, named key custodians, recovery operator and independent reviewer. If the schedule cannot meet those targets, do not start.
2. **Before import, cutover and upgrades.** Capture an approved consistent recovery point. Coordinate the maintenance window across affected businesses. Drain requests, pause scheduled writes and note UTC cutoff plus local time, build, migrations, last invoices, posting counts, cash, stock, receivables and payables. Encrypt the PostgreSQL archive and matching private files together. Maintain keys separately.
3. **Every close.** Verify successful completion, off-host copy, archive age, protected checksum and key availability. Record failures and the last usable backup. Preserve earlier good copies. A missing recovery point pauses imports, upgrades and expansion. Escalate any RPO breach.
4. **Before enrollment and after a recovery-related change.** Restore to a new, isolated database and matching private directory on an approved host. Block outbound payments, mail, messages, webhooks and cron. Verify checksums, migration state, permissions and tenant separation. Reconcile each business against its own cutoff records using the [daily controls](DAILY_CLOSE.md). Use synthetic data for training. Never copy customer archives onto developer workstations.
5. **After an incident.** Preserve the failed environment. Compare all post-cutoff documents, payment references and pending jobs against the authoritative record. Stop if any accepted payment or posting is uncertain. Require independent reconciliation and written cutover approval before replacing service. Re-enable schedules once and observe the next run. A single business correction must never rewind other businesses.

## Restricted drill record

Environment alias _____ · Recovery point code _____ · Build _____ · UTC cutoff _____ · Maximum data loss _____ · Maximum outage _____

Start/end _____ · Actual time to restore _____ · Recoverable gap _____ · Off-host checksum verified _____ · Private files and access tested _____ · Accounting, stock and outstanding payments matched _____ · Operator _____ · Reviewer _____ · Pass / hold _____

An archive listing alone does not establish recovery. The local regression exercises a synthetic database. Hosted encrypted database and media recovery remain open.
