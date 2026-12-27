from types import SimpleNamespace

from django import forms
from django.contrib.auth.models import AnonymousUser
from django.test import RequestFactory
from django.template import Context, Template
from django.template.loader import render_to_string
from django.utils.translation import override

from apps.accounting.templatetags.shop_text import shop_form
from tests.test_trading import shop


def render_page(template, context):
    request = RequestFactory().get("/")
    request.user = AnonymousUser()
    request.session = {}
    return render_to_string(template, context, request=request)


def test_return_values_and_language(shop):
    ctx = SimpleNamespace(business=shop[1], branch=shop[2])
    for language, heading in (("bn", "বিক্রি করা পণ্য ফেরত"), ("en", "Sales return")):
        with override(language):
            html = render_page("corrections/form.html", {
                "ctx": ctx, "label": "Sales return", "is_sale": True, "is_return": True,
            })
            assert f"<title>{heading} · SmartHisab ERP</title>" in html
            for code in ("resellable", "damaged", "scrap"):
                assert f'value="{code}"' in html


def test_translation_is_render_only():
    class Sample(forms.Form):
        mode = forms.ChoiceField(choices=[("batch", "batch")])
        name = forms.CharField()
        reason = forms.CharField()

    form = Sample({"mode": "batch", "name": "Bank"})
    with override("bn"):
        html = shop_form(form)
        assert 'value="batch" selected>ব্যাচ' in html
        assert 'value="Bank"' in html and "কারণ" in html
        assert "reason_error" in html
        assert form.cleaned_data["mode"] == "batch"
        assert list(form.fields["mode"].choices) == [("batch", "batch")]
    with override("en"):
        assert "Reason" in shop_form(form)


def test_nested_errors_escaped():
    with override("bn"):
        html = Template("{% load shop_text %}{{ errors|shop_error }}").render(
            Context({"errors": {"qty": ["Return exceeds the eligible quantity of <b>."]}})
        )
        assert "&lt;b&gt;" in html and "পরিমাণ কমান" in html


def test_cms_kind_is_distinct_from_posting(db):
    with override("bn"):
        html = render_page("website/manage.html", {"collections": ["post"]})
        assert 'value="post">ব্লগ লেখা' in html


def test_application_pages_have_specific_titles():
    from pathlib import Path
    from django.conf import settings
    from django.template.loader import get_template

    root = Path(settings.BASE_DIR) / "templates"
    pages = list(root.rglob("*.html"))
    assert pages
    for path in pages:
        name = path.relative_to(root).as_posix()
        get_template(name)
        source = path.read_text(encoding="utf-8")
        if name == "subscriptions/operator.html" or "website/base.html" in source:
            continue
        if "{% extends " in source:
            assert "{% block title %}" in source, name


def test_message_actions_preserve_restricted_choices(db):
    from apps.integrations.views import Action

    form = Action()
    form.fields["action"].choices = [("message-failed", "message-failed")]
    form.fields["provider"].choices = [("messaging", "messaging")]
    form.fields["remote"].label = "Message evidence reference"
    form.fields["target"].help_text = "Uncertain delivery ID"
    with override("bn"):
        html = render_page("integrations/workspace.html", {"form": form, "messages_only": True})
        assert "বার্তার প্রমাণের রেফারেন্স" in html
        assert 'value="message-failed">বার্তা পাঠানো যায়নি' in html
        assert 'value="messaging">বার্তা পাঠানোর সেবা' in html
        assert 'value="payment"' not in html
    with override("en"):
        html = render_page("integrations/workspace.html", {"form": form, "messages_only": True})
        assert "Run selected action" in html
        assert "Message evidence reference" in html
        assert 'value="payment"' not in html


def test_bilingual_stock_and_wallet_messages():
    from apps.accounting.templatetags.shop_text import shop_error
    from apps.pos.templatetags.pos_labels import pos_language

    cases = {
        "Identify exactly 1.500000 units of A-42.": "A-42 পণ্যের ব্যাচ বা সিরিয়ালে মোট 1.500000",
        "A-42 moved since the count. Cancel and recount.": "A-42 পণ্যের মজুত বদলেছে",
        "B.2 moved after the sheet was opened. Start a new count.": "B.2 পণ্যের মজুত বদলেছে",
        "Supply a unit cost for the first stock of A-42.": "A-42 পণ্যের প্রথম মজুত",
        "Refund exceeds the original wallet payment.": "ফেরত",
        "The owner must verify the card refund from Bank.": "মালিকের যাচাই",
        "Check the amount originally paid by card.": "কার্ডে কত টাকা",
        "Record card and wallet payments separately.": "আলাদা লেনদেনে",
        "Check the cutoff_token field for this operation.": "গুদাম",
        "This accounting period is locked.": "হিসাব বন্ধ",
    }
    with override("bn"):
        for original, expected in cases.items():
            assert expected in shop_error(original)
        assert "মেয়াদ শেষ" in pos_language()["Expired stock cannot be sold."]
        assert "কাউন্টার" in pos_language()["Register already exists at this warehouse."]
        assert "চার্জ" in pos_language()["Enter the actual charge, or zero if there was no charge."]
        html = Template("{% load shop_text %}{{ errors|shop_error }}").render(Context({
            "errors": {"tracking": ["Identify exactly 2 units of <script>.", "Invalid quantity for this operation."]}}))
        assert "&lt;script&gt;" in html and "পরিমাণ" in html and "<script>" not in html
    with override("en"):
        assert all(shop_error(msg) == msg for msg in cases)
        assert pos_language() == {}


def test_correction_switch_cookie_and_failed_validation(client, shop):
    from uuid import uuid4
    from django.urls import reverse
    from apps.corrections.models import Request
    from tests.test_reporting import login

    login(client, shop)
    path = reverse("correction-new", args=[shop[1].pk, shop[2].pk, "adjust"])
    target = path + "?page=2&filter=damage"
    for lang, message in [("bn", "ক্ষতির পরিমাণে আগে মাইনাস দিন"), ("en", "For a loss, enter negative quantities")]:
        switch = client.post(reverse("set_language"), {"language": lang, "next": target})
        assert switch.status_code == 302 and switch.url == target
        response = client.post(target, dict(key=uuid4(), reason="Bank <x>", loss_kind="damage",
                               qty="1", warehouse=shop[3].pk, variant=shop[5][0].pk))
        html = response.content.decode()
        assert response.status_code == 200 and message in html
        assert f'<html lang="{lang}">' in html and 'value="damage" selected' in html
        assert 'value="Bank &lt;x&gt;"' in html and 'page=2&amp;filter=damage' in html
        assert not Request.objects.exists()
