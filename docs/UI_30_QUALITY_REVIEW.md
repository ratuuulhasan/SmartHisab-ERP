# UI-30 · Local quality review · 22 December 2026

Scope covers the UI after 4289ff7. Static checks included all 107 tracked HTML templates. Browser coverage is a sample of workflows. See [remaining work](REMAINING_WORK.md) for commercial gates.

## Changes and review evidence

| Finding | Impact | Resolution or next check |
|---|---|---|
| 33 application screens inherited the generic Workspace tab | Medium | Added title blocks for stock, purchasing, corrections, accounting, shop setup, CRM, support and operator pages. Keep customer names, contact data and ticket subjects out of new titles. MFA and subscription receipts also receive purpose-specific titles. |
| Search offered Enter for the first task without arrow selection | Medium | Use Ctrl/Cmd + K, type, then ↑ or ↓ to move through authorized links. Enter opens a focused link. Escape closes the dialog. Empty input no longer triggers the first link. Composition events and modifier combinations pass through. |
| Generic actions and English instructions | Medium | Explicit workforce, payroll, manufacturing and integration actions. Translated import examples' labels while retaining field syntax. Localized restricted messaging choices and support labels without changing POST values. |
| Human usability evidence missing | High for acceptance | Follow [UI-29 cashier observation](UI_29_CASHIER_TEST.md). Record per-step results on authorized devices, including soft keyboard, assistive technology and low-cost hardware. |

## Visual checks

Ratios calculated from the default static/app.css sRGB tokens using relative luminance. Numbers below represent foreground and background pairs only. CMS overrides, text on images, custom themes and complete WCAG conformance remain unverified.

| Pair | Light | Dark |
|---|---:|---:|
| Text on panel | 15.63 | 14.36 |
| Muted text on canvas | 5.86 | 9.65 |
| Accent on tinted panel | 6.57 | 7.58 |
| Blue on panel | 6.07 | 9.61 |
| White on default primary | 6.81 | 6.81 |
| Green on mint | 5.01 | 7.57 |
| Field border on panel | 3.24 | 4.49 |

## Reproduction

Use the existing Python environment with PostgreSQL utilities and Chrome. Run `python scripts/check_postgres.py --final-ui`, then `python scripts/check_browser.py` with CHROME_BIN set. Both use disposable data. Run `node --check static/shell.js` and `node --check scripts/browser_smoke.mjs`. The template regression compiles all templates and checks for title blocks in application pages. Public pages inherit CMS titles. The platform operator base is a shared layout. Compilation alone cannot confirm every form, permission or browser state.

## Limits

Search remains limited to authorized navigation tasks. No customer, invoice or product record search was added to the global finder. Some dynamic operation/status strings and validation messages still require a native-language review. No new payment, offline, AI, accounting or export capability was added. No changes to roles, prices, posting, databases or production services.

The earlier release status remains NOT READY. Real hosting, independent access and financial review, restore, provider and pilot evidence remain outstanding.


## Local verification

PostgreSQL 99 passed in 241.18s, Chrome 57 checkpoints passed. Django checks and migrate --check clear. All 107 templates compiled. Both changed JavaScript files passed Node syntax checks. The QR decoder logged a reader miss before the thermal QR value matched. No physical print or scan was observed.
