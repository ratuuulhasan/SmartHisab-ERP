from collections import Counter
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from apps.engagement.models import Delivery
from apps.engagement.notifications import run_one
from apps.subscriptions.policy import maintenance_active


class Command(BaseCommand):
    help = "Process due, consented email/SMS jobs. Output contains counts only."

    def add_arguments(self,parser):
        parser.add_argument("--limit",type=int,default=100)
        parser.add_argument("--retry-unconfigured",action="store_true")

    def handle(self,*args,**options):
        if maintenance_active():
            self.stdout.write("Maintenance active. No jobs claimed.")
            return
        Delivery.objects.filter(state="sending",claimed__lt=timezone.now()-timedelta(hours=1)).update(state="uncertain")
        if options["retry_unconfigured"]:
            Delivery.objects.filter(state="unconfigured").update(state="pending")
        counts = Counter()
        for _ in range(min(1000,max(0,options["limit"]))):
            state = run_one()
            if not state:
                break
            counts[state] += 1
        self.stdout.write(str(dict(counts)))
