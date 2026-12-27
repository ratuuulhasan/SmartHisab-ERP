# Support and subscription analytics · P14-09

UI-33.24 · [Manual statement worksheet](UI_33_BILLING_REVIEW.md). Refund references are stripped and uppercased before lookup. Use a verified transaction reference and amounts with at most two decimal places.

The original trailing 30-day churn estimate uses the old coverage-only opening. [Monthly retention](UI_33_RETENTION.md) uses dated business status events and a separate calendar calculation. Current status alone cannot reconstruct prior suspensions.

Requires P14-07 owner billing and P14-08 conversion tracking. Apply subscriptions.0010_support_center before serving requests. No additional packages, jobs or provider credentials.

## Support

In the workspace select a business, then Subscription and support → Open ticket. Choose category and priority, enter the subject and message and optionally attach one sanitized screenshot per message. Owners may still contact billing during expiry. This path grants no workspace features, data export or summary authorization. Inactive businesses and inactive or unrelated memberships fail the owner check. Only active platform superusers may work the cross-business queue at /platform/support/. Filter open or closed tickets by priority and category. Either side can reply or close. Closing is final, with responses serialized on the ticket. Older messages display a neutral author label.

Images are private PostgreSQL data. Input is still PNG/JPEG up to 1 MiB, 2048 pixels per side and 2 MP. Output is re-encoded PNG up to 1600 pixels per side and 2 MiB. Keep personal data, credentials and payment details out of screenshots. Download by ticket and reply through the authenticated view. Support events include identifiers only. Include this data in protected backups and operator privacy reviews.

In Platform → Website content select language and create a guide with a unique slug. Save a draft, preview and publish. /help/ searches live article titles and bodies and visible FAQs. /faq/ searches FAQs. Article pagination preserves the query. Never paste ticket data into the public CMS. Use existing notice slots for public announcements and maintenance, and platform announcements for workspace alerts.

## Platform → Subscription analytics

* Count each registered Business once. Synthetic demo stores are separate. Use cancellation, suspension, then the latest coverage started by the observation time and the same grace boundary as access policy. Pending, legacy and grace are separate from active trial, active paid and expired.
* MRR uses each active paid invoice total after discount less setup, divided by billed months. ARR multiplies the unrounded sum by twelve. Prepaid future terms enter only at their start. Refunds affect cash and do not amend contracts. Outstanding includes all open invoice counts and totals. Keep each currency separate.
* For the trailing 30 days count businesses with their first verified receipt as new. Other verified payments including plan changes count as renewals. Failed payments count rejected submissions including administrative rejections. Sandbox events are excluded.
* Net cash is verified subscription receipts by review time less externally confirmed refunds by recording time. Group by package across revisions and current industry settings, falling back to registration sector then Unspecified. This excludes merchant accounts, POS sales and accrual recognition. Reclassification can change historical groupings.
* Record a refund only after matching the external statement, payment ID, currency and amount. Supply a unique external reference. A retry with the same payment, normalized reference and amount returns the prior record. Lock the verified payment and cap cumulative refunds at the amount received. No funds are sent and coverage is unchanged. Reconcile with the statement before using totals.
* Customer churn estimates the fraction of businesses with paid coverage 30 days ago that lack active paid status now, including grace, cancellation or suspension. Opening membership uses coverage dates because historical suspension snapshots are unavailable. Reactivations active at the end are retained. Conversion reuses the all-time verified website trial cohort in DEMO_AND_SALES.md. Empty denominators have no percentage.
