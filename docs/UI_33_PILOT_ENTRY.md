# UI-33.34 · Pilot entry review

30 December 2026 · **HOLD** · Commercial release **NOT READY**. No approved staging host, independent signatures, customer enrollment or observed days supplied. No new deployment, migration or business transaction.

## সিদ্ধান্ত

এখন বাস্তব দোকানের তথ্য দেবেন না। প্রথমে আলাদা পরীক্ষার দোকানে নিরাপত্তা ও হিসাব যাচাই করুন। পরীক্ষার ফল, অনুমোদন ও দোকানের সম্মতিপত্র আলাদা সুরক্ষিত জায়গায় রাখুন। এই তালিকা পূরণ করলেই পাইলট শুরু করার অনুমতি পাওয়া যাবে না।

## Review order

The [tracker](PHASE_22_ISSUE_TRACKER.md) still records eight partial, four blocked and F08 resolved by scope. Seven P0 gates remain open. The following is a routing aid for the [entry checklist](pilot/ACCEPTANCE.md). Nineteen reference slots represent reviewer tasks, not additional findings. A single signed review may cover multiple rows.

|Review|Evidence to examine privately|
|---|---|
|F05 security first|Reproduce [export checks](UI_33_EXPORT_REVIEW.md) for authorized owner, revoked staff, foreign shop and restricted warehouse. Deny payment proof and internal notes. Check session expiry, optional privileged MFA risk, cache, printing and attachments. Record denied and permitted cases on the same build.|
|F07 and F09 finance|Recompute the [finance worksheet](UI_33_FINANCE_REVIEW.md) independently. Reconcile VAT, discounts, fees, returns, landed cost, journals, stock and dated balances before signing.|
|F01 operations and legal|Obtain host authorization first. Review HTTPS, private paths, jobs, mail, rollback, support contacts and [commercial evidence](UI_33_COMMERCIAL_VERIFICATION.md) including both languages, licenses and retention.|
|F02 finance|Match manual BDT settlement, rejection, replay, refund, renewal and expiry to approved statements. Verify disabled integrations. Keep statements private.|
|F03, F10 and F11 operations|After host approval, restore offsite data and media, measure recovery against agreed limits, test alerts, review API access and check capacity against agreed workload budgets. [Local evidence](UI_33_BACKUP_MONITORING.md) cannot certify host operation.|
|F13 and F14 QA|Exercise [device scenarios](UI_33_DEVICE_SESSION.md) on physical devices with prints, labels, both languages, novice usage, navigation and denied roles.|
|F08 and F12 product|Confirm order and invoice scope excludes delivery. Retain F08 disposition. Check payroll and manufacturing evidence with HR and finance before offering them.|
|F15 independent security, finance, operations and release|Confirm all applicable findings closed or signed exclusions enforced. No unresolved critical or high exposure. Verify reviewer independence, date, retests and exact candidate. This is an entry decision only.|
|STORE owner and release|Require the [store record](pilot/STORE_RECORD.md), consent, cutoff, fallback, approved fields, staff, contact, incident drill and separate written authorization per business.|

## Offline check

Copy [the blank CSV](pilot/ENTRY_TEMPLATE.csv) outside the repository to restricted storage. Use one environment, one store alias and one build per copy. Keep all rows. Use opaque 2–64 character identifiers with letters, digits, hyphen or underscore. No names, statements, keys or screenshots. Record the lowercase ZIP SHA-256, reviewer alias, ISO date and restricted evidence ID. Enter `reviewed` only for an accepted review with supporting evidence. Leave pending rows blank and mark failures `failed`. Reassess on any build or environment change.

```text
python scripts/check_commercial_package.py <archive.zip>
python scripts/check_pilot_entry.py <archive.zip> <private-register.csv>
```

Use a trusted candidate and compare the target and store manually against the authorization. The second command compares each reference to the archive bytes. Exit 1 means outstanding, 2 invalid input, 0 references present for manual assessment. Every result retains HOLD. The tool cannot authenticate a signature, verify reviewer independence, inspect private evidence, prove the deployed build or authorize entry. Never use exit 0 as deployment approval.

## Actual local run

Source c5dbdc5, archive SHA-256 `6b196a38547545e42f61e4e10096fef98aa01cb901b55f0dbd35a54bbf2bc765`. Package recheck matched 18 runtime pins, 17 applicable versions, four asset hashes and six notices. Blank template returned 1 with all 19 references pending. No private register was supplied. Two initial test substitutions mistakenly changed headers. Corrected the fixture and reran `python -m pytest -q tests/test_commercial_package.py tests/test_pilot_entry.py` in the configured QA environment. 23 passed in 0.43 s. File-only checks. Prior PostgreSQL evidence remains separate.

After explicit authorization use the [daily close](pilot/DAILY_CLOSE.md) and [incident procedure](pilot/INCIDENT_RESPONSE.md). Keep PT09 synthetic. Five consecutive reconciled days per store remain a proposed threshold requiring agreement. Zero days observed.
