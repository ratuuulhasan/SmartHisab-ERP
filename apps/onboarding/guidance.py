"""Bilingual presentation for the existing owner setup workflow."""
from apps.industry.policy import DINING, SERVICE, TRACE, visible
from apps.industry.templates import defaults
from .forms import tr


# Examples only. Units, tracking and all other writes remain in the original services.
GUIDES = {
    "general": ("General retail", "সাধারণ দোকান",
                "Use a unique code for each item. Keep the same unit when buying and counting stock.",
                "প্রতিটি পণ্যের আলাদা কোড রাখুন। কেনা আর মজুত গণনায় একই একক ব্যবহার করুন।"),
    "shoe": ("Shoe shop", "জুতার দোকান",
             "Give each size and colour a separate SKU. Count each pair as one selling unit.",
             "প্রতিটি সাইজ ও রঙের জন্য আলাদা পণ্য কোড দিন। এক জোড়াকে এক একক ধরে গুনুন।"),
    "clothing": ("Clothing", "পোশাকের দোকান",
                 "Separate sizes and colours. Count shirts by piece and fabric by metre.",
                 "সাইজ ও রং আলাদা রাখুন। শার্ট গুনুন পিসে, কাপড় মাপুন মিটারে।"),
    "grocery": ("Grocery", "মুদি দোকান",
                "Weigh loose goods in kilograms. Use litres for liquids and pieces for packets.",
                "খোলা চাল কেজিতে, তেল লিটারে আর প্যাকেট পিস হিসেবে লিখুন।"),
    "super_shop": ("Super shop", "সুপার শপ",
                   "Check each barcode. Keep different pack sizes separate when counting stock.",
                   "বারকোড মিলিয়ে নিন। ভিন্ন মাপের প্যাকেট আলাদা করে গুনুন।"),
    "cosmetics": ("Cosmetics", "প্রসাধনীর দোকান",
                  "Use a separate code for each shade and pack size. Check expiry dates before sale.",
                  "প্রতিটি শেড ও প্যাকেটের মাপে আলাদা কোড দিন। বিক্রির আগে মেয়াদ দেখুন।"),
    "electronics": ("Electronics", "ইলেকট্রনিকসের দোকান",
                    "Separate models by code. Check serial numbers and warranty terms on receipt.",
                    "প্রতিটি মডেল আলাদা কোডে রাখুন। মাল নেওয়ার সময় সিরিয়াল ও ওয়ারেন্টির শর্ত মিলিয়ে নিন।"),
    "mobile": ("Mobile phones", "মোবাইলের দোকান",
               "Separate storage sizes and colours. Check the IMEI on each phone against its box.",
               "স্টোরেজ ও রং অনুযায়ী পণ্য আলাদা করুন। প্রতিটি ফোনের আইএমইআই বাক্সের সঙ্গে মেলান।"),
    "pharmacy": ("Pharmacy", "ফার্মেসি",
                 "Separate strengths and pack sizes. Check the batch and expiry before counting.",
                 "মাত্রা ও প্যাকেটের মাপ আলাদা রাখুন। গোনার আগে ব্যাচ ও মেয়াদ দেখুন।"),
    "restaurant": ("Restaurant", "রেস্তোরাঁ",
                   "Use separate codes for menu items and ingredients. Keep portion sizes clear.",
                   "খাবার ও কাঁচামালের আলাদা কোড রাখুন। পরিবেশনের পরিমাণ স্পষ্ট লিখুন।"),
    "wholesale": ("Wholesale", "পাইকারি ব্যবসা",
                  "Check how many pieces are in a carton before entering quantities or prices.",
                  "দাম বা পরিমাণ লেখার আগে কার্টনে কত পিস আছে দেখুন।"),
    "hardware": ("Hardware", "হার্ডওয়্যারের দোকান",
                 "Distinguish sizes and units. Check whether an item is priced by piece or length.",
                 "মাপ ও একক আলাদা রাখুন। দাম পিসে নাকি দৈর্ঘ্য অনুযায়ী তা দেখে নিন।"),
    "furniture": ("Furniture", "আসবাবের দোকান",
                  "Use distinct codes for each model, finish and size. Count sets consistently.",
                  "মডেল, ফিনিশ ও মাপ অনুযায়ী কোড দিন। সেট হিসেবে বিক্রি করলে সেট হিসেবেই গুনুন।"),
    "mixed": ("Mixed business", "একাধিক ধরনের ব্যবসা",
              "Start with one product group. Check units before adding the next group.",
              "এক ধরনের পণ্য দিয়ে শুরু করুন। পরের ধরন যোগ করার আগে একক মিলিয়ে নিন।"),
}

TOOLS = {
    TRACE: ("Stock tracking", "পণ্য অনুসরণ"),
    SERVICE: ("Warranty and repairs", "ওয়ারেন্টি ও মেরামত"),
    DINING: ("Tables and kitchen orders", "টেবিল ও রান্নাঘরের অর্ডার"),
}


def guide(kind):
    en, bn, tip, local_tip = GUIDES.get(kind, GUIDES["general"])
    return {"name": tr(en, bn), "tip": tr(tip, local_tip)}


def previews(ctx, terms, field):
    choices = []
    cards = []
    for key, label in field.choices:
        if key == "keep":
            item = {"name": label, "tip": tr("Retain the current profile and units.",
                                             "বর্তমান ধরন ও একক যেমন আছে তেমনই রাখুন।")}
            modules = visible(ctx)
        else:
            item = guide(key)
            modules = defaults(key, terms.term.edition.features)["modules"]
        choices.append((key, item["name"]))
        cards.append(dict(item, key=key, tools=[tr(*name) for k, name in TOOLS.items() if k in modules]))
    field.widget.choices = choices
    return cards
