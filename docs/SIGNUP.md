# Public pricing and trial signup

P14-10 · Production requires verified trial signup. With no approved offers the signup path stays closed. Member-only accounts may create pending workspaces, with no trial entitlements. Operator provisioning is separate.

## Enable a listing

1. Sign in as an active superuser. Open **Platform → Publish package**. Set actual prices for one or more billing cycles, the currency, product features, trial and grace periods and limits. Include branch and warehouse access with capacity for at least one owner, branch and warehouse for trial signup.
2. In **Website content**, open the terms page in each supported language. Obtain independent approval, save a draft, verify the text and publish it. Drafts do not qualify. Use synthetic terms only in disposable test environments.
3. Open **[Public pricing](http://127.0.0.1:8000/platform/offers/)** on the local demo or /platform/offers/ on the configured host. Choose **Manage listing and defaults** for the precise edition. Check the box to list it, set the first branch and warehouse names and invoice prefix, then save. New editions require separate approval. Withdraw a listing by clearing the box and saving.
4. Check /pricing/ in a private browser window. Only approved available editions with prices are shown. Listed prices are per cycle. A dash indicates no configured cap. Zero remains zero. Paid-only editions do not grant a trial or trigger checkout. No existing edition is listed by the migration.

## Register a new owner

Choose an eligible package, enter the owner, business, industry, email and phone, review the published terms and accept. In the same browser enter the email code and any required SMS code, then set and confirm a password. The codes expire in 15 minutes. Restart after five failed code checks. Registration requires an unused email. Existing accounts should sign in or use password recovery.

In local development, Django writes verification mail into the private ignored .local-mail folder. Use a test mailbox in staging. Never paste codes, passwords or message files into logs or support tickets. After success sign in, open the business and choose its branch. Verification never logs a visitor in automatically.

## Defaults and limits

The existing owner membership grants ownership from Business.owner without a transferable role. The selected edition governs access. Provisioning creates the configured branch, warehouse, permitted sector modules, chart control accounts, units when catalogue is included, and a register when POS is included. Grocery and super shops add mass and volume units. Clothing adds a length unit. Other sectors keep the existing general profile where no extension exists. Operations inherit BDT, Asia/Dhaka and the existing untaxed default until a product tax rule is set. Subscription currency is separate from shop accounting. No cash, stock, invoice or sales history is seeded.

Member-only email registration is retained at /accounts/member/. After public pricing has been configured, creating extra businesses through the workspace leaves subscription access pending. Operators retain their existing manual onboarding route. The public flow does not activate paid access. Checkout, setup charges and coupon application belong to P14-05.

## Operations

The application uses Django SMTP in production. For required SMS verification set SIGNUP_VERIFY_PHONE=1 and SIGNUP_SMS_ADAPTER to the import path of a trusted deployment callable. It receives recipient, body, idempotency_key and business_id=None and must return True on accepted delivery. Missing or unsuccessful delivery must not provision a tenant. Verify regional delivery, sender approval and failure handling before enabling SMS. No live provider is bundled.

Run `python manage.py expire_signups` via cron every five minutes. Each invocation clears up to 500 expired unverified applications, preserving successful records and businesses. Monitor backlog, mailbox retention and provider failures. Review the data retention policy for verified application and consent records. Do not run verification or trial activation tests against real customer data.
