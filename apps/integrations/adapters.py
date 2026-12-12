"""Local provider doubles. No network clients or credentials are used by these adapters."""
from typing import Protocol
from django.db import transaction
from .models import Mapping, MockObject


class Conflict(Exception):
    """The provider state requires operator review."""


class TemporaryFailure(Exception):
    """The adapter guarantees this operation may be retried with the same key."""


class Provider(Protocol):
    def send(self, connection, kind, reference, payload, previous): ...


class MockProvider:
    kinds = ()
    prefix = ""

    @transaction.atomic
    def send(self, connection, kind, reference, payload, previous):
        if kind not in self.kinds:
            raise Conflict("Unsupported operation")
        remote, created = MockObject.objects.select_for_update().get_or_create(
            connection=connection, kind=kind, reference=reference, defaults={"payload": payload})
        if not created and remote.payload != payload:
            if previous is None or remote.payload != previous:
                raise Conflict("Provider object changed since the previous sync")
            remote.payload = payload
            remote.save(update_fields=["payload"])
        return self.prefix + str(remote.pk)


class WooCommerceMock(MockProvider):
    kinds = ("product", "variation")


class PaymentMock(MockProvider):
    kinds = ("payment",)
    prefix = "pi_mock_"


class CourierMock(MockProvider):
    kinds = ("shipment",)
    prefix = "shp_mock_"


PROVIDERS: dict[str, Provider] = {"woo": WooCommerceMock(), "payment": PaymentMock(), "courier": CourierMock()}


def project(connection, kind, local, payload):
    local = str(local)
    mapped = Mapping.objects.filter(connection=connection, kind=kind, local=local).first()
    remote = PROVIDERS[connection.provider].send(connection, kind, local, payload, mapped.snapshot if mapped else None)
    Mapping.objects.update_or_create(connection=connection, kind=kind, local=local,
                                     defaults={"remote": remote, "snapshot": payload})
    return remote
