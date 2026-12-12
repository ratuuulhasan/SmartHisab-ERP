from django.conf import settings
from django.db import models


class Entry(models.Model):
    language = models.CharField(max_length=2, choices=settings.LANGUAGES)
    kind = models.SlugField(max_length=24)
    slug = models.SlugField(max_length=64)
    version = models.PositiveIntegerField(default=0)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["language", "kind", "slug"], name="website_slot"),
        ]


class Revision(models.Model):
    entry = models.ForeignKey(Entry, on_delete=models.PROTECT)
    author = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    created = models.DateTimeField(auto_now_add=True)
    state = models.CharField(max_length=12, default="draft")
    data = models.JSONField()
    image = models.BinaryField(null=True)

    class Meta:
        constraints = [
            models.CheckConstraint(condition=models.Q(state__in=["draft", "published", "archived"]),
                                   name="website_revision_state"),
            models.UniqueConstraint(fields=["entry", "state"], condition=~models.Q(state="archived"),
                                    name="website_current_revision"),
        ]
        indexes = [models.Index(fields=["state", "entry"])]
