# First business and operator acceptance

## Owner setup · P14-04

Sign in at /app/ as the business owner, select the business and choose Open business. Use the Getting started card to start or resume setup. Once reviewed, use Shop settings → Review setup to revisit deferred steps. The plan must permit business, branch and warehouse writes. An expired or restricted account must regain those permissions first. Progress belongs to the business across logins. Save each step before leaving. If another branch is selected, confirm the return to the saved branch.

1. Confirm the business name.
2. Keep the current industry settings or deliberately apply a template. Modules are limited to the edition. Service requires traceability. With catalogue access, starter units include Each, plus Kilogram and Litre for groceries and super shops or Metre for clothing. Existing unit names are reused.
3. Choose an existing branch or create the first within plan limits.
4. Select a warehouse in that branch or create the first there.
5. Confirm BDT and Asia/Dhaka. Other combinations are unavailable.
6. Choose the register or create one and set its invoice prefix. Close open shifts before changing a prefix.
7. Set the business POS tax percentage and inclusive flag. A product tax rule takes precedence, including an explicit zero.
8. Confirm Cash and Bank accounts. Missing accounts start without postings.
9. Use the catalogue to import or create products. Select Return to setup after saving, then confirm a variant on an active product.
10. Review stock in the selected warehouse. Guided opening entry uses this warehouse only. Save, review the document, then select Return to setup. Confirmation requires a positive movement in this warehouse. This can include prior receipts. See the [bilingual walkthrough](UI_33_SETUP.md).
11. Add staff through team management. Confirmation requires an active non-owner member with an active user.
12. Review first-sale guidance. No sample sale, journal or stock is posted by the wizard.

The dashboard shows the current step separately from steps reviewed. The reviewed count includes deferred steps. Reopening one removes it from that count until confirmed or deferred again. Invalid form entries remain on the same step only if the branch and version still match.

Steps 6–11 can be skipped. Revisit skipped items from the summary after gaining the corresponding permission. Return from the linked module and confirm the step. If a link is stale, resume from Home. Completed steps are historical confirmations. Manage subsequent changes in the appropriate module.

For Phase 14.3 public trial registration use [the verified signup guide](SIGNUP.md). The following manual process covers operator setups and legacy installations without public offers. Public signup creates the initial branch, warehouse and eligible defaults automatically. Never repeat those setup steps for a provisioned shop.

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
