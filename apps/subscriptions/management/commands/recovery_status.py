"""Report missing or unhealthy operations evidence without refreshing any heartbeat."""
import json

from django.core.management.base import BaseCommand, CommandError
from django.db import DatabaseError
from django.utils import timezone

from apps.subscriptions.health import summary


class Command(BaseCommand):
    help = "Report queue, server error and recovery status. Does not record success."
    requires_system_checks = []

    def handle(self, *args, **options):
        try:
            report = summary(timezone.now())
        except DatabaseError:
            raise CommandError("Health data unavailable. Check database and monitor connectivity.") from None
        result = {row["kind"]: row["status"] for row in report["checkpoints"]}
        result.update(http_errors=report["errors"], queue_attention=report["pending"])
        self.stdout.write(json.dumps(result, sort_keys=True))
        if report["attention"]:
            raise CommandError("Operations attention required. Review platform health.")
