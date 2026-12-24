from urllib.parse import quote, urlencode

from django.core.paginator import Paginator
from django.conf import settings as django_settings
from django.db.models import Q
from django.http import Http404
from django.shortcuts import render
from django.utils import timezone
from django.utils import translation
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_safe

from apps.subscriptions.models import PlatformSettings
from apps.subscriptions.policy import trial_available
from apps.signup.models import Offer
from apps.signup.offers import comparison
from apps.signup.readiness import approved
from . import content, seo
from .catalog import LEGAL
from .forms import accent
from .management_views import image_response
from .models import Revision
from .services import published


@never_cache
@require_safe
def image(request, pk):
    return image_response(pk, "published")


@never_cache
@require_safe
def page(request, key="home", industry=None, feature=None, post=None):
    if request.GET.get("lang") in ("en", "bn"):
        request.LANGUAGE_CODE = request.GET["lang"]
    with translation.override(request.LANGUAGE_CODE):
        context = page_context(request, key, industry, feature, post)
        if key == "demo":
            from apps.signup.demo import summary
            context.update(summary(request))
        # Preserve only the filters used by the destination. An explicit lang
        # would override the new cookie and tracking values must stay out of HTML.
        filters = {}
        if context["search"]:
            filters["q"] = context["search"]
        if key == "blog" and request.GET.get("category"):
            filters["category"] = request.GET["category"]
        if key in ("help", "blog") and request.GET.get("page", "").isdecimal():
            filters["page"] = request.GET["page"]
        context["language_next"] = request.path
        if filters:
            context["language_next"] += "?" + urlencode(filters, quote_via=quote)
        context["seo"] = seo.metadata(request, context)
        response = render(request, "website/page.html", context)
        response.public_page = bool(context["seo"])
        response["Content-Language"] = request.LANGUAGE_CODE
        return response


def page_context(request, key="home", industry=None, feature=None, post=None):
    language = request.LANGUAGE_CODE
    rows = published(language, post)

    def collection(kind):
        items = [dict(row, slug=slug) for (group, slug), row in rows.items()
                 if group == kind and row and not row.get("hidden")]
        return sorted(items, key=lambda row: (row.get("position", 0), row["slug"]))

    def cards(kind, slugs):
        return [(slug, rows[kind, slug]["title"], rows[kind, slug]["body"]) for slug in slugs]

    kind = "industry" if industry else "feature" if feature else "post" if post else "page"
    slug = industry or feature or post or key
    item = rows.get((kind, slug))
    if not item:
        raise Http404
    if kind != "page":
        key = kind
    features = content.RELATED[industry] if industry else content.WORKFLOWS
    steps = [item[f"step_{n}"] for n in range(1, 4)] if feature else []
    settings = PlatformSettings.objects.select_related("trial").only(
        "name", "color", "maintenance", "trial__trial_days", "trial__published", "trial__sellable"
    ).filter(pk=1).first()
    days = settings.trial.trial_days if trial_available(settings, timezone.now()) else 0
    brand = rows["brand", "site"]
    articles = None
    search = request.GET.get("q", "").strip()[:100] if key in ("help", "faq") else ""
    guides = None
    if key == "help":
        listing = Revision.objects.filter(state="published", entry__language=language, entry__kind="guide")
        if search:
            listing = listing.filter(Q(data__title__icontains=search) | Q(data__body__icontains=search))
        guides = Paginator(listing.order_by("data__position", "pk").values_list("data", flat=True), 10).get_page(request.GET.get("page"))
    if key == "blog":
        posts = Revision.objects.filter(state="published", entry__language=language, entry__kind="post")
        category = request.GET.get("category")
        if category:
            if ("category", category) not in rows:
                raise Http404
            posts = posts.filter(data__category=category)
        listing = posts.order_by("data__position", "-pk").values(
            "entry__slug", "data__title", "data__description", "data__category")
        articles = Paginator(listing, 10).get_page(request.GET.get("page"))
    cards_for_sale = comparison() if key in ("pricing", "trial", "home") else []
    if django_settings.REQUIRE_ENROLLMENT_APPROVAL and not approved():
        cards_for_sale = []
    program = Offer.objects.exists() or django_settings.REQUIRE_VERIFIED_TRIAL
    if program:
        days = 0
    signup_open = (bool(rows["page", "terms"].get("revision"))
                   and not (settings and settings.maintenance))
    return {
        "program": program, "plans": cards_for_sale, "signup_open": signup_open,
        "can_register": signup_open and any(card["eligible"] for card in cards_for_sale),
        "site_name": brand.get("title") or (settings.name if settings else "SmartHisab ERP"),
        "accent": accent(brand.get("color") or (settings.color if settings else "")),
        "fragment": industry and request.headers.get("HX-Request") == "true",
        "key": key, "title": item["title"], "intro": item.get("body"), "bn": language == "bn",
        "days": days, "legal": key in LEGAL, "item": item, "articles": articles,
        "solutions": cards("industry", [r[0] for r in content.SOLUTIONS]),
        "features": cards("feature", features), "steps": steps,
        "guides": guides, "search": search,
        "questions": [(q["title"], q["body"]) for q in collection("faq")
                      if search.casefold() in (q["title"] + " " + q["body"]).casefold()],
        "labels": {s: r["title"] for (k, s), r in rows.items() if k == "label"},
        "headings": {s: r for (k, s), r in rows.items() if k == "heading"},
        "hero": rows["hero", "home"], "logo": rows["logo", "site"], "favicon": rows["favicon", "site"],
        "announcement": rows["notice", "announcement"], "maintenance": rows["notice", "maintenance"],
        "category": rows.get(("category", item.get("category"))),
        **{k: collection(k) for k in ("navigation", "footer", "social", "section", "testimonial")},
        "categories": collection("category"),
    }
