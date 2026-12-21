"""Workspace presentation only. Never grant access from role names or these groups."""
from django.forms import CheckboxSelectMultiple
from django.utils.translation import get_language

GROUPS = (
    (("pos",), "Checkout and shifts", "বিক্রি ও ক্যাশ"),
    (("product",), "Products and prices", "পণ্য ও দাম"),
    (("trade", "purchase", "contact", "stock"), "Purchases, stock and people", "কেনাকাটা, মজুত ও পরিচিতি"),
    (("correct",), "Returns and stock changes", "ফেরত ও মজুত পরিবর্তন"),
    (("books",), "Accounts and reports", "হিসাব ও রিপোর্ট"),
    (("branch", "warehouse"), "Branches and warehouses", "শাখা ও গুদাম"),
    (("workforce", "payroll", "commissions"), "Employees and pay", "কর্মী ও বেতন"),
    (("crm", "messaging", "rewards", "public_catalogue"), "Customers and offers", "ক্রেতা ও অফার"),
    (("industry", "manufacturing", "integrations"), "Specialized operations", "বিশেষ কাজ ও সংযোগ"),
)
BN = {
    "pos.print": "নিজের বিক্রির রসিদ দেখুন ও প্রিন্ট করুন",
    "pos.sell": "নিজের ক্যাশ শিফট চালান ও বিক্রি করুন",
    "pos.review": "অন্য ক্যাশিয়ারের শিফটের অমিল যাচাই করুন",
    "pos.setup": "ক্যাশ কাউন্টার ও পণ্যের কর ঠিক করুন",
    "pos.discount": "বিক্রিতে ছাড় দিন",
    "pos.credit": "বাকিতে বিক্রি করুন",
    "product.view": "পণ্য ও বিক্রির দাম দেখুন",
    "product.edit": "পণ্য ও ক্যাটালগের সেটিংস বদলান",
    "product.cost": "কেনার দাম দেখুন ও বদলান",
    "product.price": "বিক্রির দামের নিয়ম ঠিক করুন",
    "product.label": "পণ্যের লেবেল প্রিন্ট করুন",
    "product.import": "পণ্যের ফাইলের নমুনা নামান ও যাচাই করুন",
    "trade.view": "শাখার মজুত, খরচ ও ক্রেতা-সরবরাহকারীর হিসাব দেখুন",
    "trade.reverse": "মজুত ও দেনার হিসাব বিপরীত এন্ট্রি দিয়ে বাতিল করুন",
    "contact.edit": "ক্রেতা, সরবরাহকারী ও বাকির সীমা বদলান",
    "stock.open": "শুরুর মজুত ও বাকি লিখুন",
    "purchase.order": "মাল কেনার অর্ডার দিন",
    "purchase.receive": "অর্ডারের মাল বুঝে নিন",
    "purchase.pay": "সরবরাহকারীকে দেওয়া টাকা লিখুন",
    "correct.request": "মজুত বদল ও ফেরতের অনুরোধ করুন",
    "correct.approve": "মজুত বদল ও ফেরতের অনুরোধ গ্রহণ বা বাতিল করুন",
    "correct.post": "অনুমোদিত ফেরত চূড়ান্ত করুন, মাল পাঠান ও নিন",
    "books.view": "শাখার হিসাব ও রিপোর্ট দেখুন",
    "books.export": "আর্থিক রিপোর্ট নামান ও প্রিন্ট করুন",
    "books.post": "হিসাব লিখুন ও বিপরীত এন্ট্রি দিয়ে বাতিল করুন",
    "books.bank": "ব্যাংকের বিবরণী মেলান",
    "branch.create": "শাখা খুলুন",
    "branch.edit": "অনুমোদিত শাখার নাম বদলান",
    "warehouse.view": "গুদাম দেখুন",
    "warehouse.create": "গুদাম যোগ করুন",
    "warehouse.edit": "গুদামের নাম বদলান",
    "workforce.manage": "কর্মী, লক্ষ্য ও হাজিরা পরিচালনা করুন",
    "payroll.prepare": "মাসিক বেতনের হিসাব তৈরি করুন",
    "payroll.approve": "বেতনের হিসাব যাচাই ও অনুমোদন করুন",
    "commissions.manage": "কর্মীর কমিশন ঠিক করুন",
    "crm.manage": "ক্রেতার তথ্য, সম্মতি ও আগ্রহী ক্রেতাদের তালিকা দেখভাল করুন",
    "rewards.manage": "পুরস্কার ও অফার ঠিক করুন",
    "rewards.post": "গিফট কার্ড দিন ও পুরস্কার ব্যবহারের হিসাব রাখুন",
    "messaging.send": "বার্তার নমুনা ও পাঠানোর সময় ঠিক করুন",
    "public_catalogue.publish": "ক্যাটালগে পণ্যের তথ্য প্রকাশ করুন",
    "industry.setup": "ব্যবসার ধরন অনুযায়ী সুবিধা চালু করুন",
    "industry.trace": "চিহ্নিত পণ্যের মজুতের ইতিহাস দেখুন",
    "industry.service": "ওয়ারেন্টি ও মেরামতের কাজ পরিচালনা করুন",
    "industry.dining": "টেবিল ও রান্নাঘরের অর্ডার পরিচালনা করুন",
    "integrations.manage": "শাখার বাইরের সংযোগ ও হিসাব মেলান",
    "manufacturing.post": "কাঁচামালের তালিকা তৈরি ও উৎপাদন নথিভুক্ত করুন",
}


def team_editor(form, action, target):
    """Keep all bound choices, including invalid submissions and disabled fields."""
    data = {"form": form, "action": action, "editing": bool(target)}
    if action == "member":
        for name in ("branches", "warehouses"):
            field = form.fields.get(name)
            if field and not field.widget.is_hidden:
                field.widget = CheckboxSelectMultiple(choices=field.choices)
        return data
    bn = get_language() == "bn"
    groups = {local if bn else en: [] for _, en, local in GROUPS}
    for choice in form["grants"]:
        code = str(choice.data["value"])
        prefix = code.split(".")[0]
        heading = next((local if bn else en for keys, en, local in GROUPS if prefix in keys),
                       "অন্যান্য" if bn else "Other")
        label = BN.get(code, choice.choice_label) if bn else choice.choice_label
        groups.setdefault(heading, []).append((choice, label))
    data["groups"] = {key: items for key, items in groups.items() if items}
    return data
