# UI-29 · ক্যাশিয়ারের হাতে পরীক্ষা / Cashier observation

**বাস্তব পরীক্ষা বাকি।** কোনো পরীক্ষকের ফল এখনো পাওয়া যায়নি। Chrome-এ কৃত্রিম টাচ ও কিবোর্ড পরীক্ষা আলাদা।

## পরীক্ষকের কাজ

শুরু করার আগে নিশ্চিত করুন এটি পরীক্ষার দোকান। নিজের বা ক্রেতার কোনো তথ্য দেবেন না। শুধু নমুনা টাকা ও পণ্য ব্যবহার করুন। প্রথমে নিজে চেষ্টা করুন। সাহায্য লাগলে কোথায় আটকে গেলেন বলুন।

১. কালো ৪২ সাইজের জুতা খুঁজুন। ছবিতে চাপ দিয়ে এক জোড়া নিন। খেয়াল করুন কিবোর্ড পণ্য ঢেকে দেয় কি না।

২. দুই জোড়া করে মোট দাম দেখুন। ক্রেতা এক জোড়া চাইলে আবার কমিয়ে দিন।

৩. পর্দা ঘুরিয়ে টাকা নেওয়ার জায়গায় যান। ক্রেতা ১০ টাকা দিলেন, বাকিটা পরে দেবেন। নমুনা ক্রেতা বেছে বাকি কত তা বলুন।

৪. একবার বিক্রি শেষ করুন। রসিদে পরিশোধ ও বাকি মিলিয়ে দেখুন।

৫. অন্য একটি পরীক্ষার বিক্রিতে বারকোড দিয়ে পণ্য যোগ করুন। পরের পণ্য নিতে আবার সার্চে চাপতে হচ্ছে কি না দেখুন।

## Facilitator

- Ask for consent. Use an isolated, empty test tenant with a test cashier, approved credit permissions, open shift, zero tax, no discounts and a named sample customer with sufficient credit. Seed two pairs of black size 42 at BDT 25 per pair. Use a separate barcode product for task 5. Keep external payments and messaging off.
- Offer the tasks above without interface hints. In English ask the cashier to find black shoes in size 42, change one pair to two and back, rotate, take BDT 10 on account, finish once, check the receipt and scan the next item. Stop on a live tenant, wrong variant, unexpected charge or uncertain submission. Check the sales list before retrying.
- Use a low-cost Android phone, iPhone and tablet when available. Repeat in both supported languages with appropriate readers. Observe keyboard obstruction, rotation, back navigation, scroll effort, readable labels and scanner focus. Record help, time and mistakes without identifying individuals. Never include credentials, QR codes or raw receipts.
- The local public [sample exercise](UI_23_SELF_TEST.md) is for practice only. It cannot validate authenticated cashier actions. Use an approved isolated device connection or HTTPS test site. Loopback on a phone points to that phone. Keep the development server private.
- Check totals independently. One pair 25, two 50, final 25. Collected 10, outstanding 15. Confirm one invoice, one remaining pair, one payment and a 15 increase in customer dues. Verify each barcode scan adds once. Use a fresh fixture for each participant.
- Any wrong amount, duplicate posting, unauthorized data or inaccessible payment control blocks acceptance. Record assistance separately. Retest failures on the same device after repair.

## Observation record · copy privately per run

| Build and date | Device / OS / browser | Language | Role | Task | Time | Help needed | Outcome and discrepancy |
|---|---|---|---|---|---|---|---|
| — | — | — | — | — | — | — | Pending |

Record reconciliation, scanner and receipt hardware separately. Only anonymized summaries belong in project progress. No staff or physical device sign-off is implied.
