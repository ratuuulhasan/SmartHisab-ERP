# UI-33.23 · Encrypted recovery drill · 28 December 2026

F03 and 39.3 remain open. This is an isolated local test of coordinated recovery. No customer database, existing keyring, hosted backup service, public endpoint or production health indicator was used.

## Reproduce

Use the project virtual environment, Git, PostgreSQL client and server tools on PATH, GnuPG and its matching gpgconf. The tested external executable was Git for Windows GnuPG 2.4.9. Nothing is bundled or added to runtime dependencies.

```powershell
$env:PATH = "C:\Program Files\PostgreSQL\19\bin;$env:PATH"
$env:GPG_BIN = "C:\Program Files\Git\usr\bin\gpg.exe"
.\.venv\Scripts\python.exe scripts/check_postgres.py --encrypted-recovery
```

On a POSIX development machine with those tools on PATH, run python scripts/check_postgres.py --encrypted-recovery. Only Windows was exercised here. The original --recovery option remains available for unencrypted fixture runs.

## Evidence contract

1. Generate a disposable test identity in a new recovery directory. Export only its public key into a separate backup directory. Use its fingerprint for encryption. No existing credentials are required.
2. Record the UTC cutoff before the synthetic snapshot. Package a custom PostgreSQL dump, pg_restore listing, media tar, fixture manifest, migration plan, revision and cutoff. Keep the encrypted archive digest separately in memory and check all seven component digests after decryption.
3. Add a file and sale after cutoff. Refuse incomplete ciphertext before decryption and ensure the backup identity alone cannot recover data. Reject unexpected bundle members, duplicates, missing names, traversal paths, links and existing extraction targets.
4. Compare the decrypted database catalog before creating the new restore database. Load only the decrypted dump, media and manifest. Match all table fingerprints, sequences, media and financial control totals. Check private access, duplicate checkout replay and new posting. The source remains untouched by restore.
5. The fixture is deliberately small. Keys and plaintext exist temporarily on the same machine. The in-memory register is not durable. Timing excludes acquiring a real key, offsite transfer, user downtime and traffic switching. No assertion about secure erasure, production RPO or RTO follows.

## হাতে যাচাই করার নিয়ম

- আসল ব্যবসার তথ্য দিয়ে এই পরীক্ষা চালাবেন না। পরীক্ষার চাবি অস্থায়ী।
- হোস্টিংয়ে কাজ শুরুর আগে অনুমোদন, ব্যাকআপের সময়, আলাদা জায়গায় রাখা চাবি এবং কত সময়ের তথ্য হারানো গ্রহণযোগ্য তা লিখে রাখুন।
- আলাদা সার্ভারে কপি ফিরিয়ে বিক্রি, মজুত, বাকি, ছবি ও ব্যবহারকারীর অনুমতি মিলিয়ে নিন। ব্যাকআপের পরের লেনদেন আলাদাভাবে হিসাব করুন।
- অমিল হলে চালু দোকানের ডেটা বদলাবেন না। আগের ভালো কপিটি রেখে দায়িত্বপ্রাপ্ত ব্যক্তিকে জানান।

## External acceptance

Use [the recovery runbook](RECOVERY.md) and a separately authorized staging host. Operations must prove encrypted offsite retrieval, independent key custody and register access, restricted storage, owner-approved retention, scheduled backup monitoring, failure notification, reconciliation of later writes and a reversible cutover. Record expected and actual recovery objectives, candidate revision, cutoff, incident times, exceptions and independent reviewer approval in a protected register. Do not publish secrets or real manifests.

## Observations

The initial Git for Windows key-home path was interpreted relative to the working directory. Converting it with the local MSYS cygpath fixed the isolated test. The first encrypted round trip passed 16 tests. After requiring explicit NO_SECKEY and empty stdout for the public-only negative test, the final encrypted run passed the same 16 tests in 28.81 s. No migration drift, Django check clear. No commercial readiness inferred.

|Final encrypted exercise|Result|
|---|---|
|Cutoff UTC|2026-12-27T19:21:57.308075Z|
|Archive|121655 bytes encrypted, seven component hashes matched|
|Synthetic backup duration|3.818 s|
|Cutoff age at simulated loss|5.096 s, including negative checks|
|Restore through database and file load|2.596 s|
|Restore through validation|8.824 s|
|Snapshot equality|129 tables, 120 sequences, two private files|
|Business checks|Five journal pairs, four image stores, owner access and tenant boundaries verified|
|BDT totals before and after|Sales 10, purchases 8, profit 6, stock 16, receivable 6, payable 8|
|Cutoff and replay|One later sale and file excluded. Original checkout replay returned its receipt. New posting succeeded.|

The production runbook has five Bash snippets. All parsed with bash -n without executing host actions. The local harness is the executed recovery path. No key, database dump, recovery file or encrypted artifact is committed.

The original --recovery drill also passed the same 16 tests in 22.43 s. Validation completed in 9.312 s. Runs overlap and do not establish a performance difference.
