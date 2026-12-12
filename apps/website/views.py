import re

from django.db.models import F
from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.subscriptions.models import PlatformSettings
from . import content


@never_cache
@require_safe
def page(request, key="home", industry=None):
    bn = request.LANGUAGE_CODE == "bn"
    offset = int(bn)

    def cards(rows):
        return [(slug, row[offset], row[offset + 2]) for slug, *row in rows]

    solutions = cards(content.SOLUTIONS)
    if industry:
        match = next((row for row in solutions if row[0] == industry), None)
        if not match:
            raise Http404
        key, title, intro = "industry", *match[1:]
    elif key == "home":
        title, intro = ("খুচরা ব্যবসার সফটওয়্যার" if bn else "Retail POS and inventory"), ""
    else:
        row = content.PAGES[key]
        title, intro = row[offset], row[offset + 2]

    settings = PlatformSettings.objects.filter(pk=1).annotate(
        days=F("trial__trial_days"), published=F("trial__published"), sellable=F("trial__sellable")
    ).values("days", "published", "sellable", "maintenance", "color").first() or {}
    days = 0
    if settings.get("sellable") and not settings["maintenance"] and settings["published"] <= timezone.now():
        days = settings["days"]
    color = settings.get("color", "")
    if not re.fullmatch("#[0-9a-fA-F]{6}", color):
        color = "#B51030"
    channels = [int(color[i:i+2], 16) / 255 for i in (1, 3, 5)]
    luminance = sum(weight * (v / 12.92 if v <= .04045 else ((v + .055) / 1.055) ** 2.4)
                    for weight, v in zip((.2126, .7152, .0722), channels))
    return render(request, "website/page.html", {
        "accent": color if luminance <= .183 else "#B51030",
        "fragment": industry and request.headers.get("HX-Request") == "true",
        "key": key, "title": title, "intro": intro, "bn": bn, "days": days,
        "legal": key in {"privacy", "terms", "refund", "retention"},
        "solutions": solutions, "features": cards(content.FEATURES),
        "questions": [(r[offset], r[offset + 2]) for r in content.FAQ],
    })
