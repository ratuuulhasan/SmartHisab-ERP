"""Editable defaults for existing public routes and supported collection types."""
from . import content

LEGAL = {"terms", "privacy", "retention", "refund"}
COLLECTIONS = ("faq", "guide", "section", "testimonial", "post", "category", "social", "navigation", "footer")
PAGES = ("home", *content.PAGES)
MEDIA = {"logo", "favicon", "hero"}


def defaults(language):
    i = int(language == "bn")

    def tr(en, bn):
        return (en, bn)[i]

    items = {
        ("brand", "site"): {},
        ("logo", "site"): {},
        ("favicon", "site"): {},
        ("hero", "home"): dict(
            eyebrow=tr("For retailers in Bangladesh", "বাংলাদেশের খুচরা ব্যবসার জন্য"),
            title=tr("Run your shop.", "দোকানের বিক্রি ও হিসাব"),
            highlight=tr("Know your profit.", "এক জায়গায়।"),
            body=tr("Ring up sales, track stock across branches and see what you earn after costs. All in one workspace.",
                    "কাউন্টারে বিক্রি থেকে গুদামের স্টক আর প্রতিদিনের লাভ পর্যন্ত, প্রতিটি শাখার হিসাব রাখুন।"),
        ),
        ("notice", "announcement"): {},
        ("notice", "maintenance"): {},
        ("page", "home"): dict(title=tr("Retail POS and inventory", "খুচরা ব্যবসার সফটওয়্যার")),
        ("heading", "features"): dict(title=tr("From the stockroom to closing time", "পণ্য কেনা থেকে দিনের হিসাব")),
        ("heading", "solutions"): dict(title=tr("What kind of shop do you run?", "আপনার দোকানের ধরন বেছে নিন")),
        ("heading", "faq"): dict(title=tr("Common questions", "সাধারণ প্রশ্ন")),
        ("heading", "testimonials"): dict(title=tr("Customer stories", "গ্রাহকদের অভিজ্ঞতা")),
        ("heading", "footer"): {},
    }
    for slug, row in content.PAGES.items():
        items["page", slug] = dict(title=row[i], body=row[i + 2])
    for kind, rows in (("industry", content.SOLUTIONS), ("feature", content.FEATURES)):
        for slug, *row in rows:
            data = dict(title=row[i], body=row[i + 2])
            if kind == "feature":
                for n, pair in enumerate(content.WORKFLOWS[slug], 1):
                    data[f"step_{n}"] = pair[i]
            items[kind, slug] = data
    for n, row in enumerate(content.FAQ, 1):
        items["faq", f"question-{n}"] = dict(title=row[i], body=row[i + 2], position=n)
    for kind, destinations in (
        ("navigation", ("features", "solutions", "pricing", "help")),
        ("footer", ("about", "contact", "blog", "faq", "demo", "privacy", "terms", "refund", "retention")),
    ):
        for n, slug in enumerate(destinations, 1):
            items[kind, slug] = dict(title=items["page", slug]["title"], destination=slug, position=n)
    labels = {
        "skip_to_content": tr("Skip to content", "মূল বিষয়"),
        "menu": tr("Menu", "মেনু"),
        "main": tr("Main", "প্রধান"),
        "open_app": tr("Open app", "অ্যাপে যান"),
        "sign_in": tr("Sign in", "লগইন"),
        "information": tr("Information", "তথ্য"),
        "take_a_tour": tr("Take a tour", "কীভাবে চলে দেখুন"),
        "no_trial_is_currently_available_": tr("No trial is currently available.", "বর্তমানে ট্রায়াল চালু নেই।"),
        "all_features": tr("All features", "সব ফিচার"),
        "related_features": tr("Related features", "প্রাসঙ্গিক ফিচার"),
        "all_solutions": tr("All solutions", "সব ব্যবসা"),
        "contact_support": tr("Contact support", "সহায়তা নিন"),
        "plans_pricing": tr("Plans & pricing", "প্যাকেজ ও মূল্য"),
        "open_workspace": tr("Open workspace", "অ্যাপে যান"),
        "start_free_trial": tr("Start free trial", "ফ্রি ট্রায়াল শুরু করুন"),
        "create_account": tr("Create account", "নিবন্ধন"),
        "business_overview": tr("Business overview", "ব্যবসার সারসংক্ষেপ"),
        "categories": tr("Categories", "বিভাগ"),
        "all": tr("All", "সব"),
        "previous": tr("Previous", "আগের"),
        "next": tr("Next", "পরবর্তী"),
    }
    for key, label in labels.items():
        items["label", key] = dict(title=label)
    return items
