"""Model an already verified staff session for unrelated permission tests."""
from uuid import uuid4

from apps.authentication.mfa import PROOF, binding
from apps.authentication.models import Factor


def verified_session(client, user):
    assert user.is_staff or user.is_superuser
    device, _ = Factor.objects.get_or_create(user=user, defaults={"nonce": uuid4(), "last_step": -1})
    client.force_login(user)
    session = client.session
    session[PROOF] = binding(user, device)
    session.save()
