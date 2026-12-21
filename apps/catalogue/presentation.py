"""Localize fixed form text only. Keep tenant-entered choices untouched."""
from django import forms
from django.utils.translation import get_language


BANGLA = {
    "Name": "নাম",
    "Name, SKU or barcode": "পণ্যের নাম, কোড বা বারকোড",
    "Kind": "পণ্যের ধরন",
    "Category": "বিভাগ",
    "Brand": "ব্র্যান্ড",
    "Group": "দামের তালিকা",
    "Quantity": "পরিমাণ",
    "Status": "অবস্থা",
    "All types": "সব ধরনের পণ্য",
    "Simple": "সাধারণ পণ্য",
    "Variable": "সাইজ বা রং আছে",
    "Service": "সেবা",
    "Combo": "একসঙ্গে বিক্রির প্যাকেজ",
    "Active": "চালু",
    "Archived": "বন্ধ",
    "All": "সব",
    "Unit": "একক",
    "Sku": "পণ্যের কোড (SKU)",
    "Barcode": "বারকোড",
    "Options": "সাইজ, রং বা অন্যান্য বৈশিষ্ট্য",
    "Retail": "বিক্রির দাম",
    "Minimum": "সর্বনিম্ন বিক্রির দাম",
    "Cost": "কেনা দাম",
    "Components": "প্যাকেজের পণ্য",
    "Confirm": "নিশ্চিত করুন",
    "Remove this product image": "এই ছবিটি সরিয়ে দিন",
    "Source": "যে একক থেকে",
    "Target": "যে এককে নেবেন",
    "Scope": "কোন শাখায়",
    "Min quantity": "ন্যূনতম পরিমাণ",
    "Starts": "শুরুর তারিখ",
    "End date (exclusive)": "যেদিন থেকে দাম আর প্রযোজ্য নয়",
    "Amount": "দাম",
    "Image": "ছবি",
    "Image description": "ছবির বর্ণনা",
    "Variants": "যেসব পণ্যের লেবেল ছাপবেন",
    "Style": "কোডের ধরন",
    "Layout": "কাগজের ধরন",
    "Copies": "প্রতিটি লেবেলের কপি",
    "Attribute": "বৈশিষ্ট্য",
    "Dimension": "কীভাবে মাপেন",
    "Base unit": "মূল একক",
    "Factor": "এককে কত গুণ",
    "Count": "সংখ্যা",
    "Mass": "ওজন",
    "Volume": "আয়তন",
    "Length": "দৈর্ঘ্য",
    "Time": "সময়",
    "Area": "ক্ষেত্রফল",
    "Active branch": "বর্তমান শাখা",
    "All branches": "সব শাখা",
    "A4 sheet": "এ৪ কাগজ",
    "Thermal label (58 mm roll)": "থার্মাল লেবেল (৫৮ মিমি রোল)",
    "Leave blank to use the SKU.": "ফাঁকা রাখলে পণ্যের কোডই বারকোড হবে।",
    "Choose one value per attribute for a variable product.": "প্রতিটি বৈশিষ্ট্য থেকে একটি করে বাছুন। যেমন সাইজ ৪২ ও রং কালো।",
    "Number of base units per unit. Use 1 for a base unit.": "এক এককে কতটি মূল একক আছে লিখুন। মূল এককের জন্য ১ লিখুন।",
    "For combos, enter one component per line as SKU,quantity in its product unit.": "প্যাকেজের প্রতিটি পণ্য আলাদা লাইনে কোড,পরিমাণ লিখুন। যেমন SH42,2",
    "Create product and first variant": "নতুন পণ্য ও প্রথম ধরন যোগ করুন",
    "Edit product": "পণ্য সম্পাদনা",
    "Add variant": "সাইজ বা রং যোগ করুন",
    "Edit variant": "পণ্যের ধরন সম্পাদনা",
    "Add price rule": "বিশেষ দাম ঠিক করুন",
    "Edit price rule": "দামের নিয়ম সম্পাদনা",
    "Add product image": "পণ্যের ছবি যোগ করুন",
    "Remove product image": "পণ্যের ছবি সরান",
    "Edit combo components": "প্যাকেজের পণ্য বদলান",
    "Print labels": "লেবেল ছাপুন",
    "Preview labels": "লেবেল দেখে নিন",
    "Save": "সংরক্ষণ করুন",
    "Option": "বৈশিষ্ট্যের মান",
    "Add category": "বিভাগ যোগ করুন",
    "Add brand": "ব্র্যান্ড যোগ করুন",
    "Add unit": "একক যোগ করুন",
    "Add attribute": "বৈশিষ্ট্য যোগ করুন",
    "Add option": "বৈশিষ্ট্যের মান যোগ করুন",
    "Add group": "দামের তালিকা যোগ করুন",
}


def label(text):
    if get_language() == "bn":
        return BANGLA.get(text, text)
    return text


def present(form):
    for name, field in form.fields.items():
        bound = form[name]
        bound.label = field.label = label(bound.label)
        bound.help_text = field.help_text = label(field.help_text)
        if isinstance(field, forms.ChoiceField) and not isinstance(field, forms.ModelChoiceField):
            field.choices = [(value, label(text)) for value, text in field.choices]
    return form
