import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.http import Http404, HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.cache import never_cache
from django.views.decorators.http import require_http_methods, require_safe

from apps.subscriptions.views import platform
from .catalog import COLLECTIONS, LEGAL, defaults
from .forms import Editor
from .models import Entry, Revision
from .services import change, check_slot


@never_cache
@platform
@require_safe
def dashboard(request):
    language = request.GET.get("language", "en")
    if language not in dict(settings.LANGUAGES):
        raise Http404
    if "kind" in request.GET:
        kind = request.GET["kind"]
        slug = request.GET.get("slug", "")
        if kind not in COLLECTIONS or not re.fullmatch("[a-z0-9_-]{1,64}", slug):
            raise Http404
        return redirect("platform:website-edit", language, kind, slug)
    items = {key: {"title": data.get("title", "")} for key, data in defaults(language).items()}
    for kind, slug, state, title in Revision.objects.filter(
        entry__language=language, state__in=["draft", "published"]
    ).order_by("pk").values_list("entry__kind", "entry__slug", "state", "data__title"):
        item = items.setdefault((kind, slug), {})
        item[state] = True
        item["title"] = title or slug
    return render(request, "website/manage.html", {
        "locale": language, "collections": COLLECTIONS, "items": sorted(items.items()),
    })


@never_cache
@platform
@require_http_methods(["GET", "POST"])
def edit(request, language, kind, slug):
    check_slot(language, kind, slug)
    entry = Entry.objects.filter(language=language, kind=kind, slug=slug).first()
    revisions = entry.revision_set if entry else Revision.objects.none()
    draft = revisions.filter(state="draft").defer("image").first()
    live = revisions.filter(state="published").defer("image").first()
    source = draft or live
    initial = source.data if source else defaults(language).get((kind, slug), {})
    action = request.POST.get("action")
    form = Editor(kind, slug, request.POST if action == "save" else None, request.FILES or None,
                  initial=dict(initial, version=entry.version if entry else 0))
    error = None
    if request.method == "POST":
        try:
            change(request.user, language, kind, slug, action, request.POST, request.FILES)
        except ValidationError as exc:
            error = " ".join(exc.messages)
        else:
            return redirect(request.path)
    return render(request, "website/edit.html", {
        "form": form, "draft": draft, "live": live, "version": entry.version if entry else 0,
        "kind": kind, "slug": slug, "locale": language, "error": error,
        "approval": kind == "testimonial" or (kind == "page" and slug in LEGAL),
        "history": revisions.select_related("author").defer("image").order_by("-pk")[:10],
    }, status=400 if error else 200)


@never_cache
@platform
@require_safe
def preview_image(request, pk):
    return image_response(pk, "draft")


def image_response(pk, state):
    revision = get_object_or_404(Revision, pk=pk, state=state, image__isnull=False)
    return HttpResponse(bytes(revision.image), content_type="image/png", headers={"X-Content-Type-Options": "nosniff"})
