from io import BytesIO
import re
from urllib.parse import urlsplit

from django import forms
from django.core.exceptions import ValidationError
from PIL import Image

from .catalog import COLLECTIONS, MEDIA, PAGES


def plain(value):
    if re.search(r"[<>\x00-\x08\x0b\x0c\x0e-\x1f\x7f\u202a-\u202e\u2066-\u2069]", value):
        raise ValidationError("Use plain text without markup or control characters.")


def text(limit=160, required=True, **kwargs):
    return forms.CharField(max_length=limit, required=required, validators=[plain], **kwargs)


def safe_url(value):
    parts = urlsplit(value)
    if parts.scheme != "https" or not parts.hostname or parts.username is not None or "\\" in value:
        raise ValidationError("Use an HTTPS address without credentials.")


def accent(value):
    if not re.fullmatch("#[0-9a-fA-F]{6}", value):
        return "#B51030"
    channels = [int(value[i:i+2], 16) / 255 for i in (1, 3, 5)]
    luminance = sum(weight * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                    for weight, v in zip((.2126, .7152, .0722), channels))
    return value if luminance <= .183 else "#B51030"


def png(upload, kind):
    if upload.size > 1024 * 1024:
        raise ValidationError("Maximum file size is 1 MiB.")
    try:
        with Image.open(upload, formats=("PNG", "JPEG")) as source:
            if (max(source.size) > 2048 or source.width * source.height > 2000000
                    or getattr(source, "is_animated", False)):
                raise ValidationError("Use a still image up to 2048 px per side and two megapixels.")
            limit = {"favicon": 64, "logo": 320, "hero": 1200, "proof": 1600}[kind]
            source.thumbnail((limit, limit))
            clean = source.convert("RGBA")
            clean.info.clear()
            output = BytesIO()
            clean.save(output, "PNG")
            if output.tell() > 2 * 1024 * 1024:
                raise ValidationError("Use a smaller image.")
            return output.getvalue()
    except (OSError, ValueError, Image.DecompressionBombError, SyntaxError):
        raise ValidationError("Upload a valid PNG or JPEG.")


class Editor(forms.Form):
    version = forms.IntegerField(min_value=0, widget=forms.HiddenInput)

    def __init__(self, kind, slug, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.kind = kind
        fields = self.fields
        if kind not in ("logo", "favicon"):
            fields["title"] = text(label={"brand": "Website name", "faq": "Question",
                                          "testimonial": "Attribution"}.get(kind, "Title"))
        if kind in ("hero", "page", "feature", "industry", "post", "faq", "guide", "testimonial", "section", "notice") and not (
            kind == "page" and slug == "home"
        ):
            fields["body"] = text(16000, required=not (kind == "page" and slug == "faq"),
                                  widget=forms.Textarea, label="Answer" if kind == "faq" else "Body")
        if kind == "feature":
            for n in range(1, 4):
                fields[f"step_{n}"] = text(500)
        if kind == "hero":
            fields["eyebrow"] = text(90)
            fields["highlight"] = text(100)
            fields["remove_image"] = forms.BooleanField(required=False)
        if kind == "brand":
            fields["color"] = text(7, help_text="Dark hex colour with white text contrast, e.g. #B51030")
        if kind in MEDIA:
            fields["image"] = forms.FileField(required=False, help_text="PNG or JPEG up to 1 MiB. Blank keeps the current image.")
        if kind in COLLECTIONS:
            fields["position"] = forms.IntegerField(min_value=0, max_value=9999, initial=10)
        if kind in ("navigation", "footer"):
            fields["destination"] = forms.ChoiceField(choices=[(k, k) for k in PAGES])
        if kind == "social":
            fields["url"] = forms.URLField(assume_scheme="https", validators=[plain, safe_url],
                                           label="Social or WhatsApp HTTPS link")
        if kind == "post":
            fields["category"] = forms.SlugField(max_length=64, help_text="Published category slug in this language")
        if kind in ("post", "page", "industry", "feature"):
            fields["seo_title"] = text(120, False)
            fields["description"] = text(300, False, label="Meta description")
        if kind in ("faq", "navigation", "footer", "heading"):
            fields["hidden"] = forms.BooleanField(required=False, label="Hide this item on publication")

    def clean_color(self):
        value = self.cleaned_data["color"]
        if accent(value) != value:
            raise ValidationError("Choose a darker six-digit hex colour starting with #.")
        return value

    def clean_image(self):
        upload = self.cleaned_data["image"]
        return png(upload, self.kind) if upload else None
