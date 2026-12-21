# Verification strategy

## P22-08-R1 regression coverage

Run `python scripts/check_postgres.py --release-gates` explicitly. The release suite separately collects tests/phase22_acceptance.py. It checks denied owner proof views, exported bytes, verified approval notes, pending and rejected messages, tenant selection and audited operator proof access. Lowering the spooling threshold in the test fixture exercises FileResponse without changing production limits. The historical 69/2 result predates ccf6fcc.

## P22-10

[Simulation and entry assessment](PHASE_22_10_PILOT.md) specifies the four local commands and evidence boundaries. Never perform negative tests on customer accounts.

## P22-09 staging verification

See the [local staging rehearsal](PHASE_22_9_STAGING.md) for reproducible packaging, runtime checks, negative configuration checks and limits. Use `python scripts/rehearse_staging.py` locally with PostgreSQL utilities and OpenSSL. The rehearsal uses a temporary private cluster. The host-side check `python -m scripts.check_staging --help` describes the required expected values and document root. A successful run cannot approve commercial use or clear failing acceptance gates.

## P22-08 acceptance boundary

Run `python scripts/check_postgres.py --release-gates` in addition to the normal PostgreSQL audit and Chrome checks. This command explicitly collects tests/phase22_acceptance.py with the existing focused suites. A nonzero result blocks acceptance. The four cases cover normalized proof, approval notes and expired owner ticket export with both policy values. Do not combine overlapping suite counts. See [22.8 results](PHASE_22_FINAL_REPORT.md).

## Phase 22.7

Use `python scripts/check_postgres.py --regression` to run the five targeted tests on a disposable database. The race tests check separate PostgreSQL backend PIDs and the financial effect of the winning transaction. Run `python scripts/check_postgres.py --accounting` separately for the reversible guard migration. See [regression report](PHASE_22_7_REGRESSION.md) for comprehensive commands and results.

## P22-06 checks

Run `python scripts/check_postgres.py --release-gates` for focused checks, `python scripts/check_postgres.py --audit --rollback` for the broader isolated run and `python scripts/check_browser.py` with CHROME_BIN configured. See [Phase 22.6 evidence](PHASE_22_6_EVIDENCE.md) for scope and results. The browser runner allows 240 seconds overall after a loaded run timed out at 90 seconds.

P22-03 · Run `python scripts/check_postgres.py --mfa` for MFA, identity and API contract tests. The isolated launcher supplies a private random test key. Direct pytest runs also need MFA_MASTER_KEY. Chrome now exercises operator enrollment. See [MFA](MFA.md).

P22-02 · Run `python scripts/check_postgres.py --warehouse` on a configured development machine. The full audit also tests upgrade inheritance. See [warehouse checks](WAREHOUSE_ACCESS.md).

P21-01 · [Final local verification](COMMERCIAL_RELEASE_REPORT.md) covers PostgreSQL, deployment, migration, restore, Chrome and dependency checks. Preserve the distinction between synthetic acceptance and real customer operation.

P20-01 · See [pilot cases PT01–PT09](PILOT_TEST_PLAN.md) and [daily reconciliation](pilot/DAILY_CLOSE.md). A synthetic regression, browser run or historical simulation cannot count as customer acceptance.

P18-01 · Run the isolated benchmark separately with python scripts/check_postgres.py --performance. It is opt-in and has no remote target. tests/test_phase18.py runs in the standard suite. See [load methodology](PERFORMANCE_REPORT.md).

P17-01 runs one integrated six-tenant test with python scripts/check_postgres.py --simulation. The normal full suite includes it. See [acceptance evidence](BUSINESS_SIMULATION_REPORT.md) for scenario inputs, browser screenshots and independent ledger assertions.

P14-10 · Run python scripts/check_postgres.py --audit --rollback and python scripts/check_browser.py with CHROME_BIN set. tests/test_phase14_release.py checks every default sitemap URL, Bengali CMS post publication and withdrawal, indexing exclusions, CSRF, operator restrictions and production member trial denial. tests/test_signup.py exercises verified provisioning and tests/test_engagement.py forces a changed signing clock on retry. The restored PostgreSQL drill runs eight commands including sandbox reconciliation without live credentials. Repeat scheduling and mail delivery on an authorized host.

P14-09 · tests/test_support_analytics.py checks normalized and rejected uploads, scoped downloads, closed replies, queue access, published-only search, current terms, prepayment, setup fees, refund idempotency, concurrent limits and churn. scripts/browser_smoke.mjs verifies bilingual 360 px help, keyboard submission, ticket replies and platform cash.

For platform sales in Chrome, follow a visitor inquiry from the mobile demo to the operator dashboard, generate a referral link and save a qualified follow-up. K-037 records the separate time-dependent merchant CRM retry finding.

P14-08 · tests/test_acquisition.py covers two browser sessions, tampering, replay, demo expiry and cleanup, rate limits, maintenance, operator guards, follow-up conflicts, attribution consent and verified conversion deduplication. Chrome exercises the mobile demo, sale, reset and guided inquiry.

P14-07 · tests/test_subscription_portal.py covers owner scope, scheduled changes, limits, retained records, billing snapshots, cancellation, default and selected reminder windows, email suppression, failure and concurrent notice creation. Chrome checks current trial details, reminder settings and renewal options.

P14-06 · tests/test_subscription_sandbox.py exercises mocked provider responses, signed IPN and relay, replay, mismatches, scope, retries, duplicate settlement identifiers, concurrent initiation and no paid activation. External provider acceptance is a separate gate.

P14-05 · tests/test_manual_checkout.py exercises first fees, coupon rounding, invalid evidence, method controls, active tenant scope, private operator access, repeated approvals and duplicate-image rollback. Existing subscription race tests exercise concurrent verification. Chrome submits a bank reference and switches to a separate operator for approval.

P14-04 · tests/test_onboarding.py covers new and existing businesses, stale and concurrent saves, scope, cancellation, location limits, tax precedence and skipped tasks. The Chrome suite exercises mobile onboarding from signup, pause and resume, reuse, optional skips and Bangla review. See HANDOVER.md for commands.

P14-03 includes tests/test_signup.py for operator and public boundaries, confirmed email, optional SMS, activation retries, stale consent, revoked offers, expiry cleanup, throttling, CSRF, rollback and concurrent completion via independent PostgreSQL connections. Chrome uses synthetic terms, a trial offer and a temporary mailbox in the disposable fixture. Never approve a customer-facing package or legal terms to run these tests.

P14-02 adds tests/test_cms.py for operator revocation, CSRF, stale versions, blog dependencies, unpublished articles, escaping, restricted links, branding, consent, localization and image privacy. scripts/check_browser.py creates a disposable platform operator so browser_smoke.mjs can compare anonymous visibility before and after publication. Run the PostgreSQL audit and browser commands below. For manual checks use the [operator guide](WEBSITE_CMS.md). Do not publish test data to customer-facing sites.

The P14-01 follow-up checks 25 public routes in English and Bangla, all six industry link sets, HTMX and direct navigation, tenant selection preservation, denied cross-business catalogue access and trial availability. Chrome switches languages from a mobile feature guide. The initial run had 131 passes and one test failure from comparing an unescaped ampersand to HTML. The corrected assertion checks the escaped h1. Keep Django autoescaping enabled.

P14-01 tests render all public routes in both languages, reject unsafe methods, check trial visibility, escaped brand content, sign-in redirects and operator separation. Chrome tests check 360 px navigation, Escape, HTMX industry detail and 1366 px desktop width. The first run restored the browser default viewport, which remained below the breakpoint. The explicit desktop width fixed the test and all 12 workflows passed. A localhost desktop screenshot was also reviewed.

For 1.0.0-rc.1 use `python scripts/check_postgres.py --audit --rollback` in a Git checkout with Phase 12 commit 8277921 available. The runner extracts that revision into its temporary workspace, checks its migration graph and reads a restored invoice and stock balance. It also invokes four bounded job commands, imports Passenger, checks rejected configurations and HTTPS redirects, and collects static files under a temporary root. For a source ZIP without Git history omit --rollback. Chrome acceptance runs separately. Use a real staging environment to exercise host TLS and service processes.

Run `python scripts/check_postgres.py --audit` with PostgreSQL command-line tools on PATH. The runner exercises the populated upgrade, creates a custom-format dump inside the disposable fixture directory, restores into a second database and checks inventory and reporting totals. It profiles 400 tenant-filtered barcode reads over four connections after adding 5,000 variants, prints the query plan, runs Django deployment checks with temporary placeholder settings and executes the regression suite. Run `python scripts/check_browser.py` separately with CHROME_BIN configured. The browser runner also uses isolated PostgreSQL.

Phase 11 checks expiry-driven stock selection, failed sale rollback, return eligibility, transfer and reversal identity history, IMEI validation, warranty eligibility, service transitions, kitchen modifiers, invoice reconciliation and branch/plan restrictions. Independent PostgreSQL connections compete to sell the same serial while another serial is still physically available. An upgrade must preserve historical valuations and leave specialized settings disabled.

Phase 09 uses two independent PostgreSQL connections to claim a single gift balance and checks one success. Reconcile promotion-adjusted sales, earned points and commission offsets after partial returns, including a subsequent commission-rate change. Verify stale consent edits, withdrawn access, stale queued notifications, retries with unchanged idempotency keys and ambiguous provider responses. The public catalogue must hide private fields, unpublished items and prices when disabled. Chrome opens the QR-linked public projection anonymously. The migration fixture requires earlier postings to retain their original totals without retroactive benefits or deliveries.

Phase 08 compares the dashboard to posted sales and purchase returns, closing stock and recognized profit. Test permission revocation, direct export URLs, expired read/export policy combinations, off-branch filters, inert spreadsheet cells, a complete export from page two, and atomic revalidation of an import that became stale. Chrome verifies both live chart series, the localized page language and the accessible table on a narrow viewport. The PostgreSQL runner compares historical dashboard totals to a pre-accounting fixture after migration.

Phase 07 uses dated balances with known results, customer and supplier allocations, a sale return and purchase return, and independent inventory and open-item rollups. Exercise a period lock racing a posting on separate PostgreSQL connections, duplicate journal and statement commands, archive/reversal handling, immutable calendars, branch consolidation, bank statement rollback and book entitlement checks. The upgrade runner derives balances from historical financial records. Chrome creates a chart account and posts a 7.25 BDT expense, then checks profit and loss.

Phase 06 verifies the upgrade from a sealed Phase 05 sale, including zero historical credit tender and preservation of original cost. Run the full PostgreSQL runner to test duplicate command replay, competing returns, receipt versus recall, approval separation, count cutoffs and rollback of an entire exchange. Rebuild warehouse balances from signed movements and compare aggregate carrying value with the Stock control account. Trace Return clearing and Stock in transit to settlement or receipt. The Chrome smoke workflow loads all eligible quantities, submits a return, changes user and posts an approved bank credit note.

POS verification runs tests/test_pos.py on PostgreSQL. Race duplicate commands and independent cashiers selling the same final stock, inspect movement and debit/credit pairs, inject an outbox failure and assert complete rollback. Verify change, inclusive/exclusive tax, discounts, credit capacity, collections, draft revisions and closed shifts. The upgrade fixture verifies Phase 04 inventory and journals after POS migrations. Chrome covers barcode entry, hold/resume, split tender, counted close and PDF output at each supported width.

Phase 04 acceptance uses two independent PostgreSQL connections synchronized at a barrier. Verify duplicate delivery, competing receipts for the remaining order quantity, simultaneous receipts into one balance, final payable allocation and shared contact credit. Inject failures at movement, journal, audit and posting event insertion and require rollback. Rebuild stock quantity/value from movements, verify journal accounts, and follow a partial receipt and payment through Chrome to the remaining due. The upgrade fixture seeds a Phase 03 SKU with a leading-zero barcode before trading migrations.

For catalogue acceptance, run tests/test_catalogue.py on PostgreSQL and run scripts/check_postgres.py for database constraints and independent-connection duplicate SKU creation. For print verification install the scripts/package-lock.json dependencies with `npm ci --prefix scripts --ignore-scripts` on Node 24+, set CHROME_BIN and run scripts/check_browser.py. It creates a product, decodes print-layout images and invokes Chrome PDF generation in a disposable workspace.
## Phase 02 execution
The PostgreSQL runner first migrates to Phase 01, creates active and suspended fixture businesses and upgrades them. It verifies account backfill and retained records, then executes the suite on a fresh test database. Two independent connections race the last branch slot and payment approval. Other checks cover entitlement denial, expiry without cron, grace boundaries, renewal replay, historical pricing, immutable settlement, CSRF-protected form workflows, support expiry, ownership, storage/usage limits and coupon calculations. The optional Chrome smoke creates an actual renewal invoice.

## Phase 01 execution
Run pytest from the repository root with requirements-dev.txt installed. Development requires PostgreSQL connection variables. scripts/check_postgres.py verifies clean migrations, migration drift and the same suite against a private PostgreSQL cluster with a separate application role. scripts/check_browser.py uses Chrome over its local debugging pipe, an ephemeral HTTP server and isolated data to exercise sign-in and tenant switching. Commands and prerequisites are in [HANDOVER.md](HANDOVER.md).

Use pytest and Django TestCase for deterministic services/forms/selectors, TransactionTestCase or pytest transaction-enabled tests with independent PostgreSQL connections for commit/lock behavior. The browser harness also starts a separate PostgreSQL cluster. Use isolated databases, deterministic fixtures, clock injection and explicit barriers in race tests. Report engine/version, command, collected/passed/failed/skipped counts and migration state.

|Workflow|Required evidence|
|---|---|
|Identity and scope|Reset, login, switch, revocation, two businesses with same SKU, restricted branches and forged related IDs across browser/API/admin/media/jobs.|
|Subscriptions|Trials, date boundaries, duplicate renewal, downgrade, concurrent last seat, suspension and post-expiry exports.|
|Catalogue and inventory|Variants, conversion, rounding residual, weighted cost, stock rebuild, batch/serial trace and concurrent last unit.|
|Buying and selling|Posted purchase and sale journals, forced rollback at each write boundary, duplicate keys, split/partial payments, cash change, credit limit and dues.|
|Corrections|Partial and excessive returns under race, original cost/tax, exchange, transfer in transit, damage and count adjustment.|
|Accounting|Balance per journal, reversals across periods, locked periods, AR/AP control totals, cash flow and as-of reports.|
|Files and jobs|Dry-run import, duplicate rows, malformed data, formula-safe exports, tenant download revocation and lease expiry.|
|Adapters|Signature, event replay, timeout after remote success, mapping conflict, provider sandbox and redacted logs.|
|Browser|Keyboard POS, scan, retry after timeout, mobile, Bangla receipt, branch switching, accessibility and print preview.|
|Operations|Migrate empty and prior release PostgreSQL database, deploy checks, measured queries, independent backup restore and ledger reconciliation.|

Phase 00 verifies documentation, local tools, virtual environment and Git state. Record these independently of future Django test runs.
