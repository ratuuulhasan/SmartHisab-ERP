# First business and operator acceptance

Use an isolated staging database and test mailboxes. Keep provider adapters in mock mode. The automated demo in scripts/check_browser.py creates a disposable shop, a separate business, an owner and a returns reviewer with random credentials. It runs its browser scenarios and discards the cluster. For a persistent staging demonstration, follow the steps below with synthetic data.

1. The platform operator signs in at /platform/ using the administrator created during installation. Publish a package edition with currency, billing cycles, trial and grace days, limits and selected features. Assign the edition as the platform trial before creating the business. Check its expiry and export policy.
2. Register a separate shop owner at /accounts/register/. Complete the password link in the controlled mailbox. Sign in, create the business and select it. Check Subscription and support for the intended edition, renewal price and limits.
3. Create a branch and warehouse. Select the active branch. Add another registered user with a role restricted to this branch. Separate cashiers, stock reviewers and financial administrators. Verify a cashier cannot view another branch or approve their own return.
4. In Product catalogue create the unit Each and one simple product with a unique SKU and barcode. For a tracked variant select the relevant business profile and configure tracking before stock entry. See [industry operations](INDUSTRY.md).
5. Enter opening stock once or receive an approved purchase order. Check stock quantity, cost and supplier due. Create a register at the stocked warehouse. Open a shift, scan one unit, review totals and accept a test cash payment. Print a browser receipt, close the shift and reconcile the cash drawer, stock card and trial balance.
6. Review a return with a second authorized user. Check the stock destination and credit note. Export an authorized report. Confirm expiry behavior, support access revocation and the retention policy before inviting staff.
7. Keep marketing consent opt-in. Review every published catalogue field in a signed-out browser. Refer to [integration operations](INTEGRATIONS.md) for simulated providers and outstanding verification.

## Customer-facing material awaiting review

Terms placeholder — the operator must supply the contracting entity, package and renewal terms, cancellations, refunds, support scope and dispute process.

Privacy placeholder — the operator must supply the data controller and contact, purposes, recipients, consent, retention schedule, export and deletion process, and incident contact.

These placeholders await market-specific review and publication before customer onboarding.
