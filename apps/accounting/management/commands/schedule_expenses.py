from django.core.exceptions import PermissionDenied
from django.core.management.base import BaseCommand, CommandError

from apps.accounting.recurring import due_candidates, generate_due
from apps.subscriptions.policy import maintenance_active


class Command(BaseCommand):
    help = "Create due monthly expense drafts. Never post expenses or initiate payments."

    def handle(self, *args, **options):
        if maintenance_active():
            self.stdout.write("Maintenance active. No jobs claimed.")
            return
        created = skipped = failed = 0
        for business, schedule in due_candidates().iterator(chunk_size=100):
            try:
                created += generate_due(business, schedule)
            except PermissionDenied:
                skipped += 1
            except Exception:
                # Each schedule has its own transaction. Keep customer data out of cron logs.
                failed += 1
                self.stderr.write(f"Expense schedule {schedule} failed")
        self.stdout.write(f"Drafts created: {created}. Ineligible schedules: {skipped}.")
        if failed:
            raise CommandError(f"{failed} schedules failed. Review and retry.")
