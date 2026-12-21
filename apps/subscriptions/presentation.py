"""Owner-facing labels only. Billing decisions and validation live in the services."""
from django.utils.translation import get_language

from apps.accounting.templatetags.books_ui import ui
from .models import Feature


ACTIONS = {
    "preferences": ("Save billing preferences", "বিলের সেটিংস সংরক্ষণ করুন"),
    "schedule": ("Save invoice schedule", "বিল তৈরির সময় সংরক্ষণ করুন"),
    "cancellation": ("Request cancellation review", "বাতিলের আবেদন পাঠান"),
    "withdraw": ("Withdraw invoice", "বিল বাতিল করুন"),
    "renew": ("Request subscription invoice", "প্যাকেজের বিল নিন"),
    "ticket": ("Send support request", "সহায়তার অনুরোধ পাঠান"),
    "grant": ("Authorize summary access", "সারাংশ দেখার অনুমতি দিন"),
}

LABELS = {
    "name": "বিলে যে নাম থাকবে (ফাঁকা রাখলে ব্যবসার নাম)",
    "address": "বিলের ঠিকানা", "reminder_days": "কত দিন আগে মনে করিয়ে দেব",
    "email_reminders": "মালিকের ইমেইলেও মনে করিয়ে দিন",
    "price": "প্যাকেজ ও মেয়াদ", "coupon": "কুপন (ঐচ্ছিক)",
    "lead_days": "মেয়াদ শেষ হওয়ার কত দিন আগে বিল তৈরি হবে",
    "reason": "কারণ", "staff_email": "সহায়তাকারীর ইমেইল",
    "purpose": "অনুমতি দেওয়ার কারণ", "hours": "কত ঘণ্টা (১–২৪)",
    "subject": "বিষয়", "category": "অনুরোধের ধরন", "priority": "গুরুত্ব",
    "body": "বার্তা", "attachment": "ছবি (ঐচ্ছিক)", "method": "পেমেন্টের মাধ্যম",
    "reference": "লেনদেনের রেফারেন্স নম্বর", "amount": "টাকার পরিমাণ",
    "currency": "মুদ্রা", "evidence": "পেমেন্টের প্রমাণ (ঐচ্ছিক)",
}


def display_form(form, action):
    if get_language() != "bn":
        return form
    for key, field in form.fields.items():
        if key in LABELS:
            field.label = LABELS[key]
        if key == "confirm":
            field.label = ("এই অপরিশোধিত বিল বাতিল করতে চাই" if action == "withdraw" else
                           "বাতিলের আবেদন করছি এবং নির্ধারিত বিল তৈরি বন্ধ করছি। পর্যালোচনা পর্যন্ত বর্তমান মেয়াদ ও বিল বহাল থাকবে।")
        if key in ("attachment", "evidence"):
            field.help_text = "শুধু PNG বা JPEG, সর্বোচ্চ ১ মেবিবাইট। গোপন তথ্য ঢেকে দিন।"
        if key in ("category", "priority", "method"):
            field.widget.choices = [(code, "অ্যাকাউন্ট" if code == "account" else ui(label))
                                    for code, label in field.choices]
        if key == "reminder_days":
            field.widget.choices = [(n, f"{n} দিন আগে" if n else "মেয়াদ শেষের দিন") for n, _ in field.choices]
        if key == "price":
            if action == "schedule":
                field.empty_label = "স্বয়ংক্রিয় বিল তৈরি বন্ধ করুন"
            field.label_from_instance = price_label
    return form


def price_label(price):
    fee = f" + প্রথমবার {price.setup_fee} {price.currency}" if price.setup_fee else ""
    return f"{price.edition} · {ui(price.get_months_display())} · {price.amount} {price.currency}{fee}"


def offer_cards(offers):
    labels = dict(Feature.choices)
    for price, kind, changes, _ in offers:
        yield {
            "price": price, "kind": kind,
            "features": [ui(labels.get(key, key)) for key in price.edition.features],
            "changes": [change_label(change) for change in changes],
        }


def change_label(change):
    if get_language() != "bn":
        return change
    for prefix, label in (("Add ", "যোগ হবে"), ("Remove ", "বাদ যাবে")):
        if change.startswith(prefix):
            return f"{label} · {ui(change[len(prefix):])}"
    key, separator, value = change.partition(" → ")
    if separator:
        return f"{ui(key.replace(' ', '_'))} → {ui(value.capitalize())}"
    return change
