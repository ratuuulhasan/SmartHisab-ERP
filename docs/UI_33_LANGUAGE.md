# UI-33.8 · Validation and language changes

UI-33.15 extends protection to manual card deposits, wallet verification and correction actions. See the [Bangla test steps and physical evidence record](UI_33_DEVICE_CHECKS.md).

The language control uses Django's existing language cookie and return URL. No API error fields, model values, grants, amounts, transaction keys or posting behavior changed. Translate messages only while presenting a response. Keep SKU, quantity and user text intact. Template escaping and textContent protect dynamic values. Bangla POS has a generic retry prompt for unmapped English validation. It cannot diagnose every future server response.

## দোকানে ব্যবহার

ওপরের বাংলা বা English বোতাম দিয়ে ভাষা বদলান। কার্টে পণ্য থাকলে আগে কার্ট সংরক্ষণ করুন বা বিক্রি শেষ করুন। বাকি আদায়, শিফট বা মজুত সংশোধনের ঘরে তথ্য লেখার পর ভাষা বদলালে সতর্কবার্তা আসবে। লেখা রাখতে বাতিল করুন। ভাষা বদলাতে সম্মতি দিলে অসম্পূর্ণ তথ্য মুছে যাবে।

## Scope

- POS register, shift, due collection, wallet and other data-action forms track edited fields. A cart or in-flight action retains its existing stricter guard. Correction entry forms also warn before discarding edits. This is a warning on the app language button, not automatic draft storage or a browser navigation lock.
- POS and shop error presentation covers selected payment, discount, stock, batch, serial, period, count, exchange and refund messages. Browser-native prompts and confirmation button captions follow the browser or device language.
- There is no change to public marketing language URLs, email templates, source product names or operator settings. No new packages or migration.

## Reproduction

Use python scripts/check_postgres.py --language-ui and python scripts/check_browser.py with PostgreSQL tools in PATH and CHROME_BIN set. Run python -m scripts.ui_inventory --check. Browser viewport emulation does not certify physical phones.

## Physical acceptance still required

Use an isolated test shop. On an Android phone and a shop laptop check the navbar, keyboard input, wrapping and focus in both languages. At POS enter a due amount and cancel a language switch. Verify the amount remains. Clear it, switch languages, scan an unknown barcode and try an existing register name. In a stock adjustment enter a reason and cancel a switch. Then deliberately discard a synthetic draft. Verify no payment or inventory change. Record device, browser, language, outcome and redacted evidence. Do not enter real customer data or credentials.

UI-33-08 · 2026-12-26 · Local bilingual validation and language-switch guards. PostgreSQL 84 passed in 89.18s, Django check clean and no migration drift. Chrome first timed out at 240s waiting for the confirmation. Enabled Page events earlier in the probe and passed 67 checkpoints including 360px Bangla due collection and English adjustment cancellation. Inventory 1545 controls, 146 routes, 121 models. 38.3 remains partial pending physical devices. Release NOT READY.
