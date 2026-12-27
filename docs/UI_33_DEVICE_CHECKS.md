# UI-33.15 · ভাষা বদলের সময় দোকানের কাজ যাচাই

[লোকাল অনুশীলনের দোকান](UI_33_DEVICE_SESSION.md) প্রথম বিক্রির জন্য। নিচের কার্ড ও ওয়ালেট পরীক্ষার লেনদেন সেখানে আগে থেকে তৈরি নেই।

শুধু আলাদা পরীক্ষার দোকান ব্যবহার করুন। আসল গ্রাহকের তথ্য, পাসওয়ার্ড, পেমেন্ট নম্বর বা ব্যক্তিগত ছবি রাখবেন না। ফোনে 127.0.0.1 ব্যবহার করলে ফোনের নিজের সার্ভার খুলবে। অনুমোদিত পরীক্ষার সাইট ছাড়া দোকানের সার্ভার ইন্টারনেটে খুলবেন না।

## হাতে পরীক্ষা

১. বাংলা ও English দুই ভাষায় লগইন, মেনু, ভাষা আর থিম বোতাম দেখুন। ফোন ঘুরিয়ে দেখুন। বাংলা লেখা কাটা গেলে কোন পাতায় হয়েছে লিখুন।

২. ক্যাশিয়ার হিসেবে বাকি আদায়ে ১৫ লিখুন। ভাষা বদলানোর সময় বাতিল করুন। ১৫ থাকবে। কিবোর্ড সরিয়ে আবার একই ঘরে লিখতে পারবেন। কার্টে পণ্য থাকলে ভাষা বদল বন্ধ থাকবে। অজানা বারকোড আর পুরোনো কাউন্টারের নাম দিলে দুই ভাষায় কী বার্তা দেখায় মিলিয়ে নিন।

৩. পরীক্ষার দোকানে মালিক হিসেবে কার্ডের টাকা খুলুন। অপেক্ষমাণ রসিদের চার্জ ০.২৫ লিখুন। ভাষা বদল বাতিল করলে লেখা থাকবে। আবার ভাষা বদলে এবার সম্মতি দিন। চার্জ মুছে যাবে, জমা হবে না। বাংলা পাতায় যাচাইয়ের ঘরে টিক দিয়ে ভাষা বদল বাতিল করলে টিক থাকবে। শেষে টিক তুলে নিন।

৪. ওয়ালেট যাচাই ও পণ্য ফেরতের পেজে টিক দিয়ে এবং মজুত সংশোধনে কারণ লিখে একইভাবে বাতিল করুন। জমা, অনুমোদন বা ফেরতের বোতাম চাপবেন না। হিসাব, মজুত ও অনুরোধের অবস্থা আগের মতোই আছে কি না দেখুন।

৫. ল্যাপটপে Tab, Shift+Tab আর Enter দিয়ে একই কাজ করুন। সতর্কবার্তা বাতিল করলে দেখা যাচ্ছে এমন সর্বশেষ পরিবর্তিত ঘরে ফোকাস ফিরবে। ভাষা বদলে ফর্ম ছাড়ার সম্মতি দিলে তথ্য আর থাকবে না।

## Evidence record

| Device | OS and browser | Touch or keyboard | English and Bangla | Ledger / stock unchanged | Outcome |
|---|---|---|---|---|---|
| Physical Android | — | — | — | — | Pending |
| Physical shop laptop | — | — | — | — | Pending |

For each failure record the step number, browser version, selected language, expected result, actual result and redacted evidence. No identifiers are needed. A failed or missing device check keeps 38.3 open.

## Local coverage

Run `python scripts/check_postgres.py --language-ui` and `python scripts/check_postgres.py --browser` separately with the local PostgreSQL tools and Chrome. The test browser uses synthetic shop data. Viewport sizing and injected touch events do not measure Android keyboard behavior or confirm physical usability. The language warning guards the application's switcher only. It does not store inputs or intercept browser refresh.

## Evidence · 2026-12-27

Disposable PostgreSQL passed 92 tests in 120.51s. Django checks and migration drift checks were clean. Switching between Bangla and English left the approved return unchanged and BDT 10 pending, with no new bank deposit or posting. Checked card and wallet validation translations and guarded review forms. The refreshed inventory passed with 1587 controls, 148 routes and 121 models.

The browser fixture signs in as the shoe shop cashier, records a synthetic BDT 25 sale with 5 cash, 5 card and 15 due, then uses the shop owner's login. At 360px a touch edit of 0.25 survives cancellation. Discarding it opens Bangla with a blank fee. At 1366px keyboard cancellation returns focus to the checked confirmation. Clearing that checkbox and switching back leaves settlement history empty. The initial keyboard probe encoded Enter incorrectly. After correcting it the new scenario passed, then the next public menu test inherited desktop width. The harness now restores the mobile viewport explicitly.

The final Chrome run passed all 73 checkpoints with the viewport reset. No physical device result was provided.
