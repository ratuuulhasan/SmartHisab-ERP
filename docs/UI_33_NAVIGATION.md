# UI-33.29 · Navigation and role checks

Started 29 December 2026 at 464135c, Asia/Dhaka. This is a local UI regression for F13 and F14. No live website edits, real account access or deployment.

## Coverage

- Public CMS. The two dynamic URL expressions in templates/website/base.html build the header and footer from published destinations. In an isolated test site, publish all 15 catalog destinations in both positions, in English and Bangla. Check link presence, language and successful GETs. Reject private operator destinations through the existing CMS validation tests. The exhaustive fixture tests routing, not the layout of an overloaded header.
- Signed-in panels. Load the owner, restricted cashier and platform operator home screens in both languages. Walk the rendered sidebar links and verify named anchors exist. Include a platform-only account without a shop, staff without billing ownership and denied operator access from shop accounts. The scope is the rendered fixture menus, not every possible grant combination.
- Forms and persistence. Include staff and assignment editing, contact changes, dues, purchase bill filters, inventory search, expiry and thresholds, cash and bank filters, public pages, CMS publishing, language controls and tenant/warehouse enforcement. Browser exercises include checkout and receipt reload, search, product entry, expense approval, support and billing.
- Keyboard. At the 960px breakpoint the old sync function hid a focused link or menu trigger without restoring focus. Keep focus on the visible menu button when collapsing and on the first available navigation control when expanding from the button. Leave focus outside the menu alone. Verify desktop → phone → Escape → desktop in Chrome.
- Inventory. The first static check detected stale event locations. Updated three line references in [UI_31_CONTROLS.csv](UI_31_CONTROLS.csv). A passing inventory matches source references, not a click test of all 1,587 candidates.

## Reproduce

Use the project virtual environment with PostgreSQL tools on PATH. Set CHROME_BIN to the local Chrome executable and use the existing Node browser harness. Run separately on a private development machine.

```text
python -m scripts.ui_inventory --check
python scripts/check_postgres.py --navigation-ui
python scripts/check_postgres.py --browser
```

## Local results

30 December 2026 · PostgreSQL navigation run passed 78 tests in 168.31 s. No Django check issues or migration drift. Eight new tests include six rendered panel walks and two public CMS cases. Remaining suites cover staff (4), language (8), public website (9), CMS (13), inventory (3), people (4), money (3), purchasing (3), tenants (15) and warehouse permissions (8).

|Actor and state|Positive evidence|Denial or boundary|
|---|---|---|
|Guest, published CMS|Header and footer destinations resolve for both languages, including pages not linked by default|No platform destination in allowed choices. CMS stale updates and rejected values covered by test_cms.py.|
|Business owner with active branch|All sidebar destinations returned 200 with the requested language and matching named anchors. Includes POS and subscription.|Platform URL returns 403. Subscription restrictions tested separately in test_staff_ui.py.|
|Cashier, only sell and warehouse view|POS link and sidebar targets available. User has one assigned and one restricted warehouse.|No team or subscription link. Direct billing denied and platform returns 403. Role change and warehouse revocation checked separately.|
|Operator without business membership|Platform sidebar destinations and section anchors available, including support.|No switch to a shop. Staff and owner sessions denied platform access.|
|Owner managing staff|Role and grant round trip, existing assignments retained.|A role called Admin cannot grant extra functionality. Revocation removes the corresponding route and action.|
|Shop contacts and money|Separate receivable and payable filters, contact edit validation, collection and cash/bank filters.|Invalid date range rejected. A settled collection target no longer opens. Partial branch scope and foreign routes checked separately.|

The initial concurrent browser run reached 69 checkpoints including the new focus test before the 240 s process timeout. A standalone run reached 73 with the same timeout. Neither is a complete pass. The local runner now accepts CHROME_SUITE_TIMEOUT in seconds. The default stays 240. Set `$env:CHROME_SUITE_TIMEOUT="420"` in PowerShell for the longer run. The browser interaction waits and assertions are unchanged.

The standalone rerun with CHROME_SUITE_TIMEOUT=420 completed all **75 Chrome checkpoints**, including public keyboard focus recovery, language and theme persistence, CMS publication, referral creation and follow-up. The post-browser database check confirmed a single receipt, two units worth BDT 1,600, cash BDT 1,200 and gross profit BDT 400. No attempts were added together.

## Remaining verification

The refreshed inventory spans 118 files, 148 routes, 121 models and 150 historical criteria. Static candidates include 470 anchors, 97 form tags and 324 template URL tags. These categories overlap. Both dynamic URL tags now have runtime coverage. The synthetic test publishes every configured destination, not every possible CMS layout.

F14 stays partial. Use the [control list](UI_31_CONTROLS.csv) as the source index. For each uncovered mutation record source, line, role and grants, branch and warehouse, entitlement, initial data, action, expected and actual response, effect on stored data and audit event, retest and evidence. Prioritize POS and correction forms, stale submissions, CSRF denial, maintenance controls, and destructive confirmations. No assertion of exhaustive combinations, all theme/language permutations, or complete translation.

F13 stays partial. Use the [device sheet](UI_33_DEVICE_CHECKS.md) and [first-owner exercise](UI_33_DEVICE_SESSION.md) for physical devices, consented observations and separate printer tests. Browser emulation alone cannot close those steps. No migration. On a future approved deployment publish updated static files including website.js and refresh caches. Prior staging archives predate this change.
