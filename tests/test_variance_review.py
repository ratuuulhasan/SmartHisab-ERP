from concurrent.futures import ThreadPoolExecutor
from threading import Barrier

import pytest
from django.core.exceptions import PermissionDenied
from django.db import IntegrityError, connections, transaction
from django.http import Http404

from apps.pos.models import VarianceApproval
from apps.pos.operations import operate
from apps.pos.variances import approve
from apps.subscriptions.models import Account
from apps.tenants.models import AccessEvent, BranchAccess, Role
from apps.trading.models import JournalTransfer
from tests.test_corrections import manager
from tests.test_pos import context, counter
from tests.test_trading import shop

pytestmark = pytest.mark.django_db


def enter(client, shop, actor):
    client.force_login(actor)
    client.post("/switch/business/", {"id": shop[1].pk})
    client.post("/switch/branch/", {"business": shop[1].pk, "id": shop[2].pk})
    return f"/pos/{shop[1].pk}/{shop[2].pk}/variances/"


def test_review_scope_replay_and_history(shop, counter, manager, client):
    shift = counter[0]
    operate(*context(shop), "close", {"shift": shift.pk, "counted": "24"})
    data = {"reason": "Count sheet 12", "confirm": "on"}
    base = enter(client, shop, shop[0])
    url = base + f"{shift.pk}/"
    assert client.post(url, data).status_code == 403
    enter(client, shop, manager)
    assert client.get(base).status_code == 403
    Role.objects.filter(business=shop[1]).update(grants=["pos.review"])
    assert url.encode() in client.get(base).content
    assert b"csrfmiddlewaretoken" in client.get(url).content
    assert client.post(url, {"reason": "Unconfirmed"}).status_code == 200
    assert not VarianceApproval.objects.exists()
    before = JournalTransfer.objects.count()
    for _ in range(2):
        assert client.post(url, data).status_code == 302
    assert JournalTransfer.objects.count() == before
    assert VarianceApproval.objects.get().reviewer == manager
    assert AccessEvent.objects.filter(action="pos.variance_approved").count() == 1
    assert b"Count sheet 12" in client.get(base+"?status=approved").content
    with pytest.raises(IntegrityError), transaction.atomic():
        VarianceApproval.objects.update(reason="Changed")
    BranchAccess.objects.filter(membership__user=manager).delete()
    assert client.get(base).status_code == 404


def test_review_boundaries(shop, counter, manager):
    shift = counter[0]
    Role.objects.filter(business=shop[1]).update(grants=["pos.review"])
    args = (manager, *context(shop)[1:], shift.pk, "Reason")
    with pytest.raises(Http404):
        approve(*args)
    operate(*context(shop), "close", {"shift": shift.pk, "counted": "25"})
    with pytest.raises(Http404):
        approve(*args)
    with pytest.raises(IntegrityError), transaction.atomic():
        VarianceApproval.objects.create(business=shop[1], shift=shift, reviewer=manager, reason="Empty")
    Account.objects.filter(business=shop[1]).update(cancelled=True)
    with pytest.raises(PermissionDenied):
        approve(*args)


@pytest.mark.django_db(transaction=True)
def test_concurrent_review(shop, counter, manager):
    shift = counter[0]
    operate(*context(shop), "close", {"shift": shift.pk, "counted": "30"})
    Role.objects.filter(business=shop[1]).update(grants=["pos.review"])
    barrier = Barrier(2)

    def submit(_):
        try:
            barrier.wait(timeout=10)
            return approve(manager, *context(shop)[1:], shift.pk, "Evidence 24").pk
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=2) as pool:
        assert len(set(pool.map(submit, range(2)))) == 1
    assert AccessEvent.objects.filter(action="pos.variance_approved").count() == 1
