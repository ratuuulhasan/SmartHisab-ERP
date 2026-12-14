# Incident response procedure

**দোকানের প্রথম কাজ।** অন্য ব্যবসার তথ্য দেখলে, একই পেমেন্ট দুবার মনে হলে বা হিসাব হারালে সংশ্লিষ্ট কাজ থামান। অন্য রেকর্ড খুলবেন না। নতুন করে টাকা নেবেন না। স্ক্রিনের তথ্য কপি না করে অনুমোদিত জরুরি নম্বরে জানান। শুধু দায়িত্বপ্রাপ্ত ব্যক্তি পুনরায় চালুর অনুমতি দিতে পারবেন।

Complete the [support contact sheet](SUPPORT.md) before launch. Response targets below are proposed internal drill targets, subject to agreed staffing. They are not an existing customer SLA. Assign a primary and backup incident lead, security contact, finance reviewer, recovery operator and customer liaison. If nobody acknowledges by the target, use the verified backup channel and maintain the hold.

|Severity|Examples|First action and proposed acknowledgment|
|---|---|---|
|Critical|Cross-business visibility, exposed credentials, suspected data loss, repeated charging across stores|Immediately halt affected access or the whole pilot if scope is unclear. Page incident lead and security within 15 minutes.|
|High|Uncertain charge, duplicate invoice, blocked checkout, missing posting, unexplained cash or stock drift, recovery target missed|Pause the workflow and notify finance and operations within 30 minutes. Escalate if scope grows.|
|Medium|Degraded performance or printing with a safe fallback and verified totals|Open a ticket and assign a reviewer within one business day.|
|Low|Wording or cosmetic issue without workflow impact|Log for the next scheduled review.|

## From detection to recovery

1. **Record.** Start a restricted incident log with code, detection time and timezone, reporting role, affected aliases, last known good event, impact, owner and next update time. Preserve authorized logs and audit references. Keep raw evidence encrypted and access-limited outside tickets and Git.
2. **Contain.** The operator restricts affected access and pauses relevant integrations or jobs. For suspected account compromise revoke affected sessions and rotate exposed credentials through the approved process. For unclear tenant scope halt all pilot access. Preserve post-cutoff writes and do not reset data.
3. **Keep trading safe.** The owner uses only the agreed authoritative fallback. Track events with unique references and times in a restricted register. Do not replay jobs, charge again or recreate a sale while its status is unknown. Compare provider status, invoices, journal and stock before any correction.
4. **Communicate.** The liaison contacts verified affected owners individually. State confirmed impact, safe actions, what is unknown and the next update. Never identify another tenant. Security and the designated privacy lead assess reporting obligations with qualified advice. Keep regular updates until containment.
5. **Repair.** Reproduce with synthetic records. Document the verified defect, regression case, reviewed patch, affected tests and rollback path. Follow the [recovery guide](RECOVERY.md) if needed. No live repair or deployment is authorized by this document.
6. **Resume.** Require incident lead approval, security clearance for access incidents, finance clearance for money or stock, and owner acknowledgment. Verify isolation, reconcile missing or duplicate events, repeat the daily close, test safe login and check queues. Reopen one store at a time. Stop again on recurrence.
7. **Review.** Record timeline, cause, impact, remediation, unresolved risks, evidence, responsible roles and due dates. Confirm customer follow-up, evidence retention and the next drill. A ticket closure alone does not authorize resumption.

Incident code _____ · Severity _____ · Lead _____ · Containment time _____ · Next update _____ · Recovery decision _____ · Reviewer roles and time _____ · Follow-up _____
