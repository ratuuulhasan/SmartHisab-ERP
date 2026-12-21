# Owner subscription portal · P14-07

## Owner workflow

UI-21 keeps the outstanding invoice visible above filtered and paginated history. Use **Select this option** or the plan dropdown, check the cycle, add any coupon and request an invoice. No money moves during selection. If an invoice is already open, review that invoice first. A pending submission hides repeat payment and withdrawal links. After approval, download the HTML receipt from Billing history.

মালিক হিসেবে ব্যবসা খুলে **সাবস্ক্রিপশন ও সহায়তা** বাছুন। প্যাকেজ ও মেয়াদ মিলিয়ে বিল নিন। বাকি বিল থাকলে সেটি খুলুন। যাচাই চললে আবার টাকা পাঠাবেন না। অনুমোদনের পর **আগের বিল** থেকে রসিদ নামান। সমস্যায় **সহায়তা নিন** থেকে টিকিট খুলুন।

Sign in, open the business at /app/ and choose **Subscription and support**. Only the selected business's active owner can view this page. Billing is business-wide and does not require selecting a branch. Staff access to operational features still requires the appropriate membership, branch grants and current subscription.

- Check the current term, trial days remaining, grace deadline, effective read features, workspace write status, usage, export rights and confirmed future terms. Remaining days round up from the actual time left.
- Use **Billing and expiry reminders** to change the invoice label and address for future invoices. Existing invoice and receipt snapshots stay unchanged. Choose portal notices and opt in to owner email there. The owner login email remains the only destination.
- Under **Renew or change plan**, compare grants and caps with the last confirmed edition. Identical editions are renewals even across billing cycles. Additional grants or higher limits are upgrades. Reductions are downgrades. Mixed or equivalent replacements show as plan changes. Check the actual price, currency and cycle independently of the label.
- Request one invoice with an optional coupon. Review it before transferring money. Follow [manual settlement](MANUAL_CHECKOUT.md). Open invoices grant no access. A verified term starts at the end of the last scheduled term or at verification if coverage has lapsed. There is no immediate proration. A verified different price disables the old scheduled invoice preference. Reconfigure it if wanted.
- Scheduled renewals generate invoices only. An unrelated outstanding invoice defers issuance for one day. Withdrawing the scheduled invoice prevents automatic reissue of that same request. A retired price requires a new choice.
- Use **Billing history** to filter open, paid or void invoices and download invoices and verified receipts. The existing workspace export covers configuration and membership records subject to export permission. Module-specific reports retain their own permissions.
- **Request cancellation** stops scheduled invoices and opens an operator support ticket. The business remains usable according to its existing coverage. Operators verify the request, review outstanding payments, export needs and retention requirements before using the existing platform cancellation action. No automatic deletion occurs.

## Access at a term boundary

At the exact start of a new term its edition determines the grants and limits. Existing excess records stay in place. Net growth beyond a lower cap is blocked. Grace allows the expiring edition's normal access. After expiry writes stop and read and export rights follow independent edition settings. Billing remains available to an eligible owner for recovery. Suspended or cancelled businesses cannot use the portal. Sandbox transactions never change entitlements.

## Reminder operations

Apply subscriptions.0009_owner_portal before serving billing traffic. Schedule the following through the project's Python virtual environment in cPanel. Run at least hourly and monitor backlog. For example, use separate five-minute jobs with appropriate absolute paths.

```sh
python manage.py schedule_subscription_expiry --limit 200
python manage.py schedule_subscription_renewals --limit 200
python manage.py send_subscription_reminders --limit 50
```

Defaults create portal notices 7, 3 and 1 days before expiry and on expiry. The owner can also select 30 or 14 days or turn notices off. Each lead covers a rolling 24-hour window. Zero begins at the term cutoff. The task handles the latest dated term only and skips future prepaid terms until they start. It does not send stale catch-up messages after a missed window. The limit bounds new records and queued email processing separately.

One database record per coverage and offset prevents duplicate creation. The worker checks owner, membership, subscription, preference and window again before claiming an email. SMTP runs outside the database transaction. Portal-only, suppressed, queued, sending, sent and review states are visible in recent reminders. A failed or ambiguous handoff needs operator investigation. Inspect review records and stale sending records against mail provider logs before manual contact. Never blindly resend. Backend acceptance does not establish inbox delivery.

## Deployment boundary

Hosted SMTP delivery and cPanel scheduling must be tested separately. Keep provider-hosted automatic payments disabled pending K-034. For rollback pause scheduled jobs, preserve invoice snapshots and notice records, then follow [the recovery procedure](RECOVERY.md).
