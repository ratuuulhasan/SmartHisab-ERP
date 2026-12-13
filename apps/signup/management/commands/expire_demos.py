from django.core.management.base import BaseCommand
from django.db import transaction
from django.utils import timezone

from apps.signup.models import DemoBusiness


class Command(BaseCommand):
    help = "Remove up to 500 expired demo stores and their synthetic sales."

    @transaction.atomic
    def handle(self, **options):
        now = timezone.now()
        ids = list(DemoBusiness.objects.select_for_update(skip_locked=True).filter(
            expires__lte=now).order_by("expires", "pk").values_list("pk", flat=True)[:500])
        DemoBusiness.objects.filter(pk__in=ids, expires__lte=now).delete()
        self.stdout.write(f"Expired demo stores {len(ids)}")
