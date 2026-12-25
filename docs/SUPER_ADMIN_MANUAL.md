# Super Admin manual

Staff and Super Admin users can sign in with their email and password. We strongly recommend [enrolling an authenticator](MFA.md) before handling customer data. Enrolled accounts and accounts covered by a required business policy still need verification. Keep recovery codes offline. Support requests never require a password or a QR screenshot.

Platform administration is separate from shop ownership. Use a named active superuser only in the authorized environment. For first setup use the interactive createsuperuser command in the [installation guide](INSTALLATION_GUIDE.md). Never distribute shared credentials.

## Open the operator portal

Sign in at /accounts/login/ and open **/platform/**. The heading is **Platform administration**. The Workspace link leads to /app/ and still requires appropriate business membership. A shop owner cannot obtain platform powers by switching businesses. If access is denied, verify the account and environment with the operator responsible for access. Do not promote a customer to resolve a navigation issue.

## Initial configuration

1. Open **Platform settings**. Verify support contacts, trial settings and authorized payment instructions with a second operator. Keep secrets outside the UI and repository.
2. Use **Publish package** for a new revision. Review cycle prices, caps, expiry behavior, feature access and the effect of a downgrade. A new successful POS sale consumes one unit. Review existing customers before changing public availability.
3. In **Website content**, save drafts, preview both languages and publish only reviewed copy. Confirm private previews are inaccessible anonymously. Obtain qualified approval for actual legal text before publication. Keep trial enrollment and public indexing closed pending authorization. See [CMS operations](WEBSITE_CMS.md).
4. In **Public pricing**, check the intended offer, branch and warehouse defaults. Use a synthetic mailbox to verify provisioning once in an isolated environment. Confirm that unsupported services are absent from published claims.

## Operate safely

|Task|Procedure and control|
|---|---|
|Business lifecycle|Search Businesses, match the business and owner, open its detail and verify subscription dates. Record approval and impact before activation, suspension or cancellation. Do not delete expired business data.|
|Manual payment|Check amount, currency, reference, destination and actual settlement independently. Separate submitter and reviewer. Approve or reject once with a reason and confirm the resulting invoice, receipt and coverage. An ambiguous payment stays under review. [Procedure](MANUAL_CHECKOUT.md)|
|Automatic payment|Keep Sandbox reconciliation isolated. A browser return is never settlement evidence. No live provider is accepted under this review. [Sandbox limits](SUBSCRIPTION_SANDBOX.md)|
|Support tickets|Use /platform/support/ to assign responsibility, verify identity and reply. Respect private attachments. Only use expressly granted, time-limited support access. Do not impersonate the customer.|
|Subscription analytics|Separate verified SaaS receipts and recorded refunds from shop sales. Churn is estimated. Confirm underlying invoices and periods. [Definitions](SUPPORT_ANALYTICS.md)|
|Sales leads and referrals|Review source, consent and follow-up scope. Keep contact details private.|
|Notices and maintenance|Preview the audience and timing. Follow the [maintenance checklist](UI_33_MAINTENANCE.md). Pause new shop posting and watch pending jobs. Drain traffic and cron separately for a database freeze.|

At handover review pending payments, overdue queues, ticket escalations, authorized access and backup age. Escalate suspected exposure or duplicate settlement through the [incident procedure](pilot/INCIDENT_RESPONSE.md).
