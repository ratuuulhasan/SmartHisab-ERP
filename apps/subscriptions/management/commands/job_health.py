import json
from datetime import timedelta

from django.core.management.base import BaseCommand, CommandError
from django.db.models import Q
from django.utils import timezone

from apps.engagement.models import Delivery
from apps.integrations.models import Job
from apps.subscriptions.models import ExpiryNotice, SandboxAttempt


class Command(BaseCommand):
    help = "Read-only queue health for cron. Exit nonzero for stale or review-required work."

    def add_arguments(self, parser):
        parser.add_argument("--minutes", type=int, default=30)

    def handle(self, *args, **options):
        if not 1 <= options["minutes"] <= 10080:
            raise CommandError("Use a threshold of 1 to 10080 minutes.")
        now = timezone.now()
        cutoff = now - timedelta(minutes=options["minutes"])
        alerts = {
            "integrations": Job.objects.filter(
                Q(state__in=["blocked","review"]) | Q(state="running", ready__lt=now)
                | Q(state="pending", ready__lt=cutoff)).count(),
            "messages": Delivery.objects.filter(
                Q(state__in=["failed","uncertain","unconfigured"]) | Q(state="sending", claimed__lt=cutoff)
                | (Q(state="pending", due__lt=cutoff) &
                   (Q(next_attempt__isnull=True) | Q(next_attempt__lt=cutoff)))).count(),
            "reminders": ExpiryNotice.objects.filter(
                Q(delivery="review") | Q(delivery="sending", claimed__lt=cutoff)
                | Q(delivery="queued", created__lt=cutoff)).count(),
            "sandbox": SandboxAttempt.objects.filter(
                Q(state="review") | Q(state__in=["waiting","checking"], due__lt=cutoff)).count(),
        }
        self.stdout.write(json.dumps(alerts, sort_keys=True))
        if any(alerts.values()):
            raise CommandError("Queue attention required. Reconcile ambiguous deliveries before retry.")
