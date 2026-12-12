# Industry operations

## Enable a business

Give the subscription edition the applicable features (trace_stock, service_desk, restaurant). A user with industry.setup selects a branch and opens Industry operations → Business type and modules. Settings apply across the business. Grocery and cosmetics support batches. Electronics and mobile support identified units and service. Restaurant supports tables and optional batch tracking. Mixed permits all three. General has no specialized modules. Installing the migrations leaves every existing tenant opted out.

Grant industry.trace for branch trace history, industry.service for cases, and industry.dining for table and kitchen work. Stock postings and table settlement retain their existing operation-specific grants. If tracking is no longer entitled, operations that would change a tracked balance are blocked. Re-enable the entitlement to resume.

## Stock, expiry and unit history

Configure each simple or variable SKU before its first stock movement. Select batch, serial or IMEI. Set warranty days for individually identified units. Subsequent changes to warranty days apply to new sales. A SKU with historical stock movements requires a separate migration and physical reconciliation before it could adopt tracking.

On opening stock or purchase receipt, enter one row per identifier. For example, receive five units of a batch using `TEA-100 | LOT-24 | 5 | 2027-06-30`. A serialized unit uses `PHONE-64 | 490154203237518 | 1`. Letters are normalized to upper case. A lot's expiry stays fixed. A serial or IMEI is unique throughout its business. IMEIs require 15 ASCII digits and a valid check digit. The application validates format and sales history; external IMEI registry verification is outside this workflow.

At checkout, scan or enter serialized identifiers in Stock identifiers. For batches the cashier may specify the lot or allow earliest-expiry-first allocation. The expiry day is sellable. Open Industry operations to see stock remaining in expired batches or batches expiring within 30 days, or search a code's branch history. Receipts show the selected identifiers and applicable warranty end date.

Return or count a specific identified unit using the same input format. For exchanges, supply separate rows for the replacement cart. Returns validate the quantity and identifiers against the original transaction. Damaged and scrapped units record their return without entering available stock. For mixed dispositions involving the same component SKU, submit separate return documents so its identifiers can be attributed unambiguously. Transfer receipt, transfer recall and stock reversal reproduce the source identifiers. Incoming goods do not become available at the destination until receipt. The stock valuation and cost journal continue to use perpetual weighted average.

## Service desk

Enter the sale document ID from the invoice and the serial or IMEI. Warranty intake checks the recorded coverage through its end date, current sold-unit history, original selling branch and existing active cases. Repair intake can be used outside coverage. Record the issue and assessment. Move the case from open to assessed or declined, then through repair or ready for collection and finally closed. Each transition records the operator, date and note. The service workflow records custody-related notes and progress. Chargeable work uses normal POS service items.

## Dining room and kitchen

Create a table, open a ticket, then add menu variants, quantities and kitchen instructions. A table permits one active ticket. Send it to the kitchen and open its KOT page in a browser to view or print. The instructions are culinary notes without a price adjustment. Submitted ticket lines are immutable. A ticket may be cancelled while open or sent. Mark a prepared order served, then settle it with an open cashier shift, expected total and cash received. Checkout validates current ERP prices, tax and stock. Billing creates one normal POS receipt and releases the table. Checkout failure leaves the ticket served for a retry. KOT submission records kitchen activity; financial and stock postings occur at billing.

## API and operations

Industry commands use authenticated POST /api/v1/industry/{business}/{branch}/{operation}/ with a UUID key in the body and the current authorized session. Operations and responses are listed in openapi.json. Send tracking as the optional multiline tracking string on opening stock, receiving, cart/checkout or a correction proposal. For an exchange use replacement.tracking for the new items. Replaying the same industry command returns its event and target IDs. Conflicting reuse of the key returns 409.

Run `python manage.py migrate` with the project PostgreSQL settings, then use the normal web process. No new package, worker or provider is required. Physical printers, rollout of tracking onto historical stock, payroll and manufacturing are outside local acceptance.

| Action | Fields in addition to the command key |
|---|---|
| setup | sector, modules (list of feature codes) |
| rule | variant (ID), mode (batch, serial or imei), days (0–3650) |
| case | identifier, sale (document ID), kind (warranty or repair), note |
| progress | case (ID), state, note |
| table, open | table accepts name. Open accepts table ID. |
| item | ticket, variant, qty, optional modifier |
| send, serve, cancel | ticket |
| bill | ticket, shift, expected, cash, optional tracking |
