"""Public discovery is opt-in. Never derive production links from request headers."""
from django.conf import settings
from django.http import HttpResponse
from django.shortcuts import render
from django.urls import reverse
from django.utils.cache import add_never_cache_headers
from django.views.decorators.http import require_safe

from .catalog import LEGAL, PAGES, defaults
from .models import Revision


def indexing_policy(get_response):
    def middleware(request):
        response = get_response(request)
        if not getattr(response, "public_page", False):
            add_never_cache_headers(response)
            response["X-Robots-Tag"] = "noindex, nofollow, noarchive"
        return response
    return middleware


def absolute(request, path):
    origin = getattr(settings, "PUBLIC_ORIGIN", None)
    return origin + path if origin else request.build_absolute_uri(path)


def localized(path, language):
    return path + ("?lang=bn" if language == "bn" else "")


def metadata(request, context):
    key, item = context["key"], context["item"]
    if (key == "demo" or context["fragment"] or (key in LEGAL and not item.get("revision"))
            or any(param in request.GET for param in ("q", "category", "page"))):
        return {}
    title = item.get("seo_title") or context["title"]
    body = item.get("body")
    if key == "trial":
        body = title if context["can_register"] or context["days"] else context["labels"]["no_trial_is_currently_available_"]
    description = item.get("description") or body or context["hero"]["body"]
    image = context["hero"] if context["hero"].get("has_image") else context["logo"]
    return {
        "canonical": absolute(request, localized(request.path, request.LANGUAGE_CODE)),
        "title": title, "description": " ".join(description.split())[:300],
        "image": absolute(request, reverse("public:image", args=[image["revision"]])) if image.get("has_image") else "",
        "type": "article" if key == "post" else "website",
    }


@require_safe
def robots(request):
    sitemap_url = absolute(request, reverse("public:sitemap"))
    return HttpResponse(f"User-agent: *\nAllow: /\nSitemap: {sitemap_url}\n", content_type="text/plain")


@require_safe
def sitemap(request):
    paths = set()
    for language, _ in settings.LANGUAGES:
        def add(name, *args):
            paths.add(localized(reverse("public:" + name, args=args), language))

        for page in PAGES:
            if page not in LEGAL and page != "demo":
                add(page)
        for kind, slug in defaults(language):
            if kind in ("industry", "feature"):
                add(kind, slug)
        live = Revision.objects.filter(entry__language=language, state="published", entry__kind__in=["page", "post"])
        for kind, slug in live.values_list("entry__kind", "entry__slug"):
            if kind == "post":
                add("post", slug)
            elif slug in LEGAL:
                add(slug)
    return render(request, "website/sitemap.xml", {"locations": [absolute(request, p) for p in sorted(paths)]},
                  content_type="application/xml")
