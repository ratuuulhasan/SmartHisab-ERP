# UI-33.7 · Provider configuration visibility

Use the existing GET-only, uncached platform health page and its platform superuser guard. No new route, tenant lookup, permission, storage, settings editor or migration. Derive only fixed labels and state codes from process settings. Never display configured identifiers, URLs, adapter paths, keys or fragments. Do not import configured modules, contact providers or treat settings presence as successful verification. Exercise absent, partial and configured states with synthetic settings, plus permissions, cache policy, bilingual rendering and browser layout.

## Operator guide

Open Platform Admin → System health → Provider settings at /platform/health/. In Bangla choose সিস্টেমের অবস্থা → সংযোগের সেটিংস. Review the shared sandbox business and HTTPS origin first. Check the chosen payment provider and any optional relay separately. Ask the host administrator to update protected settings and restart Passenger after configuration changes. Refresh checks reads the running process. Do not paste credentials into support tickets.

| Indicator | Meaning |
|---|---|
| Settings present | Expected inputs exist and pass basic local checks. The service may still reject them. |
| Check settings | Missing dependencies, incomplete values or a format mismatch. |
| Not set / Off | No inputs supplied or the corresponding feature is disabled. An unused optional relay is fine. |
| Simulation only / Local backend | Test or local behavior. No live delivery established. |
| No native adapter / Blocked in debug mode | Native Nagad is unavailable. The bKash network adapter requires debug off even when credentials exist. |
| Unknown | Mail backend outside the recognized set. |

The first group covers subscription sandbox settings only. Shop wallet recording and manual invoice approval are independent. The business indicator checks syntax without retrieving any business. SSLCommerz and aamarPay require store and secret for their credential indicator. Optional relay checks use the 32-character minimum. Local fixtures never count as merchant verification.

Account email uses Django's selected mail backend. Customer email and SMS are campaign channels requiring an HTTPS public origin. A dotted adapter path does not establish that code is installed or authorized. SMTP checks permit an unauthenticated relay when both credential fields are empty. A local host is labelled local. WooCommerce and courier simulations are controlled by the shared simulation switch.

## Verification

Use python scripts/check_postgres.py --health, python scripts/check_browser.py and python -m scripts.ui_inventory --check. The first two use temporary PostgreSQL clusters. No new dependencies or migration. No live provider calls or hosted verification.

UI-33-07 · 2026-12-26 · Operator-only provider indicators verified locally for 07.3. PostgreSQL 27 passed in 92.00s. Django check clean and no migration drift. Chrome 65 checkpoints including English and Bangla provider settings. Inventory 1541 controls, 146 routes and 121 models. No live service validation. Release NOT READY.
