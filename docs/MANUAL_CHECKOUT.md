# Manual subscription checkout · P14-05

## Configure

Apply subscriptions.0007_manual_checkout before serving requests. In /platform/ choose Platform settings. Enter authorized bank transfer or mobile banking instructions. Blank instructions disable that method. Do not enter merchant passwords or PINs. Verify the destination independently before enabling. Publish package revisions with a price per cycle and an optional first-time setup fee. Existing prices retain zero setup fees.

## Owner

Open the business at /app/ and choose Subscription and support. Choose a sellable edition and cycle, enter a coupon if applicable and request an invoice. Check the server total before transferring. Withdraw an incorrect open invoice before submitting a reference. Select Submit manual payment, follow the configured instructions and enter the exact amount, currency and transaction reference. Optional redacted still PNG or JPEG evidence is limited to 1 MiB, 2048 pixels per side and two megapixels.

A pending submission blocks further submissions and withdrawal. Check status before retrying. A rejected payment stays in history. Contact support about a disputed reference. Use a new reference only for a distinct transfer. Never send money again just because a review is pending.

## Operator

In /platform/ open Payments awaiting verification. Independently check the beneficiary, settled transaction reference, amount, currency and invoice against the receiving account. A submitted image alone cannot establish settlement. A different active superuser records a decision and a reason. Rejection reasons are visible to owners. Keep notes free of private financial details. Suspended or cancelled accounts cannot settle.

Approval creates one paid term starting after current dated coverage or immediately if lapsed. It closes undated legacy coverage. The verified payment ID is the receipt number. Owners can download self-contained HTML invoices and receipts and print to PDF from their browser. Subscription payments do not post into merchant books.

## Operations

Payment images are normalized and stored in PostgreSQL. Keep backups restricted and encrypted. No public media directory or gateway credentials are required. Verified references and normalized image hashes are unique across businesses. Exact-image matching cannot detect edited copies. Legacy invoices lack historical display names and use current labels. Before reverting application code, pause checkout and scheduled issuance, back up PostgreSQL and reconcile any pending or paid records. Preserve the additive schema and evidence for a forward fix. See RECOVERY.md.
