# UI-33.9 · Guided product and stock setup

Use saved Progress and existing catalogue and purchasing services. No new models, migration or permissions. A setup version in a link identifies a navigation context only. Recheck the selected owner, branch, saved warehouse, current step and plan. Resolve the return destination from workspace:setup. Never accept a supplied destination or auto-confirm progress. Keep direct module access unchanged.

Acceptance requires a product and opening entry round trip, explicit confirmation, negative tests for wrong warehouse and stale progress, no automatic posting, no duplicate movements and bilingual return navigation. A human owner needs to repeat this on a test shop for final D.3 acceptance.

## দোকান সাজানোর ধাপ

- ৯ নম্বর ধাপে পণ্য যোগ করুন। পণ্যের নাম ও কোড মিলিয়ে ‘সেটআপে ফিরুন’ চাপুন। তারপর ‘নিশ্চিত করে এগিয়ে যান’ চাপুন। পণ্য তৈরি করলে মজুত বাড়ে না।
- ১০ নম্বর ধাপে গুদামের নাম দেখুন। আগে মজুত লেখা থাকলে আর যোগ করবেন না। নতুন পণ্যের জন্য হাতে থাকা পরিমাণ ও প্রতি এককের কেনা দাম দিন। হিসাবভুক্ত করার পর নথি মিলিয়ে সেটআপে ফিরুন।
- ১১ নম্বর ধাপে দায়িত্ব তৈরি করে কর্মীকে শাখা ও গুদামের অনুমতি দিন। একা কাজ করলে পরে করতে পারবেন।
- ১২ নম্বর ধাপের নির্দেশিকা পড়ে শেষ করুন। আসল দোকানে অনুশীলনের জন্য বিক্রি করবেন না।

## Operating notes

The setup marker is a version, never a return URL. The opening form launched from setup shows only the saved warehouse. A mismatched warehouse or stale guided opening is denied. Return to Home and reopen the current step if progress changed. Ordinary module URLs keep their existing behavior. Saved work is independent of the confirmation checklist. Existing active variants or positive stock movements may already satisfy the step, including earlier receipts. Check the real product and warehouse before entering anything again.

Run python scripts/check_postgres.py --setup-ui, python scripts/check_browser.py and python -m scripts.ui_inventory --check. Use the existing disposable PostgreSQL and Chrome configuration.

## Human acceptance pending

Ask a first-time owner to use a separate test business. Record language, device, where help was needed, whether they returned after adding a product and opening stock, whether quantity and value match, and whether they understood that checkout posts a real sale. Keep personal data out of notes. No real customer completion inferred from browser automation.

UI-33-09 · 2026-12-26 · Guided setup return verified locally. PostgreSQL 59 passed in 91.52s. Django check clean, no migration drift. Chrome 68 checkpoints including the Bangla product and opening round trip. Inventory 1550 controls, 146 routes, 121 models. D.3 remains partial until observed with a first-time owner. Release NOT READY.

UI-33.16 · [Same-owner checkout evidence and Bangla observation sheet](UI_33_FIRST_OWNER.md). Human acceptance remains pending.
