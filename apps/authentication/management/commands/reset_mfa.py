"""Issue an emergency replacement credential only after out-of-band identity review."""
from datetime import timedelta
import getpass
import re
import secrets

from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.authentication.mfa import digest
from apps.authentication.models import Factor, FactorEvent, User


class Command(BaseCommand):
    help = "Issue a single-use, 15 minute replacement code after verified identity review."

    def add_arguments(self, parser):
        parser.add_argument("user_id", type=int)
        parser.add_argument("--ticket", required=True)

    def handle(self, user_id, ticket, **options):
        if not re.fullmatch(r"[a-zA-Z0-9_-]{3,64}", ticket):
            raise CommandError("Supply the reviewed case ID only.")
        if not self.stdout.isatty():
            raise CommandError("Use a private interactive terminal without output capture.")
        code = secrets.token_hex(16)
        with transaction.atomic():
            user = User.objects.select_for_update().filter(pk=user_id, is_active=True).first()
            factor = Factor.objects.select_for_update().filter(user_id=user_id).first()
            if not user or not factor:
                raise CommandError("No active enrolled account.")
            factor.reset_digest = digest(user, code)
            factor.reset_until = timezone.now() + timedelta(minutes=15)
            factor.save(update_fields=["reset_digest", "reset_until"])
            FactorEvent.objects.create(user=user, action="reset_issued", ticket=ticket,
                                       operator=getpass.getuser()[:120])
        self.stdout.write(code)
