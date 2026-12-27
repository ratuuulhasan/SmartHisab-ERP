# UI-33.24 · Manual subscription settlement review · 28 December 2026

## Acceptance worksheet

The owner chose manual verification for the first release. Use isolated PostgreSQL, synthetic invoices, a separate operator and ENABLE_PROVIDER_SIMULATIONS disabled for the new scenarios. No merchant calls. Keep tenant sales, platform collections and recurring run rates separate.

|Step|Expected BDT result|
|---|---|
|First monthly invoice|99.95 price + 15 setup − 10.00 discount (10% of 99.95 rounded half up) = 104.95 outstanding.|
|Unmatched bank reference|One rejection. No receipt, paid term or collection. Invoice stays open.|
|Mobile banking, matched manually|104.95 collected once. Receipt available. Paid coverage starts at trial end. No paid MRR during trial.|
|First paid period|Monthly run rate 89.95 after discount, excluding setup. Annualized 1079.40.|
|Prepaid bank renewal|99.95 with no setup. First paid term remains effective until its end. Second starts at that boundary.|
|Confirmed 5.00 refund|Within the same 30-day window gross 204.90, refunds 5.00, net 199.90, zero outstanding. No shop journal.|
|Renewal begins|Monthly run rate 99.95, annualized 1199.40.|
|End of second term|Two days of grace then expired. Check policy before scheduled refresh, replay job and preserve invoices, terms and payments.|

A separate race must settle only one invoice when two businesses submit the same normalized statement reference. The losing review must leave its invoice open, payment pending and no paid term or successful audit. Reconcile before rejecting the unmatched record. Replaying the winning approval must not create another receipt.

## How to operate the manual workflow

১. দোকানের মালিক হিসেবে সাবস্ক্রিপশন ও সহায়তা খুলুন। বিলের মেয়াদ, ছাড়, প্রথমবারের ফি ও মোট টাকা মিলিয়ে নিন। শুধু নির্ধারিত ব্যাংক বা মোবাইল ব্যাংকিং পদ্ধতি ব্যবহার করুন।
২. পেমেন্টের তথ্য দিন। যাচাই চলছে দেখালে আবার টাকা পাঠাবেন না। ভুল তথ্য দিলে সহায়তা নিন।
৩. আলাদা প্ল্যাটফর্ম অ্যাডমিন হিসেবে পেমেন্ট যাচাই খুলুন। নিজস্ব ব্যাংক বা মোবাইল ব্যাংকিং স্টেটমেন্টে টাকা জমা, প্রাপকের হিসাব, তারিখ, রেফারেন্স, বিল, মুদ্রা ও অঙ্ক মিলিয়ে নিন। শুধু স্ক্রিনশট দেখে অনুমোদন দেবেন না।
৪. মিললে একবার অনুমোদন করুন। না মিললে গ্রাহকের জন্য সংক্ষিপ্ত কারণ লিখুন। বাতিলের বার্তায় অন্য গ্রাহকের তথ্য লিখবেন না।
৫. মালিক আগের বিল থেকে রসিদ নামাতে পারবেন। ট্রায়াল বাকি থাকলে পেইড মেয়াদ ট্রায়ালের পরে শুরু হয়।
৬. টাকা ফেরত দেওয়া হয়ে থাকলে স্টেটমেন্ট মিলিয়ে তারপরে রিফান্ড রেকর্ড করুন। রেকর্ড করার বোতাম দিয়ে গ্রাহকের কাছে টাকা পাঠানো হয় না।

## Independent acceptance still required

Use the [operator metric definitions](SUPPORT_ANALYTICS.md) and [owner workflow](SUBSCRIPTION_PORTAL.md). Compare the candidate against a separately authorized statement. Match the credited account, settled amount, BDT, timestamp, unique reference and intended invoice. Reconcile pending, rejected, verified and refunded items individually. Investigate any disagreement without collecting twice. Never attach statement data to this repository.

Compare the same 30-day window and cutoff. Gross less confirmed refunds measures cash recorded here. MRR describes the current paid term without setup fees. Cash and MRR are not evidence of accrual revenue. External merchant fees, timing differences and chargebacks require separate review. Keep automatic providers, WooCommerce and courier outside the release offer. Recheck both languages of published sales materials separately before approval.

- Candidate, test environment, time window and authorized operator ____________________
- Independent statement reference, reconciled totals and unexplained variance ____________________
- Public claims, disabled providers, privacy and historical duplicate review ____________________
- Exceptions, resolution owner, retest date and independent signature ____________________

## Reproduce

Run python scripts/check_postgres.py --billing-review with the project virtual environment and PostgreSQL tools on PATH. The runner uses a disposable loopback cluster. It does not send funds, provision a merchant connection or authorize a live trial. The portal tests use authenticated Django clients. The concurrent scenario uses two database connections. The time-boundary assertions use the configured grace and expiry policy of this fixture only.

## Observed results

- Initial 56 tests passed in 77.02 s. The separate direct-service regression then reproduced two refund records for the same reference with different surrounding spaces. The web form already trims input. The service now trims, validates and uppercases before lookup and validates decimal precision. No historical rows changed. Review older noncanonical references independently.
- Final 57 tests passed in 72.10 s. No migration drift or Django check errors. Runs overlap. No browser, actual bank or mobile statement, or external reviewer involved.
- The two verified invoices collected 104.95 and 99.95. One 5.00 refund yielded 199.90 net and zero outstanding. One rejection, one new subscription and one renewal were counted. Prepayment did not accelerate coverage. MRR changed from 0 to 89.95 to 99.95 at the correct boundaries. Grace allowed writes, expiry allowed reading only. Both invoices and all three submissions remained. No tenant journal transfers appeared.
- Two simultaneous approvals for one bank reference produced one paid term and one verification audit. The other business retained an open invoice and pending claim. The normalized refund retry generated one audit. Invalid references, excess precision, non-finite and conflicting amounts were rejected.
- F02 remains open pending independent statement comparison and confirmation of published commercial claims. No live release approval.
