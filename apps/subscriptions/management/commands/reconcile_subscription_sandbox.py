from django.core.management.base import BaseCommand, CommandError

from apps.subscriptions.reconciliation import reconcile_one


class Command(BaseCommand):
    help = "Query due sandbox subscriptions without altering real coverage."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=10)

    def handle(self, *args, limit, **options):
        if not 1 <= limit <= 100:
            raise CommandError("Limit must be 1–100.")
        count = 0
        while count < limit and reconcile_one():
            count += 1
        self.stdout.write(f"Processed {count} sandbox checks")
