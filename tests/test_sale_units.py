from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
from threading import Barrier
from uuid import uuid4

import pytest
from django.core.exceptions import PermissionDenied, ValidationError
from django.db import connections
from django.utils import timezone

from apps.pos.services import post
from apps.subscriptions.models import Coverage, Edition, Feature, MeterEvent, Package, PlatformSettings
from apps.subscriptions.policy import policy, usage
from apps.trading.models import Balance, PostingEvent
from tests.test_pos import context, counter, sale
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


@pytest.fixture
def configured_trial(db):
    plan = Edition.objects.create(package=Package.objects.create(name="One sale"), revision=1,
                                  trial_days=7, features=list(Feature.values), limits={"usage_units": 1})
    PlatformSettings.objects.create(pk=1, trial=plan)
    return plan


def test_unit_replay_collection_rollback_expiry_and_reset(shop, counter, monkeypatch):
    shift, item, _ = counter
    business = shop[1]
    ctx = context(shop)
    data = sale(shift, item, customer=shop[4].pk, cash=0)
    with monkeypatch.context() as patch:
        def fail(**kwargs):
            raise RuntimeError("Rollback after metering")
        patch.setattr(PostingEvent.objects, "create", fail)
        with pytest.raises(RuntimeError):
            post(*ctx, "sale", data)
    assert not MeterEvent.objects.exists()
    receipt = post(*ctx, "sale", data)
    assert post(*ctx, "sale", data) == receipt
    post(*ctx, "collection", {"key": str(uuid4()), "shift": shift.pk,
                               "invoice": receipt.document_id, "cash": "10"})
    with pytest.raises(ValidationError, match="POS sales"):
        post(*ctx, "sale", sale(shift, item))
    assert ("usage_units", 1, 1) in usage(business, policy(business))
    assert MeterEvent.objects.get().delta == 1
    term = policy(business).term
    term.ends = timezone.now() - timedelta(days=1)
    term.starts = term.ends - timedelta(days=7)
    term.save()
    with pytest.raises(PermissionDenied):
        post(*ctx, "sale", sale(shift, item))
    upgraded = Edition.objects.create(package=term.edition.package, revision=2, features=list(Feature.values),
                                      limits={"usage_units": 3})
    Coverage.objects.create(business=business, edition=upgraded, kind="paid", starts=timezone.now(),
                            ends=timezone.now()+timedelta(days=30))
    assert post(*ctx, "sale", data) == receipt
    assert ("usage_units", 0, 3) in usage(business, policy(business))
    post(*ctx, "sale", sale(shift, item))
    assert ("usage_units", 1, 3) in usage(business, policy(business))


@pytest.mark.django_db(transaction=True)
def test_last_sale_unit_race(shop, counter):
    shift, item, _ = counter
    barrier = Barrier(2)

    def attempt(_):
        try:
            barrier.wait(timeout=10)
            post(*context(shop), "sale", sale(shift, item))
            return True
        except ValidationError as exc:
            assert "POS sales" in str(exc)
            return False
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sum(pool.map(attempt, range(2))) == 1
    assert MeterEvent.objects.get().delta == 1 and Balance.objects.get(variant=item).qty == 2
