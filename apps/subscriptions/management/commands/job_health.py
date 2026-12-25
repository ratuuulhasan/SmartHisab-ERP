import json
from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.subscriptions.health import queue_counts, record_monitor
from config.trace import record


class Command(BaseCommand):
    help = "Check queues. With --record, include monthly drafts and save platform monitoring evidence."

    def add_arguments(self, parser):
        parser.add_argument("--minutes", type=int, default=30)
        parser.add_argument("--record", action="store_true")

    def handle(self, *args, **options):
        if not 1 <= options["minutes"] <= 10080:
            raise CommandError("Use a threshold of 1 to 10080 minutes.")
        if options["record"] and options["minutes"] != 30:
            raise CommandError("Recorded checks use the platform 30-minute threshold.")
        now = timezone.now()
        alerts = queue_counts(now, options["minutes"], expenses=options["record"])
        if options["record"]:
            record_monitor(alerts, now)
            for queue, count in alerts.items():
                record(queue, "attention" if count else "clear", count=count)
        self.stdout.write(json.dumps(alerts, sort_keys=True))
        if any(alerts.values()):
            raise CommandError("Queue attention required. Reconcile ambiguous deliveries before retry.")
