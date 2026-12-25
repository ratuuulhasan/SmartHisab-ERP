from django.core.management.base import BaseCommand

from apps.subscriptions.health import record_recovery


class Command(BaseCommand):
    help = "Record an externally checked backup or restore result now. Does not perform recovery."

    def add_arguments(self, parser):
        parser.add_argument("check", choices=["backup", "restore"])
        parser.add_argument("outcome", choices=["success", "failure"])

    def handle(self, *args, **options):
        record_recovery(options["check"], options["outcome"] == "failure")
        self.stdout.write("Recovery observation recorded.")
