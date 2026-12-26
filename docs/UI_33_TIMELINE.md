# UI-33.11 · Customer timeline

The new read-only CRM route uses an existing customer contact ID within the selected business and branch. Require crm.manage and the CRM entitlement. Show posted customer transactions only with the existing trade.view and purchasing read access, scoped to permitted warehouses and source documents. Include follow-up due dates and completion flags for leads currently linked to this contact, plus consent records for this branch. Show delivery status only with messaging.send, messaging access, current channel consent and matching revision. Do not expose addresses, phone numbers, evidence, note text, message content, employee identities or payment identifiers. Do not create marketing permissions or send messages. No new model or migration.

Acceptance covers customer, branch, warehouse and tenant boundaries, revocation, chronology, paging, bilingual rendering, no writes, a verified sale and collection and read-only correction evidence.

## Reading history

Open View history beside a CRM profile or Customer history in the customer ledger. Choose a category to narrow results. The newest date appears first, then category and descending record ID within each day. Pages hold 25 events. Follow-ups use the current lead link and due date. Message dates are scheduled dates, not delivery confirmations. Consent uses the local record date. A preference revision hides earlier scheduled messages even after re-enrollment.

Transactions use the document date, currency and face amount. Never add these rows to infer cash received, balance or profit. Use the ledger to check balances. Partial warehouse readers cannot see reversals of accounting collections because these may refer indirectly to a restricted invoice. This view cannot send messages or change preferences.

## Local checks on 2026-12-26

Run `python scripts/check_postgres.py --timeline` with PostgreSQL tools on PATH. The first run failed four new tests. Explicitly typing the empty amount and flag columns fixed PostgreSQL UNION resolution and Django ordering. The expanded suite passed 60 tests in 65.91 seconds. It includes CRM, checkout, warehouse, correction and accounting regressions. New tests verify collections, reversal, approved versus posted returns, consent withdrawal and renewal, unauthorized filters, cross-tenant and cross-branch denial, warehouse revocation, cancelled subscription, no financial writes, Bangla and pagination. Django check and migration drift checks clean.

Run `python -m scripts.ui_inventory --check` for the control and route inventory. 1565 controls, 147 routes and 121 models. No new dependency or migration.

Chrome passed 70 checkpoints via `python scripts/check_postgres.py --browser` after creating a same-shop customer through People. Checked the ledger link, CRM navigation, consent evidence exclusion and English/Bangla history at 320, 390, 768 and 1366 CSS pixels. Local browser emulation does not replace a shop pilot.
