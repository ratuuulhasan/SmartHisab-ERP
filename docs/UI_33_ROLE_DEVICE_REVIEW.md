# UI-33.37 · Role and device checks

30 December 2026 · Baseline 2640f58 · F13 and F14 partial. Pilot HOLD. Commercial release NOT READY.

## হাতে পরীক্ষার ধাপ

শুধু [আলাদা পরীক্ষার দোকান](UI_33_DEVICE_SESSION.md) ব্যবহার করুন। কর্মীদের পরীক্ষা করতে অনুমোদিত পরীক্ষার পরিবেশে আগে থেকেই আলাদা ভূমিকা ও নমুনা লেনদেন লাগবে। মালিকের ব্যক্তিগত অ্যাকাউন্ট বা পাসওয়ার্ড ভাগ করবেন না।

|ভূমিকা|কী করবেন|কী মিলিয়ে দেখবেন|
|---|---|---|
|মালিক|প্রথম বিক্রির পর একই রসিদ আবার খুলুন।|রসিদের নম্বর, স্টক ও নগদ অপরিবর্তিত। মাপ বদলালে নতুন বিক্রি হবে না।|
|ক্যাশিয়ার|শাখা বেছে ‘আমার কাজ’ থেকে ‘বিক্রি’ খুলুন। সাইজ ও রং মিলিয়ে পণ্য বাছুন।|নিজের শাখার ক্যাশ খুলবে। আংশিক টাকা নিলে বাকি ঠিক থাকবে। অন্য দোকানের তথ্য বা প্ল্যাটফর্মের অপশন আসবে না।|
|ফেরত অনুমোদনকারী|বাংলায় ‘আমার কাজ’ থেকে ‘ফেরত ও স্থানান্তর’ খুলুন। তালিকায় আগের অনুরোধ বাছুন। ভাষা বদলান।|অনুরোধ নম্বর বদলাবে না। অনুমোদন ও হিসাবভুক্ত করার আগে পরিমাণ যাচাই করুন। শুধু এই দায়িত্ব থাকলে বিক্রি বা বিলিং খোলা যাবে না।|

Use the [physical device sheet](UI_33_DEVICE_ACCEPTANCE.md) and [equipment checks](UI_33_DEVICE_CHECKS.md) privately. Record the build, role, language, device, viewport, actual browser, assistance needed, observed result and evidence ID. Leave unobserved cases blank. Never expose the local rehearsal server to a network.

## Automated evidence

- With PostgreSQL tools on PATH, run `python scripts/check_postgres.py --device-ui`. 40 passed in 42.78 s including receipt, history, POS, onboarding, warehouse and language tests.
- Run `python -m scripts.ui_inventory --check`. Matched 1,587 static candidates, 148 routes, 30 API routes, 121 models and 104 literal URL names. The two dynamic URL tags are CMS header and footer destinations in templates/website/base.html. Static references cannot establish that every control works.
- Set CHROME_BIN to installed Chrome and CHROME_SUITE_TIMEOUT to 420 seconds. Run `python scripts/check_postgres.py --browser` separately with the existing Node QA environment. 78 Chrome checkpoints passed. Synthetic owner close reconciled one receipt, two remaining units worth BDT 1,600, cash BDT 1,200 and gross profit BDT 400.
- At 768 × 1024, the cashier used the assigned POS task tile. A restricted returns supervisor tapped the Bangla task tile, opened the original request from the list and switched back to English before approval and posting. The resulting credit note was BDT 19.95. The supervisor fixture represents two correction grants only. Other manager configurations require separate checks.
- Chrome emulated narrow through desktop layouts, touch, keyboard and print media. Checked 58 mm, 80 mm and A4 PDF output and rendered label decoding. No physical printer, scanner, Android browser, external monitor or novice user was tested. Other browsers, exhaustive grant combinations and all production data permutations remain unverified.
- Run `python scripts/check_postgres.py --navigation-ui`. 88 passed in 52.82 s, including both languages for published header and footer destinations and all four sidebar fixtures. Supervisor POS access returned 403. Both staff fixtures were denied owner billing. Both PostgreSQL suites reported clean Django checks and no migration drift. The suites overlap and must not be summed as unique tests.
- No production application defect was reproduced in these cases. Only tests and documentation changed. Physical results and independent observations are still required.
