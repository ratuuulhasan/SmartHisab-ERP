from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.subscriptions.billing import lock_business
from apps.subscriptions.models import Account
from apps.subscriptions.policy import refresh


class Command(BaseCommand):
    help = "Process a bounded batch of due trial, renewal, grace and expiry transitions."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=200)

    def handle(self, *args, **options):
        limit = options["limit"]
        if limit < 1:
            raise CommandError("limit must be positive")
        now = timezone.now()
        ids = list(Account.objects.filter(next_check__lte=now).order_by("next_check", "pk").values_list("pk", flat=True)[:limit])
        processed = 0
        for pk in ids:
            with transaction.atomic():
                business = lock_business(pk)
                if Account.objects.filter(pk=pk, next_check__lte=now).exists():
                    refresh(business, now)
                    processed += 1
        self.stdout.write(f"Processed {processed} scheduled subscriptions.")
