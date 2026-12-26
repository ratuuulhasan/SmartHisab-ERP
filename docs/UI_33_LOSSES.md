# UI-33.6 · Stock losses

Use the existing immutable Request.payload for optional loss_kind (damage or expiry). Keep reason as the mandatory note. No schema, permission or historical data change. Require negative stock adjustments only and no cost override. Require explicit identifiers for tracked losses. Expiry requires a recorded batch date strictly before the local day, consistent with sale eligibility. Check stock in the selected warehouse at submission and again at posting. Use correct.request, a different correct.approve reviewer and correct.post. Keep period locks and existing stock issue cost. Verify trace quantities, inventory value, Stock loss debit, Stock credit, branch restrictions, rejection and retries. Never infer a category from old free text.

## Shop procedure

1. Open Stock adjustment from the corrections list. Select Damaged stock for physical damage or Expired stock for a batch past its saved expiry date. Use Other adjustment for ordinary corrections. Keep categories separate.
2. Add a short explanation, choose the warehouse and product, and enter -2 to remove two units. Leave unit cost empty. For tracked stock give each identifier on a separate line with positive quantities, for example A | LOT1 | 2. No automatic batch selection applies to classified losses.
3. A second authorized person checks the warehouse, identifiers, quantity and note. Reject incorrect requests and create a new one. Approval alone does not remove goods. Posting rechecks availability. If another movement has consumed a lot, cancel the stale request and recount.
4. Check Damage and expiry reasons for signed reductions, damaged returns and a separate positive cost summary by type. Do not add the summary to its own detail lines. The summary covers reductions from adjustments and counts only. It excludes increases, returns and transfers. The value uses the warehouse moving average at posting, not the batch purchase price.

## দোকানে ব্যবহার

মজুত সমন্বয় থেকে ‘পণ্য নষ্ট’ বা ‘মেয়াদ শেষ’ বাছুন। গুদাম ও পণ্য মিলিয়ে নিন। দুটি পণ্য বাদ দিতে -2 লিখুন। ব্যাচের ঘরে লিখুন A | LOT1 | 2। একক মূল্য খালি রাখুন। অন্য একজন অনুমোদন করার পর হিসাবভুক্ত করুন। ক্ষতির প্রতিবেদনে কারণভিত্তিক মোট খরচ দেখুন। একই ক্ষতি আবার গণনার ঘাটতি হিসেবে লিখবেন না।

## Checks

Run python scripts/check_postgres.py --stock-losses, python scripts/check_browser.py and python -m scripts.ui_inventory --check. Use PostgreSQL tools in PATH and CHROME_BIN for Chrome. Browser coverage checks adjustment choices. Django tests submit the loss form and exercise review and posting. No scheduled write-off, automatic inventory disposal or inferred historical categories.

UI-33-06 · 2026-12-26 · 22.3 verified locally. Damage and expiry adjustments use explicit tracked lots and existing approval, stock and journal controls. PostgreSQL 55 passed in 136.60s. Django check clean and no migration drift. Chrome 64 checkpoints including adjustment choices. UI inventory 1541 controls, 146 routes and 121 models. No migration. Release NOT READY.
