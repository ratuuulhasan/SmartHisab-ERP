# Warehouse access · Phase 22.2

## Owner instructions

1. Sign in at /app/ and open the correct business. In Business access choose Members → Edit access, or Assign or update member access for a registered user.
2. Select a role, active status and the branches the member needs. Select individual warehouses from the branch / warehouse list. Save. Selecting a warehouse outside those branches rejects the entire update. Leaving the warehouse selection empty removes all warehouse rights when warehouse assignment is enabled.
3. Test with the staff account. In the selected branch check warehouse names, stock cards, register choices, invoices and inventory exports. Try a different warehouse and confirm access is refused. Role and plan restrictions still apply.
4. Check staff after creating any new warehouse. The creator receives no automatic warehouse assignment unless they own the business. Only the owner can manage the member assignments. The owner retains all locations within their own business.

Before planned withdrawal, close outstanding cashier shifts and arrange another authorized transfer operator. Emergency removal takes effect on the next request. A revoked cashier cannot close their former shift. If required, the owner can temporarily restore the assignment for supervised reconciliation. Do not change posted records.

## Enforcement matrix

|Surface|Decision|
|---|---|
|Workspace, warehouse API and edit|Check membership, current business, branch, operation grant and subscription. Staff also need the warehouse assignment.|
|Catalogue, prices and item imports|Shared product definitions keep their existing tenant and role rules. These workflows do not grant stock access. Stock lookup and posting use assigned locations.|
|Purchasing, payments and reversals|Scope direct warehouses and linked source documents. Recheck before returning successful replays.|
|POS and cash management|Registers, shifts, variances, saved invoice history, receipts, printing, checkout and collections follow assigned locations. Uninvoiced carts stay personal and branch scoped. Revocation blocks printing and checkout replay.|
|Returns, exchange, adjustment and count|Validate original invoice or receipt, location, count token and relevant till. Limit history and approval requests to authorized staff.|
|Transfers|Require both assignments for the request, transitions, replay and in-transit list. The active branch must match the operation side. The creator still cannot approve their own request. Each warehouse retains its own stock movement history.|
|Industry and CRM|Restrict identifier history, expiry rows, sale-linked service cases, invoiced kitchen tickets and document-linked benefit rows. Customer identities and credit policies retain their original business scope.|
|Reports|Inventory and dashboard follow the selected branch and assigned warehouses, including HTML, API and downloads. Branch-only entries remain in scope. Treat scoped totals as operational summaries. Complete financial statements and accounting operations require all locations in that branch. Only owners can consolidate across branches.|
|Integrations|Mixed mappings, stock feeds and worker execution require full branch access to avoid publishing incomplete quantities. Execution re-resolves the actor. A queued publication can become blocked after revocation. Messaging service permissions remain separate.|
|Owner export|The workspace JSON includes warehouse assignments. This is configuration data and does not close F03 portability or restore requirements.|

## Migration and recovery

PostgreSQL migration tenants.0005_warehouse_access adds one WarehouseAccess per existing BranchAccess and warehouse matching both business and branch at migration time. This includes inactive assignments, which remain unusable while inactive. Review them before reactivation. No perpetual branch wildcard exists. Composite foreign keys bind the assignment and warehouse to the same tenant and branch. The unique pair prevents duplicates. Removing a branch assignment cascades to its location grants through Django.

For a future authorized upgrade, pause writes and scheduled jobs, retain a protected database and matching private media backup, review the migration plan and compare the expected join cardinality against the new rows immediately after migration. Rehearse on a representative copy first because the constraints and backfill can lock tables. Check the owner, a pre-existing staff account and a newly assigned staff member. Verify assignment changes before admitting users.

Older builds ignore warehouse restrictions. Keep staff access and jobs disabled if rolling back. Do not drop the grant table or automatically rerun the initial backfill after owners have narrowed access. Prefer a compatible forward repair. Follow the [recovery guide](RECOVERY.md) if restoring a matched backup and reconcile any later postings and access changes before resuming.

## Repeatable checks

Use a configured environment with PostgreSQL and Chrome. Each script uses its own temporary database.

```powershell
.\.venv\Scripts\python.exe scripts/check_postgres.py --warehouse
.\.venv\Scripts\python.exe scripts/check_postgres.py --audit --rollback
.\.venv\Scripts\python.exe scripts/check_browser.py
```

Use [the handover](HANDOVER.md) for recorded results. The historical rollback probe checks data readability only. It cannot certify safe authorization under an older build.
