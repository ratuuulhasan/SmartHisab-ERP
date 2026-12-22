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
