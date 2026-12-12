from django.core.management.base import BaseCommand
from apps.integrations.services import queue_refresh, run_one


class Command(BaseCommand):
    help = "Process due integration jobs for local provider simulations"

    def add_arguments(self, parser):
        parser.add_argument("--limit", type=int, default=100)
        parser.add_argument("--refresh", action="store_true", help="Queue eligible mapped WooCommerce products")

    def handle(self, *args, **options):
        count = 0
        if options["refresh"]:
            queue_refresh()
        while count < options["limit"] and run_one():
            count += 1
        self.stdout.write(str(count))
