# Shop experience implementation log

[UI-31 feature verification](UI_31_VERIFICATION.md) · Completed local evidence mapping for 40 modules and ten public/portal areas. P22-08-R1A independent export and access review is pending. UI-29 physical cashier testing also remains open. No pilot or release approval.

UI-30 · Local quality review. Added 33 page titles, bilingual task search hints, keyboard selection, explicit action labels and scoped messaging translations. PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. Read [UI-30 review](UI_30_QUALITY_REVIEW.md). Continue the pending [UI-29 cashier test](UI_29_CASHIER_TEST.md) when an authorized device and operator are available. Commercial release NOT READY.

UI-29 · In progress. Touch and pen product selection no longer forces POS search focus. Keyboard barcode entry still prepares the next scan. Chrome 55 checkpoints passed, including simulated 390×844 tile selection and quantity changes (25 → 50 → 25), partial payment and remaining stock, plus barcode text and Enter. PostgreSQL --variant-ui 31 passed in 99.35s. No migration. Continue UI-29 with an authorized device and operator, record anonymized observations and retest defects. Loopback preview 8011 serves the updated POS script. Run scripts/check_browser.py and scripts/check_postgres.py --variant-ui via the venv.

UI-28 · Mobile and tablet layout. Drawer through 1100px, reachable close button and compact low-height header. POS uses counter width for layout and keeps Products, Cart and Payment links below the bar. Return fieldsets, keyboard scrolling for import, industry and CMS tables, and touch sizing improved. No business rules, database or permission changes. PostgreSQL 31 passed in 91.07s, Chrome 53 checkpoints passed including drawer focus and visible POS anchors. POS sizes 320×568, 740×360, 768×1024, 1024×768 and 1280×720. Startup, migration and 107 template checks passed. Local http://127.0.0.1:8011/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --variant-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-29 physical device and cashier usability checks await approval.

UI-27 · Secondary forms and shop language. 23 templates cover returns, exchanges, stock counts, shift differences, industry operations, money, password reset, support, offers, sales leads and website editing. Fixed text and selected validation messages use the current interface language. Browser options retain original codes. No migration, accounting, permission or URL changes. PostgreSQL 57 passed in 134.00s, Chrome 51 checkpoints passed including bilingual return submission, startup and migration checks clear, 107 templates compiled. Local http://127.0.0.1:8010/app/ and /platform/. Run .venv/Scripts/python.exe scripts/check_postgres.py --language-ui and .venv/Scripts/python.exe scripts/check_browser.py with Chrome. Next proposed UI-28 mobile and tablet usability review awaits authorization.

- UI-25 · Cashier and shared header. Preserve the 40-result lookup, server-calculated pricing, credit limits, checkout keys, journal posting and warehouse grants. Share branding via published references only. Retain physical device and operator acceptance separately.

- UI-22 retained Django NameForm and server scope checks. Verified search composition, empty results, localized setup and live chart palette changes. See TESTING_CHECKLIST.md.

Keep established URLs, session guards and form payloads. Proceed only with a passing startup, template compile and scoped GET check per stage. Use disposable PostgreSQL and Chrome for broader acceptance. Review narrow layouts and keyboard paths, record outstanding checks.

0. Inventory, contracts and baseline. New UI_UX_AUDIT, FEATURE_MATRIX, NAVIGATION_MAP, TESTING_CHECKLIST and this plan. Clean main 0aa0eb8. 77 release gates passed in 107.47s. Prior identical runtime tree from ccf6fcc had 280 rollback tests and 25 Chrome checks. Fresh Django check, 77 HTML compiles, guest guards and owner workspace, products, trade, POS and dashboard GETs in both languages passed.
1. Shared tokens, adaptive shell and scoped navigation.
2. Authentication, decision dashboard and task help.
3. Touch sale, stock, purchasing and people.
4. Financial vocabulary, grouped actions, risk confirmations.
5. Operator overview and staff boundaries.
6. Existing setup and industry paths.
7. Billing and service discovery.
8. Accessibility, language, error recovery, print and integrated regression.

## Stage evidence, 21 December

Each numbered pass ran Django check, loader compilation, guest guards and both language owner probes on local PostgreSQL with SET TRANSACTION READ ONLY. No issue reported by these probes. They test startup and scope, not every UI interaction. Cross-tenant, posting and browser flows are integrated passes documented in TESTING_CHECKLIST.

|Pass|Affected files (paths under templates unless noted)|Compiled HTML|Design review and open points|
|---|---|---:|---|
|1|base, workspace, shop_brand, shop_icons, shop_guide, subscriptions/operator, trading/workspace, static/app.css, preferences.js, shell.js and apps/accounting/templatetags/shop_nav.py|80|Shared responsive rail, search, branch, identity and theme. Reuse existing resolved tenant and policy. No extra tenant resolution for anonymous pages.|
|2|registration/login, register, password_reset_form, signup/form, workspace, shop_dashboard, base, static/password.js, overview.js, website.css and app.css|81|Split entry and actual scoped dashboard via API. Chart and KPI periods deliberately independent.|
|3|pos/station, catalogue/list, corrections/index, trading/workspace, static/pos.css, app.css and shell.js|81|Touch controls, tour, page-local table tools, narrow stock grid, existing checkout.|
|4|accounting/books, explain, form, shop_nav.py, static/shell.js and app.css|82|Disclosure for advanced operations, plain labels and examples. Browser confirmation supplements original server validation.|
|5|subscriptions/operator and platform, static/app.css|82|Separate operator colours and destinations, business status, receipts by currency. Owner and staff follow grants.|
|6|onboarding/wizard and help, static/app.css|82|Preserve optional skips, revisit and industry defaults. Never put a sample sale in real books.|
|7|subscriptions/account, shop_guide and static/app.css|82|Plan, invoices, support and permitted action glossary. New competitive services deferred.|
|8|Error templates, registration/reset views, commerce language, shop_dashboard, trading/post, static styles and scripts, continuity records|See testing log|Review narrow header, posted balances, localization and transfer to operator.|

## Deferred contracts

- Cross-module search needs a paginated server selector per entity, audited branch and warehouse filters, entitlement checks on each result and tests for revoked grants. No schema change expected unless search indexes are approved.
- UI-10 implemented owner-set limits per product and warehouse across variants, with no backfill. The overview ranks five items by quantity after returns and lists recent postings. See [verification](../PROGRESS.md). Search, thumbnails and payment changes remain separate.
- UI-21 retains selected-owner checks, locked payment verification and existing export policy. Test plan changes, invoice actions, status across filters, private support, bilingual forms, receipt gating and responsive behavior.
- UI-20 keeps the 12-step owner setup service. Check step version, saved branch, resume counts, preview entitlements, restricted plans, industry guidance, repeated submissions and first-sale review.
- UI-19 presents authorized tasks and role controls using the existing context, form choices and management service. Verify current assignments, limited plans, role revocation, inaccessible branches and warehouse scope.
- UI-18 reuses the operator guard, policy, support, billing and analytics services. Fetch owners and the latest started term for each paginated business without per-row queries. Check MFA, operator-only controls, payment decisions, ticket limits, localization and mobile navigation.
- UI-17 reuses report snapshots and permission-filtered choices. Verify date shortcuts, scope propagation, totals, scrolling, help and exports without changing posting or export formats.
- UI-16 adds current money balances and journal history inside the existing accounting snapshot. Reuse the validated action forms and bank matching service. See [progress](../PROGRESS.md).
- UI-15 adds a contact directory and ledger filters through existing trade and POS routes. Add no new payment endpoint or grant. Verify credit limits, allocation, duplicate collection and warehouse restrictions. See [progress](../PROGRESS.md).
- UI-14 uses the existing catalogue, private images and label renderer with the branch stock workspace. Selectors paginate variants, product limits and expiry separately. No posting changes. See [progress](../PROGRESS.md).
- UI-13 adds purchase history to the existing trade workspace with scoped source selection, partial receiving and supplier bill settlement. See [progress](../PROGRESS.md).
- UI-12 adds a paginated read-only sales view within POS. Reuse the station scope, render original snapshot and current dues separately and leave settlement and posting services unchanged. See [progress](../PROGRESS.md).
- UI-11 continues the supplied Phase 4 sales experience with the POS station, language labels, help, CSS, JS and Chrome exercises. Preserve original tender fields and request bodies. Next proposed work is the sales list and receipt navigation.
- UI-26 adds a private authorized derivative and an optional item response field. Additional mobile tenders need account mapping, clearing, reconciliation and provider verification before settlement. No changes to tender storage.
- A new logo step, industry defaults or practice sale needs new protected settings or an isolated demo handoff. Preserve progress and migration compatibility. Offline sales, AI, voice and supplier suggestions remain separate reviews for privacy, conflict resolution and replay safety.

Final stage 8 also touched scripts/browser_smoke.mjs, static/pos.js, static/pos.css, static/overview.js, static/shell.js, static/app.css, templates/base.html, shop_dashboard, workspace, 403/404/500, registration/password_reset_{confirm,complete,done}, subscriptions/{platform,account}, catalogue/{detail,form,list}, trading/{post,ledger,workspace}, pos/station and accounting/books. No app settings or dependency change. See [final results](TESTING_CHECKLIST.md).

### UI-26 · Read-only additions before implementation
Use existing ProductImage JPEG storage and approved Pillow for a small private derivation on the authenticated catalogue-image route. Preserve the full image without the thumbnail parameter. No image or stock models, migrations, jobs or account changes. Require POS scope plus catalogue/product.view for image URLs. Use trade.view and purchasing read with ctx.locations() for on-hand balances as on the inventory page. Bind POS to the caller's open shift. Scope product detail to the current branch with optional warehouse selection. Display simple and variable stock only. Exclude services, kits, unassigned warehouses and cost values. Keep selection by variant ID, never by label or browser stock. Test sparse combinations, restricted staff, foreign URL lookup, cross-branch and image isolation, plus responsive cashier checkout.
