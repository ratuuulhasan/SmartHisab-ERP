# SmartHisab ERP · UI-09 · 2026-12-21

Base f633076. Only the premium shared design system is authorized. Business logic, routes, permissions and PostgreSQL schema remain unchanged.

- Implemented locally — grouped authorized destinations, responsive navigation, profile and language menus, announcement dialog, financial confirmation, dashboard skeleton, theme feedback and shared controls.
- Existing audit finished during implementation. PostgreSQL 280 passed in 277.83 s, migration drift absent, rollback and restore checks passed. Deployment warnings W005 and W021 remain. No repeat audit required.
- 86 HTML templates compiled, restricted navigation, foreign user rejection, anonymous guards, owner GETs in both languages and six error renders passed.
- Browser regression initially stopped at scripts/browser_smoke.mjs line 163. Restored the root CSS fallback #b51030 and preserved configurable branding. Next verify Chrome including narrow drawer, profile, Escape, notification and dark theme.

- Preview refreshed on the idle 127.0.0.1:8000 listener. Root 200, private panels redirected guests to login and warehouse API returned 403. Port 8001 had two connections and stayed untouched. Reviewed synthetic business home at 390 and 1366 px. Added a focused accounting modal cancellation test for the next browser run.

- Chrome synthetic preview passed 28 scenarios after the branding fix. All 20 content width assertions covered English and Bangla home, POS, report and operator at 320, 390, 768 and 1366 px. Inspected dark operator mobile. Last browser run includes the additional archive cancellation assertion.

## Final local result

UI-09 shared component work passed the final scripts/check_browser.py run with 29 Chrome PASS messages, including archive cancellation preserving selection, theme feedback and drawer focus. The browser width checks cover 20 combinations. Node syntax checks and Git whitespace checks passed. 83 Markdown files checked for local link targets. No migrations, release approval or deployment. UI-09A remains unverified for real operators, assistive technology, remaining secondary form translations and physical budget phones. No later feature phase started. Retain Phase 22 release holds.

## UI-10 · Business dashboard · 21 December 2026 · locally verified

Base 984ed2d. The owner chose persisted product and warehouse thresholds, a 30-day expiry horizon and quantity ranking net of returns. Add an empty trading.StockThreshold table with tenant-bound PostgreSQL keys, unique warehouse/product and nonnegative Decimal. Sum all variants per product per warehouse. No backfill or default warning limit. Active owner edits through locked, entitled, CSRF-protected service with audit event. Only full branch books readers see the private dashboard and secondary sections require their module grants. Recheck scope after snapshot. Existing posting and report contracts stay intact.

Acceptance requires real daily journal figures matching reports, safe comparisons including zero bases, real posted receipts and activity, bounded queries, custom dates, actual threshold persistence, expiry stock, returns, branch and tenant denial, bilingual narrow Chrome checks, migration and targeted PostgreSQL tests.

- UI-10 first isolated suite had 25 passes and one fixture failure. A second size reused the empty combination key. Assigned its own combination and preserved the database constraint. Dashboard now renders date controls, posted daily profit, actionable stock and expiry, invoice and activity lists. Rechecking the focused suite and Chrome.

- Corrected fixture. Targeted PostgreSQL run passed 26 tests in 64.41 s. Added positive customer and supplier control balances and cancellation tests. Applied only trading.0007_stock_threshold on the verified local demo. No migration drift or pending migrations, check clean. First Chrome run reached 18 successes then timed out on the populated chart while UI changes were underway. Integrated retest in progress.


UI-10 · Local verification on 21 December 2026. `python scripts/check_postgres.py --overview` passed 30 tests in 60.60 s, including cross-tenant, branch, cancellation, empty stock and prior-day comparison cases. `python scripts/check_browser.py` produced 30 Chrome PASS messages including bilingual dashboard, saved limits, chart and receipt navigation. Checks covered 320, 390, 768 and 1366 px. Django check, migration drift, pending migration and both JS syntax checks passed.

Updated accounting overview, navigation and thresholds, trading schema, dashboard templates and assets, PostgreSQL and Chrome coverage and related contracts. Refreshed only 127.0.0.1:8000. Anonymous app and platform requests land at login and the warehouse API returns 403. No deployment. Physical phones, real operator acceptance and target workload remain open. Stop before UI-11.
