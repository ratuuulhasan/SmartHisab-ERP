# SmartHisab ERP 1.0.0-rc.3 release notes

14 December 2026 · Internal evaluation package · Distribution and live enrollment on hold

This is the next archive identifier after rc.1 and rc.2. It identifies a proposed 1.0.0 build for review. No stable version, release tag or customer deployment has been authorized. The [commercial review](COMMERCIAL_RELEASE_REPORT.md) controls any release decision.

## What reviewers can exercise

- The public site, platform-controlled bilingual revisions, product guides, trials, verified registration, onboarding, owner subscription portal, private support tickets, referrals and analytics.
- Business-scoped catalogues, purchasing and inventory, cash shifts, split and credit checkout, linked returns, transfers, double-entry books, report exports and selected industry workflows.
- Later hardening includes scoped receipt access, customer prices, one usage unit per successful new POS sale, independent shift variance review, ledger pages, optional inventory paging and restricted production logging.
- Phase 20 supplied operator and customer rehearsal forms. Phase 21 adds release documentation. No change to executable code or schema in either documentation phase.

## Compatibility and migration

Use Python 3.13 for parity with local tests, the pinned dependencies and PostgreSQL. BDT and Asia/Dhaka are the evaluated settings. See [upgrade instructions](UPGRADE_GUIDE.md) for existing role grants, client paging behavior, billing changes and the concurrent index. Do not treat an older release directory as a compatible database rollback by default.

## Scope limits

Manual subscriptions are exercised with synthetic payments. No production provider settlement, courier service, WooCommerce synchronization or hardware printer certification is included. The catalogue contains planned work. See [known issues](FINAL_KNOWN_ISSUES.md) before demonstrating features or drafting sales material.

The archive contains tracked source, migrations, documentation, tests and bundled assets. Install dependencies separately. Keep the upstream notices and [inventory](THIRD_PARTY.md) with every authorized copy. No end-customer distribution license or legal approval is conferred by these notes.
