from django import forms
from django.utils.translation import get_language

from apps.industry.models import Settings
from apps.industry.templates import TYPES
from apps.pos.models import Register
from apps.signup.models import Application
from apps.website.forms import plain


def tr(en, bn):
    return bn if get_language() == "bn" else en


TITLES = (
    ("Business profile", "ব্যবসার পরিচয়"), ("Business type", "ব্যবসার ধরন"),
    ("Branch", "শাখা"), ("Warehouse", "গুদাম"),
    ("Currency and time zone", "মুদ্রা ও সময় অঞ্চল"), ("Invoice setup", "চালান"),
    ("Default tax", "করের হার"), ("Payment accounts", "পেমেন্ট হিসাব"),
    ("Products", "পণ্য"), ("Opening stock", "প্রারম্ভিক মজুত"),
    ("Employees", "কর্মী"), ("First sale", "প্রথম বিক্রয়"),
)


def step_form(ctx, progress, data=None):
    form = forms.Form(data)
    fields = form.fields
    step = progress.step
    shop = ctx.business
    if step == 1:
        fields["name"] = forms.CharField(label=tr("Business name", "ব্যবসার নাম"), max_length=120,
                                         validators=[plain], initial=shop.name)
    elif step == 2:
        profile = Settings.objects.filter(business=shop).first()
        original = Application.objects.filter(business=shop).values_list("sector", flat=True).first()
        options = [(key, key.replace("_", " ").title()) for key in TYPES]
        if profile:
            options.insert(0, ("keep", tr("Keep current settings", "বর্তমান সেটিংস রাখুন")
                               + f" ({original or profile.sector} · {profile.sector})"))
        fields["industry"] = forms.ChoiceField(label=tr("Starter template", "প্রাথমিক টেমপ্লেট"),
                                              choices=options, initial=options[0][0])
    elif step in (3, 4):
        rows = ctx.branches() if step == 3 else ctx.warehouses().order_by("name", "pk")
        if rows.exists():
            first = ctx.branch if step == 3 and ctx.branch else rows.first()
            fields["location"] = forms.ModelChoiceField(
                rows, initial=first, label=tr("Use existing location", "বর্তমান স্থান নির্বাচন করুন"))
        else:
            fields["name"] = forms.CharField(max_length=120, validators=[plain],
                label=tr("New location name", "নতুন স্থানের নাম"),
                initial="Main outlet" if step == 3 else "Main warehouse")
    elif step == 5:
        fields["currency"] = forms.ChoiceField(choices=[("BDT", tr("Bangladeshi taka (BDT)", "বাংলাদেশি টাকা (৳)"))], label=tr("Currency", "মুদ্রা"))
        fields["timezone"] = forms.ChoiceField(choices=[("Asia/Dhaka", tr("Dhaka (UTC+06:00)", "ঢাকা (UTC+০৬:০০)"))],
                                               label=tr("Time zone", "সময় অঞ্চল"))
    elif step == 6:
        rows = Register.objects.filter(business=shop, warehouse=progress.warehouse).order_by("pk")
        if rows.exists():
            fields["register"] = forms.ModelChoiceField(
                rows, label=tr("Register", "রেজিস্টার"), initial=rows.first(),
                help_text=tr("Leave the prefix blank to retain the current value.",
                             "বর্তমান উপসর্গ রাখতে ঘর ফাঁকা রাখুন।"))
            fields["prefix"] = forms.SlugField(max_length=16, required=False, label=tr("New prefix", "নতুন উপসর্গ"))
        else:
            fields["name"] = forms.CharField(max_length=80, initial="Main till", validators=[plain],
                                             label=tr("Register name", "রেজিস্টারের নাম"))
            fields["prefix"] = forms.SlugField(max_length=16, initial="INV", label=tr("Invoice prefix", "চালানের উপসর্গ"))
    elif step == 7:
        fields["rate"] = forms.DecimalField(min_value=0, max_value=100, max_digits=6, decimal_places=3,
                                           initial=progress.rate, label=tr("Default tax (%)", "করের হার (%)"))
        fields["inclusive"] = forms.BooleanField(required=False, initial=progress.inclusive,
                                                label=tr("Prices include tax", "মূল্যের মধ্যে কর অন্তর্ভুক্ত"))
    elif step == 8:
        fields["confirm"] = forms.BooleanField(label=tr("Use Cash and Bank control accounts",
                                                       "নগদ ও ব্যাংক হিসাব ব্যবহার করুন"))
    return form
