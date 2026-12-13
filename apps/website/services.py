from django.conf import settings
from django.core.exceptions import ValidationError
from django.db import transaction
from django.db.models import Q
from django.http import Http404

from apps.authentication.models import User
from apps.subscriptions.billing import operator
from apps.subscriptions.policy import audit
from .catalog import COLLECTIONS, LEGAL, MEDIA, defaults
from .forms import Editor
from .models import Entry, Revision


def check_slot(language, kind, slug):
    if language not in dict(settings.LANGUAGES) or len(slug) > 64:
        raise Http404
    if kind not in COLLECTIONS and (kind, slug) not in defaults(language):
        raise Http404


def published(language, post=None):
    rows = defaults(language)
    for slug in LEGAL:
        rows["page", slug]["body"] = ""
    live = Revision.objects.filter(state="published", entry__language=language)
    live = live.exclude(entry__kind="guide").filter(~Q(entry__kind="post") | Q(entry__slug=post))
    for kind, slug, data, pk in live.values_list("entry__kind", "entry__slug", "data", "pk"):
        rows[kind, slug] = dict(data, revision=pk)
    return rows


@transaction.atomic
def change(actor, language, kind, slug, action, data, files):
    operator(actor)
    operator(User.objects.select_for_update().get(pk=actor.pk))
    check_slot(language, kind, slug)
    slot, _ = Entry.objects.select_for_update().get_or_create(language=language, kind=kind, slug=slug)
    if str(slot.version) != data.get("version"):
        raise ValidationError("This item changed. Reload before editing.")
    current = slot.revision_set
    draft = current.filter(state="draft").first()
    live = current.filter(state="published").first()
    if action == "save":
        form = Editor(kind, slug, data, files)
        if not form.is_valid():
            raise ValidationError(form.errors.as_text())
        values = form.cleaned_data
        values.pop("version")
        image = values.pop("image", None)
        if kind in MEDIA:
            prior = draft or live
            if not image and prior:
                image = prior.image
            if values.pop("remove_image", False):
                image = None
            if not image and kind != "hero":
                raise ValidationError("Select an image first.")
            values["has_image"] = bool(image)
        current.filter(state="draft").update(state="archived")
        revision = current.create(author=actor, data=values, image=image)
    elif action == "publish" and draft:
        if (kind == "testimonial" or (kind == "page" and slug in LEGAL)) and data.get("approved") != "yes":
            raise ValidationError("Confirm independent legal review or permission to publish the quotation.")
        if kind == "post":
            category = Entry.objects.select_for_update().filter(
                language=language, kind="category", slug=draft.data["category"]
            ).first()
            if not category or not category.revision_set.filter(state="published").exists():
                raise ValidationError("Publish this category in the same language first.")
        current.filter(state="published").update(state="archived")
        revision = draft
        revision.state = "published"
        revision.save(update_fields=["state"])
    elif (action == "withdraw" and live) or (action == "discard" and draft):
        if action == "withdraw" and kind == "category" and Revision.objects.filter(
            entry__language=language, entry__kind="post", state="published", data__category=slug
        ).exists():
            raise ValidationError("Move or withdraw this category’s published articles first.")
        revision = live if action == "withdraw" else draft
        revision.state = "archived"
        revision.save(update_fields=["state"])
    else:
        raise ValidationError("Choose an available action.")
    slot.version += 1
    slot.save(update_fields=["version"])
    audit(actor, None, f"cms.{action}", f"{language}/{kind}/{slug} revision={revision.pk}")
