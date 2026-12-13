"""Defensive acceptance tests using synthetic records and PostgreSQL transactions."""
from concurrent.futures import ThreadPoolExecutor
from datetime import timedelta
import re
from unittest.mock import patch

import pytest
from django.contrib.auth.tokens import default_token_generator
from django.core import mail
from django.db import DatabaseError, OperationalError, connections, transaction
from django.test import Client
from psycopg.errors import DeadlockDetected

from apps.authentication.models import User
from apps.catalogue.models import Product, Variant
from apps.pos import services
from apps.pos.models import Receipt
from apps.tenants.models import Business
from apps.trading.models import Balance, Document, PostingEvent
from tests.test_pos import context, counter, sale
from tests.test_reporting import login
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


def test_reset_expiration_and_session_revocation(client, settings):
    settings.EMAIL_BACKEND = "django.core.mail.backends.locmem.EmailBackend"
    user = User.objects.create_user("reset@example.invalid","temporary-secret")
    client.force_login(user)
    fresh = Client()
    assert fresh.post("/accounts/reset/", {"email":user.email}).status_code == 302
    path = re.search(r"https?://[^/]+(/\S+)",mail.outbox[-1].body)[1]
    later = default_token_generator._now() + timedelta(seconds=settings.PASSWORD_RESET_TIMEOUT+10)
    with patch.object(default_token_generator,"_now",return_value=later):
        assert b"expired" in fresh.get(path,follow=True).content
    page = fresh.get(path)
    password = "Changed-strong-passphrase-6048!"
    assert fresh.post(page.url,dict(new_password1=password,new_password2=password)).status_code==302
    assert client.get("/api/v1/auth/me/").status_code==403
    assert b"expired" in fresh.get(path,follow=True).content


def test_literal_search_and_escaped_html(client,shop):
    base = login(client,shop)
    variant = shop[5][0]
    literal = "O'Brien <sample> & 100%"
    Product.objects.filter(pk=variant.product_id).update(name=literal)
    path = f"/api/v1/pos/{shop[1].pk}/{shop[2].pk}/items/"
    assert [r["variant"] for r in client.get(path,{"q":literal}).json()]==[variant.pk]
    command(shop,"opening",warehouse=shop[3].pk,lines=[line(variant,1,1)])
    html = client.get(base+"inventory/").content
    assert b"&lt;sample&gt; &amp; 100%" in html and b"<sample>" not in html


@pytest.mark.django_db(transaction=True)
def test_business_lock_and_transient_retry(shop,counter,monkeypatch):
    shift, item, _ = counter
    def contender():
        try:
            with transaction.atomic():
                Business.objects.select_for_update(nowait=True).get(pk=shop[1].pk)
        except DatabaseError as exc:
            return exc.__cause__.sqlstate
        finally:
            connections.close_all()

    with ThreadPoolExecutor(max_workers=1) as pool:
        with transaction.atomic():
            services.scope(*context(shop),write=True)
            assert pool.submit(contender).result(timeout=10)=="55P03"
        assert pool.submit(contender).result(timeout=10) is None

    original = services._post
    attempts = []
    def retry(*args,**kwargs):
        result = original(*args,**kwargs)
        attempts.append(result.pk)
        if len(attempts)==1:
            raise OperationalError("transient") from DeadlockDetected()
        return result
    monkeypatch.setattr(services,"_post",retry)
    data = sale(shift,item)
    posted = services.post(*context(shop),"sale",data)
    assert len(attempts)==2 and not Receipt.objects.filter(pk=attempts[0]).exists()
    assert Receipt.objects.get()==posted and Balance.objects.get(variant=item).qty==2
    assert Document.objects.filter(operation="sale").count()==1
    assert PostingEvent.objects.filter(document=posted.document).count()==1


def test_inventory_pages_and_legacy_shape(shop,client):
    base = login(client,shop)
    item = shop[5][0]
    lines = [line(item,1,4)]
    for i in range(25):
        p = Product.objects.create(business=shop[1],name=f"Item {i}",unit=item.product.unit,kind="simple")
        variant = Variant.objects.create(business=shop[1],product=p,sku=f"B{i}",barcode=f"C{i}",retail=10)
        lines.append(line(variant,1,4))
    command(shop,"opening",warehouse=shop[3].pk,lines=lines)
    url = "/api/v1"+base+"inventory/"
    first = client.get(url,{"page":1}).json()
    second = client.get(url,{"page":2}).json()
    assert first["count"]==26 and first["next"]==2 and second["previous"]==1
    assert len(first["tables"][0]["rows"])==25
    assert first["tables"][0]["rows"]+second["tables"][0]["rows"]==client.get(url).json()["tables"][0]["rows"]
    assert client.get(url,{"page":0}).status_code==400
    assert client.get(url,{"page":3}).status_code==404
