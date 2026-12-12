import re

from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.subscriptions.models import PlatformSettings
from apps.subscriptions.policy import trial_available
from . import content


@never_cache
@require_safe
def page(request, key="home", industry=None, feature=None):
    bn = request.LANGUAGE_CODE == "bn"
    offset = int(bn)

    def cards(rows):
        return [(slug, row[offset], row[offset + 2]) for slug, *row in rows]

    solutions = cards(content.SOLUTIONS)
    features = cards(content.FEATURES)
    steps = []
    if industry or feature:
        rows = solutions if industry else features
        match = next((row for row in rows if row[0] == (industry or feature)), None)
        if not match:
            raise Http404
        _, title, intro = match
        if industry:
            key = "industry"
            by_slug = {row[0]: row for row in features}
            features = [by_slug[slug] for slug in content.RELATED[industry]]
        else:
            key = "feature"
            steps = [pair[offset] for pair in content.WORKFLOWS[feature]]
    elif key == "home":
        title, intro = ("খুচরা ব্যবসার সফটওয়্যার" if bn else "Retail POS and inventory"), ""
    else:
        row = content.PAGES[key]
        title, intro = row[offset], row[offset + 2]

    settings = PlatformSettings.objects.select_related("trial").only(
        "color", "maintenance", "trial__trial_days", "trial__published", "trial__sellable"
    ).filter(pk=1).first()
    days = settings.trial.trial_days if trial_available(settings, timezone.now()) else 0
    color = settings.color if settings else ""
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
        "solutions": solutions, "features": features, "steps": steps,
        "questions": [(r[offset], r[offset + 2]) for r in content.FAQ],
    })
