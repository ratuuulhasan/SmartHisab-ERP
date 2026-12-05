# Verification strategy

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
