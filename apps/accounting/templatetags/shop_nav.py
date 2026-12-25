"""Presentation context only. Destinations still enforce their own scope."""
from django import template
from django.urls import reverse
from django.utils.translation import get_language

from apps.subscriptions.policy import policy
from apps.tenants.context import TenantContext, memberships

register = template.Library()


@register.simple_tag(takes_context=True)
def shop_menu(context):
    request = context["request"]
    user = request.user
    if not user.is_authenticated or not user.is_active:
        return {}
    operator = request.resolver_match.namespace == "platform" and user.is_superuser
    bn = get_language() == "bn"
    links = []
    home = reverse("platform:dashboard" if operator else "workspace:home")
    menu = dict(operator=operator, home=home, links=links)

    def add(icon, label, hint, url):
        links.append(dict(icon=icon, label=label[bn], hint=hint[bn], url=url,
                          active=request.path == url))

    if operator:
        menu["switch"] = memberships(user).exists()
        return menu
    add("home", ("Home", "হোম"), ("See daily activity", "আজকের হিসাব দেখুন"), home)
    ctx = context.get("ctx")
    if isinstance(ctx, TenantContext) and ctx.membership.user_id == user.pk:
        terms = context.get("terms") or getattr(ctx, "subscription", None) or policy(ctx.business)
        business = ctx.business.pk
        menu["ctx"] = ctx
        paused = (context.get("branding") or {}).get("maintenance", False)
        if terms.permits("branch"):
            if "branches" in context:
                menu["branches"] = context["branches"]
            elif hasattr(ctx, "visible_branches"):
                menu["branches"] = ctx.visible_branches.values()
            else:
                menu["branches"] = ctx.branches()
        if ctx.branch:
            pair = (business, ctx.branch.pk)
            trade = terms.permits("purchasing") and ctx.allows("trade.view")
            if terms.permits("pos") and ctx.allows("pos.sell"):
                pos_url = reverse("pos", args=pair)
                if not paused:
                    menu["pos"] = pos_url
                    add("cart", ("Sell", "বিক্রি"), ("Open the register and sell", "ক্যাশ খুলে বিক্রি করুন"), menu["pos"])
                add("invoice", ("Sales list", "বিক্রির তালিকা"), ("Find invoices and check dues", "রসিদ খুঁজুন ও বাকি দেখুন"), pos_url + "?sales=1")
                if not paused and request.path == pos_url and request.GET.get("sales") == "1":
                    links[-2]["active"], links[-1]["active"] = False, True
            if trade:
                stock = reverse("trade", args=pair)
                add("bag", ("Purchases", "কেনাকাটা"), ("Receive stock or pay suppliers", "মাল নিন বা সরবরাহকারীকে টাকা দিন"), stock + "?purchases=1")
                links[-1]["active"] = request.path == stock and request.GET.get("purchases") == "1"
                add("box", ("Stock", "স্টক"), ("Check quantities by warehouse", "গুদামের মজুত দেখুন"), stock + "?stock=items")
                menu["stock"] = stock + "?stock=items"
                links[-1]["active"] = request.path == stock and "stock" in request.GET
                add("people", ("People", "ক্রেতা ও সরবরাহকারী"), ("Open a contact or check dues", "পরিচিতি ও বাকি দেখুন"), stock + "?people=1")
                menu["people"] = stock + "?people=1"
                links[-1]["active"] = request.path == stock and request.GET.get("people") == "1"
            if terms.permits("corrections") and any(ctx.allows("correct." + op) for op in ("request", "approve", "post")):
                add("undo", ("Returns & transfers", "ফেরত ও স্থানান্তর"), ("Exchange items or move stock", "পণ্য বদল বা স্থানান্তর করুন"), reverse("corrections", args=pair))
            if terms.permits("accounting") and ctx.allows("books.view"):
                menu["dashboard"] = reverse("books", args=(*pair, "dashboard"))
                add("chart", ("Reports", "রিপোর্ট"), ("Compare sales and purchases", "বিক্রি ও কেনাকাটা মিলিয়ে দেখুন"), menu["dashboard"])
                full = ctx.full_branch()
                if full:
                    menu["money"] = reverse("books", args=(*pair, "cash")) + "?money=1"
                    add("wallet", ("Money", "টাকার হিসাব"), ("See cash flow and expenses", "আয় ও খরচ দেখুন"), menu["money"])
                    links[-1]["active"] = request.path == menu["money"].split("?")[0] and request.GET.get("money") == "1"
                    menu["money_write"] = terms.permits("accounting", "write") and not paused
                    if ctx.owner and all(terms.permits(name) for name in ("catalogue", "warehouse", "purchasing")):
                        menu["limits"] = reverse("stock-alerts", args=pair)
                    if not paused and trade and ctx.allows("purchase.receive") and terms.permits("purchasing", "write"):
                        menu["receive"] = reverse("trade-post", args=(*pair, "receive"))
                    menu["advanced"] = reverse("books", args=(*pair, "trial"))
                    if not paused and ctx.allows("books.post") and terms.permits("accounting", "write"):
                        menu["expense"] = reverse("book-action", args=(*pair, "expense"))
        if terms.permits("catalogue") and ctx.allows("product.view"):
            add("tag", ("Products", "পণ্য"), ("Find products and sizes", "পণ্য ও সাইজ খুঁজুন"), reverse("catalogue", args=[business]))
            if not paused and ctx.allows("product.edit") and terms.permits("catalogue", "write"):
                menu["create"] = reverse("catalogue-new", args=[business, "create"])
        if ctx.owner and terms.permits("team"):
            add("shield", ("Team & roles", "কর্মী ও দায়িত্ব"), ("Review staff access", "কর্মীর অনুমতি দেখুন"), home + "#team")
        if not ctx.owner and ctx.branch and terms.permits("pos") and ctx.allows("pos.review"):
            add("book", ("Review cash differences", "ক্যাশের অমিল দেখুন"),
                ("Check cashier shift differences", "শিফটের শেষে ক্যাশের অমিল যাচাই করুন"),
                reverse("pos-variances", args=pair))
        if ctx.owner:
            add("card", ("Subscription", "সাবস্ক্রিপশন"), ("Plan, invoices and support", "প্যাকেজ, বিল ও সহায়তা"), reverse("billing", args=[business]))
    add("settings", ("Settings", "সেটিংস"), ("Choose your shop and branch", "দোকান ও শাখা বেছে নিন"), home + "#settings")
    # Group only destinations already admitted above. Search and the guide
    # still use the flat list, so all three surfaces share the same scope.
    sections = [
        (("", ""), ("home",)),
        (("Daily work", "প্রতিদিনের কাজ"), ("cart", "invoice", "bag", "tag", "box", "people", "undo")),
        (("Finances", "টাকার হিসাব"), ("wallet", "chart")),
        (("Manage", "পরিচালনা"), ("book", "shield", "card", "settings")),
    ]
    by_icon = {item["icon"]: item for item in links}
    menu["groups"] = []
    for heading, icons in sections:
        items = [by_icon[key] for key in icons if key in by_icon]
        if items:
            menu["groups"].append((heading[bn], items))
    menu["tasks"] = [link for link in links if link["icon"] not in ("home", "settings", "card", "shield")]
    return menu


# Retain the original report name alongside these everyday labels.
CAPTIONS = {
    "Record expense": ("Record expense", "খরচ লিখুন"),
    "Record other income": ("Record other income", "অন্যান্য আয় লিখুন"),
    "Transfer between cash and bank": ("Record a cash or bank transfer", "ক্যাশ ও ব্যাংকের মধ্যে স্থানান্তর লিখুন"),
    "Trial balance": ("Account totals check", "হিসাবের দুই পাশ মিলিয়ে দেখুন"),
    "Profit and loss": ("Profit report", "লাভ কত হলো"),
    "Balance sheet": ("What you own and owe", "কী আছে, কত দেনা"),
    "Cash flow": ("Money in and out", "টাকা এলো ও গেল কত"),
    "General ledger": ("All transactions by account", "খাতভিত্তিক লেনদেন"),
    "Customer and supplier subledgers": ("Customer and supplier dues", "কার কাছে পাবেন, কাকে দেবেন"),
    "Output tax": ("Sales tax and purchase VAT", "বিক্রির কর ও ক্রয়ের ভ্যাট"),
    "Bank reconciliation": ("Match your bank statement", "ব্যাংকের হিসাব মিলিয়ে নিন"),
    "Chart of accounts": ("List of accounts", "হিসাবের খাত"),
    "Inventory reconciliation": ("Check stock against the books", "খাতার সঙ্গে মজুত মিলিয়ে নিন"),
    "Close fiscal year": ("Close the financial year", "হিসাব বছর শেষ করুন"),
    "Allocate customer payment": ("Apply customer payment to invoices", "ক্রেতার টাকা চালানে জমা দিন"),
    "Allocate supplier payment": ("Apply a payment to supplier bills", "সরবরাহকারীর বিল পরিশোধ করুন"),
    "Reconcile bank statement": ("Match bank transactions", "ব্যাংকের লেনদেন মেলান"),
    "Create chart account": ("Add an account", "হিসাবের খাত খুলুন"),
    "Reverse accounting journal": ("Undo a posting with a new entry", "নতুন এন্ট্রি দিয়ে আগের হিসাব বাতিল করুন"),
}


@register.filter
def everyday(title):
    from .books_ui import ui
    if title in CAPTIONS:
        return CAPTIONS[title][get_language() == "bn"]
    return ui(title)
