from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.subscriptions.reminders import deliver_one, schedule


class Command(BaseCommand):
    help = "Create subscription notices and process opt-in email for active owners."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=50)

    def handle(self, *args, limit, **options):
        if not 1 <= limit <= 500:
            raise CommandError("Choose a limit between 1 and 500.")
        created = schedule(limit, timezone.now())
        processed = 0
        while processed < limit and deliver_one(timezone.now()):
            processed += 1
        self.stdout.write(f"New notices {created}, email jobs processed {processed}")
