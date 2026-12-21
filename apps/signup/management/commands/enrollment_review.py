from django.core.exceptions import ValidationError
from django.core.management.base import BaseCommand, CommandError
from apps.signup.readiness import fingerprint


class Command(BaseCommand):
    help = "Print the public enrollment review fingerprint. This does not grant approval."

    def handle(self, **options):
        try:
            return fingerprint()
        except ValidationError as exc:
            raise CommandError(" ".join(exc.messages)) from exc
