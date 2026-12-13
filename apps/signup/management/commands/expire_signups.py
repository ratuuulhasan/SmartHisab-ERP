from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.signup.models import Application


class Command(BaseCommand):
    help = "Remove up to 500 expired, unverified applications. Run repeatedly via cron."

    def handle(self, *args, **options):
        stale = Application.objects.filter(verified__isnull=True, expires__lte=timezone.now())
        ids = list(stale.order_by("expires").values_list("pk", flat=True)[:500])
        count, _ = stale.filter(pk__in=ids).delete()
        self.stdout.write(str(count))
