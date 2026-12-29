# UI-33.25 · নিজে পরীক্ষা করার আলাদা দোকান

UI-33.30 · প্রথম বিক্রির পরে [রসিদের মাপ ও ডিভাইসের পরীক্ষা](UI_33_DEVICE_ACCEPTANCE.md) করুন। নতুন করে বিক্রি দেবেন না।

## যিনি পরীক্ষা পরিচালনা করবেন

এই সেশনটি একই কম্পিউটারে একবারে একজনের জন্য। প্রথমে নিজে মহড়া দিন। পরে নতুন ব্যবহারকারীর জন্য আবার নতুন সেশন চালাবেন। আসল দোকান, ব্যক্তিগত তথ্য বা আসল লেনদেন ব্যবহার করবেন না।

১. প্রকল্পের ফোল্ডারে PowerShell খুলুন। এই কম্পিউটারের PostgreSQL 19 এবং প্রকল্পের Python পরিবেশ ব্যবহার করুন।

```powershell
$env:PATH="C:\Program Files\PostgreSQL\19\bin;$env:PATH"
.\.venv\Scripts\python.exe scripts/check_postgres.py --owner-session
```

২. টার্মিনাল খোলা রাখুন। **TEST ONLY** লেখা লাইনের সম্পূর্ণ লিংকটি নতুন Incognito উইন্ডোতে খুলুন। প্রতিবার পোর্ট বদলাতে পারে। **Browser trial** না দেখলে থামুন। ট্রায়ালের দাম পরীক্ষার জন্য। টাকা পাঠাবেন না।

৩. নিবন্ধনে দোকানের নাম দিন **Practice Shoes**, ইমেইল **trial@example.invalid**, ফোন **01712345678**। নতুন অস্থায়ী পাসওয়ার্ড ব্যবহার করুন। ইমেইল কোড চাইলে টার্মিনালে `code` লিখে Enter চাপুন। আট অঙ্কের কোডটি একই ব্রাউজারে দিন। কোড, পাসওয়ার্ড বা স্ক্রিনশট কাউকে পাঠাবেন না। মেইল ও এসএমএস বাইরে যায় না।

৪. দোকানের ধরন জুতার দোকান রাখুন। [প্রথম ব্যবহারকারীর কাজ ও পর্যবেক্ষণ ফর্ম](UI_33_FIRST_OWNER.md) থেকে শুধু কাজটি দেখান। এক ধরনের পণ্যের কোড **FIRST-42** দিন। সেটআপের পণ্য ও প্রারম্ভিক মজুত ধাপ দুটি সম্পন্ন করে শেষ ধাপ পর্যন্ত যান। মাঝপথে বিরতি নিলে টার্মিনাল বন্ধ করবেন না।

৫. ব্যবহারকারী নিজের ফল জানালে টার্মিনালে `check` লিখুন। এটি শুধু তথ্য পড়ে। একবারই বিক্রি হবে। একই পরীক্ষা মেলাতে আবার বিক্রি দেবেন না। অমিল হলে কোথায় আটকে গেছেন লিখে রাখুন। শেষে ব্যক্তিগত উইন্ডো বন্ধ করে `quit` লিখুন। সার্ভার থামা পর্যন্ত অপেক্ষা করুন। পরের বার নতুন ডেটাবেস তৈরি হবে।

## পর্যবেক্ষকের হিসাব

৩ জোড়া × ৮০০ টাকা = ২,৪০০ টাকার শুরুর মজুত। শুরুর নগদ শূন্য। ১ জোড়া ১,২০০ টাকায় নগদ বিক্রির পর একটি রসিদ, বাকি শূন্য, হাতে ১,২০০ টাকা, অবশিষ্ট ২ জোড়ার মূল্য ১,৬০০ টাকা এবং মোট লাভ ৪০০ টাকা। অন্য কোড বা ভিন্ন লেনদেনে এই নির্দিষ্ট পরীক্ষা মিলবে না। হিসাব মিললেও ব্যবহারকারী সাহায্য ছাড়া কাজ করতে পেরেছেন কি না আলাদা লিখুন।

## যেসব পরীক্ষা বাকি থাকবে

- ল্যাপটপ ও ডেস্কটপে আলাদাভাবে ব্রাউজার, ভাষা, সময়, ভুল ও সহায়তার ধাপ লিখুন। একই ব্যক্তির দ্বিতীয় চেষ্টা প্রথম ব্যবহারের ফল হিসেবে গুনবেন না।
- ফোনে কম্পিউটারের 127.0.0.1 খুলবে না। অনুমোদিত বিচ্ছিন্ন পরীক্ষার পরিবেশ পেলে Android-এ [ডিভাইসের কাজগুলো](UI_33_DEVICE_CHECKS.md) করুন। এই সার্ভার ইন্টারনেট বা LAN-এ খুলবেন না। কার্ড ও ওয়ালেটের অনুশীলনের জন্য আলাদা প্রস্তুত লেনদেন লাগবে। এই নতুন দোকানে সেগুলো নেই।
- D.3 ও 38.3 খোলা আছে। কোনো অংশগ্রহণকারী বা বাস্তব ডিভাইসের ফল এখনো নথিভুক্ত হয়নি।

## Local verification · 28 December 2026

- `python scripts/check_postgres.py --setup-ui` passed 59 tests in 109.86 seconds. Django reported no system check issues and no migration drift.
- Two scripted loopback HTTP sessions using separate fresh databases exercised English and Bangla. Both loaded pricing, checked the empty mailbox, submitted synthetic registration with CSRF, retrieved a local code, verified the new account, detected an incomplete sale and exited cleanly with `quit`. The first English test driver initially expected the inbox response on the very next output line. Reading the command prompt explicitly fixed that assertion. No real participant or SMS delivery was involved.
- Separate `python scripts/check_postgres.py --browser` run passed 74 Chrome checkpoints including touch and keyboard language switching. The shared first-sale verifier confirmed one receipt, two pairs worth BDT 1,600, BDT 1,200 cash and BDT 400 gross profit. Only the automated browser completed the sale.
