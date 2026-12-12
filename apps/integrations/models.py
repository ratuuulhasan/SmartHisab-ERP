import uuid
from django.conf import settings
from django.db import models
from django.utils import timezone
from apps.tenants.models import Branch


class Connection(models.Model):
    """A branch owns exactly one local simulation for each configured provider."""
    public_id = models.UUIDField(default=uuid.uuid4, unique=True, editable=False)
    branch = models.ForeignKey(Branch, on_delete=models.PROTECT)
    provider = models.CharField(max_length=16)
    operator = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    enabled = models.BooleanField(default=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["branch", "provider"], name="integration_branch_provider")]


class Mapping(models.Model):
    connection = models.ForeignKey(Connection, on_delete=models.PROTECT)
    kind = models.CharField(max_length=16)
    local = models.CharField(max_length=80)
    remote = models.CharField(max_length=100)
    snapshot = models.JSONField(default=dict)

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=["connection", "kind", "local"], name="integration_local_mapping"),
            models.UniqueConstraint(fields=["connection", "kind", "remote"], name="integration_remote_mapping"),
        ]


class Job(models.Model):
    connection = models.ForeignKey(Connection, on_delete=models.PROTECT)
    actor = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.PROTECT)
    key = models.CharField(max_length=160)
    operation = models.CharField(max_length=20)
    payload = models.JSONField()
    state = models.CharField(max_length=16, default="pending")
    attempts = models.PositiveIntegerField(default=0)
    ready = models.DateTimeField(default=timezone.now, db_index=True)
    lease = models.UUIDField(null=True)
    detail = models.CharField(max_length=160, blank=True)

    class Meta:
        constraints = [models.UniqueConstraint(fields=["connection", "key"], name="integration_job_key")]


class MockObject(models.Model):
    """Durable local provider state, separate from the ERP mapping and job transaction."""
    connection = models.ForeignKey(Connection, on_delete=models.CASCADE)
    kind = models.CharField(max_length=16)
    reference = models.CharField(max_length=80)
    payload = models.JSONField()

    class Meta:
        constraints = [models.UniqueConstraint(fields=["connection", "kind", "reference"], name="integration_mock_ref")]
