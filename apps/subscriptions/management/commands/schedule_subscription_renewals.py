from django.core.management.base import BaseCommand, CommandError
from django.utils import timezone

from apps.subscriptions.billing import scheduled_invoice
from apps.subscriptions.models import Account


class Command(BaseCommand):
    help = "Issue due, owner-authorized renewal invoices without collecting payments."

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=200)

    def handle(self, *args, **options):
        limit = options["limit"]
        if limit < 1:
            raise CommandError("limit must be positive")
        now = timezone.now()
        due = list(Account.objects.filter(business__active=True, cancelled=False, invoice_due__lte=now)
                   .order_by("invoice_due", "pk").values_list("pk", flat=True)[:limit])
        count = sum(scheduled_invoice(pk, now) for pk in due)
        self.stdout.write(f"Processed {count} scheduled renewals.")
