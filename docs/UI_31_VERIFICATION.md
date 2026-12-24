# UI-31 · Feature verification · 24 December 2026

UI-32 note · Feature classifications below are historical. Live control and model inventories refreshed for receipt fields (1,463 control locations, 115 models, 142 routes including 29 API routes). See [purchase changes](UI_32_PURCHASES.md).

**Commercial release NOT READY. Pilot HOLD.** Baseline 8274388. This is a feature evidence update. It does not replace the independent access, financial, legal or hosting reviews.

[150 individual checks](UI_31_FEATURES.csv) · [Control locations](UI_31_CONTROLS.csv) · [Routes](UI_31_ROUTES.csv) · [Models](UI_31_MODELS.csv) · [Test outcomes](UI_31_TESTS.csv)

## Read the matrix

The original [Phase 15 assessment](FINAL_AUDIT_REPORT.md) defined three checks for each of 40 catalogue modules and ten public or portal areas. A check can cover multiple features. Historical findings are preserved in their own CSV column. The current scope column supersedes outdated descriptions, including the old ledger pagination defect.

| Scope | Verified locally | Partial | Missing | Unverified | Excluded |
|---|---:|---:|---:|---:|---:|
| Catalogue | 92 | 16 | 4 | 4 | 4 |
| Site and portal | 21 | 4 | 1 | 4 | 0 |
| All 150 | 113 | 20 | 5 | 8 | 4 |

W means the named local scenario has passing evidence. P means a subset or simulation only. M means no corresponding implementation was identified. U requires evidence outside this run. X is intentionally excluded under F08. A W for one workflow does not certify a whole module or every button, permission, language or deployment. No completion percentage is inferred.

| Area | Check 1 | Check 2 | Check 3 |
|---|---|---|---|
| 01 Platform dashboard | W | W | P |
| 02 Business administration | W | W | W |
| 03 Subscriptions | W | W | W |
| 04 Packages | W | W | W |
| 05 SaaS billing | W | W | P |
| 06 Support | W | W | P |
| 07 Platform settings | W | W | P |
| 08 Monitoring | W | P | M |
| 09 Business dashboard | W | W | P |
| 10 Locations | W | W | W |
| 11 Users | W | W | W |
| 12 Contacts | W | W | W |
| 13 Products | W | W | W |
| 14 Prices | W | W | W |
| 15 Labels | W | W | U |
| 16 Inventory | W | W | W |
| 17 Purchasing | W | W | M |
| 18 POS | W | W | W |
| 19 Sales | W | W | X |
| 20 Returns | W | W | W |
| 21 Transfers | W | W | W |
| 22 Adjustments | W | W | P |
| 23 Shifts | W | W | W |
| 24 Delivery | X | X | X |
| 25 Payment accounts | W | W | P |
| 26 Expenses and income | W | W | M |
| 27 Books | W | W | W |
| 28 Statements | W | W | W |
| 29 Tax | W | W | M |
| 30 CRM | W | W | P |
| 31 Loyalty | W | W | W |
| 32 Messaging | W | W | U |
| 33 WooCommerce | P | P | U |
| 34 Catalogue | W | W | P |
| 35 Employees | W | W | W |
| 36 Adapters | W | P | U |
| 37 Reports | W | W | W |
| 38 Settings | W | P | P |
| 39 Data operations | W | W | P |
| 40 Extensions | W | W | W |
| A Public site | W | W | W |
| B Publication | W | W | U |
| C Signup | W | W | U |
| D Setup | W | W | P |
| E Manual checkout | W | W | U |
| F Gateway | W | P | M |
| G Owner portal | W | W | W |
| H Acquisition | W | W | W |
| I Support and analytics | W | W | P |
| J Release | W | P | U |

## Local execution

Initial PostgreSQL run across 49 test files including Phase 22 acceptance: 333 passed and 2 failed in 615.28s. After fixes, all 48 targeted tests passed in 75.35s and again in 77.68s after preserving pagination. No second full run. Django checks, schema drift, fresh migration and pending migration checks passed.

The public language form echoed a referral parameter and retained the old lang override. It now builds the public return target from the path and relevant search, category and pagination filters. Tests cover referral omission, switching from Bangla and escaped search pagination. The manual receipt test supplied a temporary superuser flag to a later owner login. Reloading the stored role after the self-review denial fixed that fixture and the test now asserts HTTP 200 explicitly. Session invalidation remains unchanged.

Run `python scripts/check_postgres.py --feature-recheck` for the six affected suites. The new public regression adds one case. Do not sum overlapping runs. The local 8013 preview served the updated home without the synthetic referral value. Anonymous business and operator requests redirected to login and warehouse API access returned 403.

### Rendered navigation

The Phase 15 crawler uses test clients with synthetic identities. It visits local anchor destinations, resolves form actions and checks for hidden CSRF fields on POST forms. Counts include repeated layout controls and responses across roles. Redirects are responses, not evidence of reaching a destination. Mutation, denied access and persisted state need separate assertions.

| Session | HTTP 200 | Anchors | Menus | Buttons | Forms | Inputs | Selects |
| --- | --- | --- | --- | --- | --- | --- | --- |
| visitor | 31 | 555 | 63 | 105 | 43 | 99 | 4 |
| visitor-bn | 31 | 555 | 63 | 105 | 43 | 99 | 4 |
| operator | 195 | 3788 | 414 | 1943 | 876 | 1645 | 41 |
| owner | 533 | 10221 | 1362 | 3789 | 1761 | 2839 | 530 |

The static source snapshot includes 1,460 candidates, including 433 anchor tags, 126 button tags, 91 form tags, 72 nav tags and 22 form render helpers. JavaScript bindings and Django URL tags can refer to the same controls. Source matches are not clicks. All 99 distinct literal URL names occur in the resolver. Two CMS menu/footer destinations depend on data. Registration alone does not validate arguments. The 142 URL patterns include 29 API patterns. The model snapshot lists 115 application models and declared local fields. Neither data nor credentials were exported.

### Persistence and accounting

The six-sector simulation compares stored stock to movements, journals to expected account balances, and financial report values to fixture expectations. Local fixtures do not establish professional accounting approval.

| Sector | Journals | Pairs | Units | Stock value | Profit | Tax | Assets | Cash | Bank |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| shoe | 17 | 37 | 15.000000 | 75.00 | 22 | 5.80 | 187.80 | 38.80 | 64.00 |
| clothing | 17 | 36 | 15.000000 | 75.00 | 22 | 5.80 | 187.80 | 38.80 | 64.00 |
| super_shop | 19 | 41 | 16.000000 | 80.00 | 27 | 6.80 | 203.80 | 49.80 | 64.00 |
| cosmetics | 19 | 41 | 16.000000 | 80.00 | 27 | 6.80 | 203.80 | 49.80 | 64.00 |
| electronics | 21 | 46 | 15.000000 | 75.00 | 32 | 7.80 | 209.80 | 60.80 | 64.00 |
| wholesale | 17 | 36 | 15.000000 | 75.00 | 22 | 5.80 | 187.80 | 38.80 | 64.00 |

Other evidence includes both-end transfer authorization, sale unit contention, owner-approved pricing, independent cash variance review, expense and due reporting, dual-review payroll, one-warehouse production rollback and ledger pagination (25 + 6 distinct rows). Independent export review remains required even though the owner projection tests now cover transactions, private evidence exclusions and expiry.

## Decisions and gaps

- Purchase discounts and input tax capture, input VAT groups, standalone recurring expense approvals, native automatic bKash/Nagad adapters and a unified error/health console were not identified. Confirm scope before backend work.
- No real settlement, hosted notification delivery, physical label alignment or native device results were inferred. Courier delivery remains outside approved sales scope. Do not advertise mock adapters as live.
- [Remaining gates](REMAINING_WORK.md) include independent P22-08-R1A access/export review and recovery evidence. Follow [cashier observation](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Stage only with authorization.
- For F14, use each source location as a starting point. Exercise allowed, denied, stale, duplicate and invalid actions in disposable data. Compare before/after records and audit events. This run does not establish exhaustive control-level acceptance.

## Reproduce

With the project virtual environment and PostgreSQL tools, run `python scripts/check_postgres.py --feature-audit` on an isolated workstation. It creates a temporary loopback cluster, applies migrations, runs test modules plus the explicit acceptance file, and prints per-suite counts. Raw JUnit stays temporary. Use `python -m scripts.ui_inventory --check` for snapshots and named test references. Without --check that command refreshes only source, route and model CSV files. Reassess statuses manually after any change. [UI-30 browser results](UI_30_QUALITY_REVIEW.md) are historical evidence for unchanged paths only. No repeated Chrome run, provider requests or deployment.
