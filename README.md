# SmartHisab ERP

**1.0.0-rc.3 · Internal evaluation only.** Read the [current commercial decision](docs/COMMERCIAL_RELEASE_REPORT.md), [release notes](docs/RELEASE_NOTES.md), [installation guide](docs/INSTALLATION_GUIDE.md), [customer manual](docs/CUSTOMER_USER_MANUAL.md) and [Super Admin manual](docs/SUPER_ADMIN_MANUAL.md). Earlier archive references below are historical.

[Controlled pilot plan and Bengali user guides](docs/PILOT_TEST_PLAN.md) · Enrollment is on hold. Store completed checklists and reports outside the repository.

Try the signed-out /demo/ or open /platform/sales/ as a platform superuser. See [demo and sales operations](docs/DEMO_AND_SALES.md) for referrals, conversion definitions and expiration cleanup.

Owners can choose **Subscription and support** from the active workspace. See [renewal, plan changes and reminder setup](docs/SUBSCRIPTION_PORTAL.md).

See the [subscription sandbox guide](docs/SUBSCRIPTION_SANDBOX.md) for optional gateway verification and reconciliation. Sandbox matches never grant paid access.

For subscription invoices, transfer instructions and independent approval see [manual checkout](docs/MANUAL_CHECKOUT.md). Configure authorized destinations before accepting payments.

Business owners can open a business at /app/ and choose Start setup or Resume setup. See the [twelve-step guide](docs/ONBOARDING.md). Apply all migrations before starting the application.

Phase 14.3 adds [public pricing and verified trial signup](docs/SIGNUP.md). Operators can manage [public offers](http://127.0.0.1:8000/platform/offers/) separately from subscription billing. No offer is enabled by migration.

The development branch includes Phase 14.2. Apply migrations before starting the local Django server. Open the [public site](http://127.0.0.1:8000/), [business workspace](http://127.0.0.1:8000/app/) or [website editor](http://127.0.0.1:8000/platform/website/). See the [CMS guide](docs/WEBSITE_CMS.md). The rc.2 archive predates these routes.

## 1.0.0-rc.2 · staging candidate

Start with the [installation guide](docs/CPANEL_DEPLOYMENT.md), [first business walkthrough](docs/ONBOARDING.md) and [recovery procedures](docs/RECOVERY.md). Review the [release decision](docs/RELEASE_CHECKLIST.md) and [dependency inventory](docs/THIRD_PARTY.md) before distribution. Live hosting, commercial sign-off and provider acceptance remain open.

## Customer engagement

Enable the required subscription features for the business and assign branch grants for CRM, reward setup, wallet posting, commissions, messaging or catalogue publication. In **Customer engagement**, create a customer group and profile, record channel consent and enroll consenting members. Leads have sales stages and dated follow-ups. Edit existing consent from the profile link so an old form cannot overwrite a later withdrawal.

Configure points per 100 BDT and the BDT conversion rate, dated promotion codes and employee commission percentages. Enter the promotion code at POS before reviewing the total. Issue gift cards only after accepting payment, hand the bearer code privately to its recipient and claim against it in the issuing branch. Apply customer store credit at checkout. Scheduled notifications default to simulation. A public catalogue appears only after explicit publication and listing of individual variants.

## Reports and product imports

Open **Business dashboard** from an active branch to see posted net sales, net purchases, profit and closing inventory. Choose a date interval and branch, then use the stock and financial report links to inspect the figures. The table beneath the chart contains its exact values. CSV, Excel, PDF and print use the full filtered selection and require the separate report export grant. The language and theme controls are in the page header.

From **Product catalogue → Import templates**, download the CSV or Excel template. Review each validation result before applying. Apply from the original branch using the same account. History shows the row count and final batch state.

## Financial books

Enable **Financial books and statements** on the subscription edition and select a branch. Grant `books.view` to readers, `books.post` to posting staff and `books.bank` to statement reviewers. The business owner maintains the chart and fiscal calendar. Create an expense or income account before posting the first voucher. Every amount is in BDT.

Use the general ledger to inspect source document IDs, reasons and account balances. Allocate customer or supplier payments to a specific open item. In **Bank reconciliation**, compare unmatched pair IDs with the bank statement and enter each matching date, signed amount and reference. Verify the closing balance before finalizing. Lock the periods after review and close the fiscal year when all its periods are locked.

## Returns and stock control

Enable the corrections feature on the applicable subscription edition. In the branch workspace open **Returns and stock control**. Assign request, approval and posting grants to the appropriate users. Each proposal needs a reason and a different approver. For a return select the original invoice or goods receipt and use **Use all remaining quantities**, then reduce quantities for a partial return. Review the settlement before posting. Cash refunds and exchanges use an open cashier shift. Posted credit notes show the due reduction, refund, credit and replacement allocation.

For a transfer, select two different warehouses, approve and dispatch at the source, then open the destination branch to receive. The in-transit list shows quantities still outside either warehouse's available stock. For a physical count, open a count sheet before counting. If an item moves, start a fresh sheet and recount. Stock adjustments use signed changes; counts use the observed total.

## Point of sale

Enable POS in the business's subscription edition. Give cashiers the POS selling grant and grant credit or discounts where appropriate. Choose a branch, open **Point of sale** and configure a register for a stocked warehouse. A POS setup user can also set product-specific tax rates. Open a shift with the physical opening count. Scan a barcode and press Enter, or search by name/SKU and choose a variant. F2 focuses the scanner input.

Review the calculated total, enter cash and/or a manually recorded bank payment, then complete the sale. A customer and adequate credit are required for a balance due. Carts can be held, saved as a quotation or confirmed as an order. Open the invoice to print at 58 mm, 80 mm or A4, or save a PDF from the print dialog. Use the document ID on the receipt for a later collection. At shift end enter the physical drawer count.

## Stock and purchasing

Enable purchasing on the business's subscription edition and select a branch. In **Stock and purchasing**, add a customer or supplier, set customer credit, and choose the branch warehouse. Post opening stock or place an order, then receive one or more deliveries. Enter freight charged by the supplier on the receipt. Each receipt shows the remaining payable. Record partial payments against that receipt and follow the contact ledger or SKU stock card back to its source documents. Monetary amounts use BDT.

## Product catalogue

Publish a package edition with the catalogue feature and select a workspace covered by that edition. Grant staff product viewing and the relevant editing, pricing, cost, label or import permissions. In Catalogue setup, add a unit before creating the first product. Variable products use configurable options such as size or colour. Print Code 128 or QR labels through the browser, or download a CSV/XLSX template to validate up to 500 new-product rows without applying changes.
## Platform setup

After migrating, create a platform administrator with `python manage.py createsuperuser` and sign in at `/platform/`. Publish a package with its features, limits, trial/grace days, currency and cycle prices. Select its trial in Platform settings to start new businesses automatically. Earlier Phase 01 businesses retain their access on a private legacy edition. New businesses without a trial can still open their billing page and request an invoice.

The owner selects Subscription and support from their workspace, requests an invoice, then submits a manual payment reference. A separate administrator verifies the receipt against external evidence. Owners can also schedule renewal invoices, open support tickets and grant time-limited summary access. Cron commands are documented in the [deployment guide](docs/CPANEL_DEPLOYMENT.md).

Commercial subscription ERP for independent businesses with multiple branches and warehouses. Phase 01 provides email accounts and tenant workspaces. Owners manage roles, membership and locations from the workspace.

## Getting started on Windows

Provide PostgreSQL connection variables for a dedicated development database, then use the project interpreter from the repository root. To recreate it with a compatible Python installation, run:

```powershell
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe --version
.\.venv\Scripts\python.exe -m pip --version
git status --short --branch
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe manage.py migrate
.\.venv\Scripts\python.exe manage.py runserver
```

Open http://127.0.0.1:8000/ and choose Create account. Local development writes email to the ignored .local-mail directory; open the setup link there, sign in, then create a business and branch. A second user registers separately; the owner can assign their email a role and branches. Only the local development profile uses file-based email.

On POSIX use `python3.13 -m venv .venv` and `.venv/bin/python`. Install libpq accessible to the Python process. For PostgreSQL development export PGDATABASE, PGUSER, PGPASSWORD, PGHOST and optionally PGPORT. Set these variables for development before running manage.py. The acceptance runner creates a disposable PostgreSQL cluster with its own credentials. Production reads the variables in .env.example from the environment, requires PostgreSQL with verified TLS and uses STARTTLS SMTP. Supply the trusted database root certificate via libpq configuration.

Read the [current status](docs/PROJECT_STATUS.md), [handover](docs/HANDOVER.md), [phase gates](docs/ROADMAP.md) and [task backlog](docs/TASKS.md). Product scope is in the [SRS](docs/SRS.md) and [feature catalogue](docs/FEATURES.md).
