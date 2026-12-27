# UI-33.3 · Private media and ledger recovery · 39.3

UI-33.23 · 28 December 2026 · [Encrypted recovery](UI_33_ENCRYPTED_RECOVERY.md) verified on disposable PostgreSQL. The same 16 tests passed in encrypted and original recovery modes. F03 and 39.3 open pending offsite recovery and approval. Pilot HOLD, commercial release NOT READY.

## Run locally

With the project virtual environment active and compatible PostgreSQL tools on PATH, run the following from the repository root.

```powershell
python scripts/check_postgres.py --recovery
```

Use the same source checkout for the seed and restore. The runner creates a temporary loopback cluster, synthetic credentials and two local databases. It accepts no customer database, upload directory or archive as input. Keep it separate from operational backups. The temporary folder and its plaintext synthetic fixtures last only for the run. No migration, new package or production configuration change is required.

## What the drill proves

1. Create two businesses and post opening stock, a purchase order, its receipt and a partially paid sale through the existing services. Create private image records, a pending subscription payment and a draft website image. The payment is never approved.
2. With no concurrent writers, capture the cutoff and a manifest of every public-schema table and sequence. Hash sorted JSONB rows, including binary fields, and compare each sequence's value and called flag. Compare file contents by relative path so identical filenames in different folders remain distinct.
3. Dump PostgreSQL in custom format and archive a synthetic private directory separately. Check both archives and the manifest against in-memory SHA-256 digests before use. This detects local corruption. It does not authenticate an untrusted backup. Production requires the independent backup register and encrypted storage in [RECOVERY.md](RECOVERY.md).
4. Record one more cash sale and add a file after the cutoff. Keep the source intact. Time creation of a separate database, single-transaction restore and private archive extraction. Verify the manifest before sign-in, audit events or new writes on the copy.
5. Reopen JPEG product art, PNG ticket attachment, payment proof and CMS draft from PostgreSQL. The two additional filesystem probes exercise nested file recovery independently of these four binary models. Test owner login and authorized downloads, deny unrelated business access and restrict payment evidence to platform operators.
6. Retry the original POS key on the restored copy, reconcile financial results and post a fresh sale. This final write is a disposable test of operability. Production operators must reconcile post-cutoff activity by original references before resuming writes.

## Independent expectations at the cutoff

|Check|Expected|
|---|---|
|Opening|3 pairs at BDT 4, stock BDT 12|
|Purchase|2 pairs at BDT 4, supplier payable BDT 8|
|Sale|1 pair at BDT 10, cash BDT 4, customer due BDT 6|
|Stock|4 pairs worth BDT 16 after the sale, matched to movement totals|
|Profit|BDT 10 less BDT 4 cost equals BDT 6|
|Journal|Five exact debit and credit pairs, with BDT 38 on each side|
|Cutoff gap|One subsequent BDT 10 cash sale and one file absent from the snapshot|

## Limits and operator follow-up

Timing starts at the synthetic cutoff. Backup duration includes manifest construction, dump, file archive and hashing. Cutoff age ends at the simulated incident. Restore duration begins at the incident and includes digest verification, database creation, restore and extraction. Time through validation also covers Django startup, migration checks, manifest comparison, financial checks, authorization and posting. These are single-run observations on a tiny dataset. No contractual recovery objective is established.

A real staging drill still requires an authorized isolated host, representative data volume, independent encrypted off-host copies, key recovery, a private restore directory, disabled outbound effects, write and cron drain, migration and release identity checks, and a measured service cutover. Record actual gaps and reviewer sign-off. Never mark the production health page successful from this local exercise.

## Observed result

UI-33-03 · 2026-12-25 · 39.3 local drill passed. 127 tables, 118 sequences, two private files and four binary image stores reconciled. Backup 5.503 s, cutoff age 9.415 s, restore 7.812 s, through validation 24.652 s. Nine tests passed in 70.43s. Django checks clean, no migration drift. Cutoff 2026-12-25T16:40:26.597302Z. Custom dump 663709 bytes, media archive 20480 bytes. The exact expected financial values above matched. The restored key returned the same receipt. A fresh sale posted successfully. Changed, missing, additional and renamed file probes were rejected, as were table and sequence manifest differences. The first run also passed with 7.366 s restore and 25.336 s through validation.
