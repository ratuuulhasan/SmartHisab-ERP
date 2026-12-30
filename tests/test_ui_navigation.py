"""UI-33.29. Exercise rendered destinations on synthetic shops only."""
from html.parser import HTMLParser
from urllib.parse import urldefrag

import pytest
from django.urls import reverse

from apps.authentication.models import User
from apps.website.catalog import PAGES
from apps.website.services import change
from tests.mfa_fixtures import verified_session
from tests.test_reporting import login
from tests.test_trading import shop
from tests.test_warehouse_access import staff

pytestmark = pytest.mark.django_db


class Page(HTMLParser):
    def __init__(self, response):
        super().__init__()
        self.ids = set()
        self.links = {"aside": [], "header": [], "footer": []}
        self.area = None
        self.feed(response.content.decode())

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if "id" in attrs:
            self.ids.add(attrs["id"])
        if tag in self.links:
            self.area = tag if tag != "aside" or attrs.get("id") == "rail" else None
        if self.area and tag == "a":
            self.links[self.area].append(attrs["href"])

    def handle_endtag(self, tag):
        if self.area == tag:
            self.area = None


@pytest.mark.parametrize("language", ["en", "bn"])
def test_published_header_and_footer_destinations(client, language):
    editor = User.objects.create_superuser("publisher@example.invalid", None)
    client.cookies["django_language"] = language
    for index, destination in enumerate(PAGES):
        for kind in ("navigation", "footer"):
            slug = f"fixture-{index}"
            change(editor, language, kind, slug, "save",
                   dict(version="0", title=f"Menu {index}", position=index, destination=destination), {})
            change(editor, language, kind, slug, "publish", dict(version="1"), {})
    page = Page(client.get("/"))
    for key in PAGES:
        url = reverse("public:" + key)
        assert url in page.links["header"] and url in page.links["footer"]
        response = client.get(url)
        assert response.status_code == 200 and f'lang="{language}"' in response.content.decode()


@pytest.mark.parametrize("language", ["en", "bn"])
@pytest.mark.parametrize("role", ["owner", "cashier", "supervisor", "platform"])
def test_sidebar_destinations(client, shop, staff, role, language):
    member, _, worker = staff
    client.cookies["django_language"] = language
    if role == "platform":
        verified_session(client, User.objects.create_superuser("operator@example.invalid", None))
        home = reverse("platform:dashboard")
    else:
        member.role.grants = (["correct.approve", "correct.post"] if role == "supervisor"
                              else ["pos.sell", "warehouse.view"])
        member.role.save()
        login(client, shop if role == "owner" else worker)
        home = reverse("workspace:home")
    links = Page(client.get(home)).links["aside"]
    assert home in links
    if role == "platform":
        assert reverse("workspace:home") not in links
        assert reverse("platform:support") in links
    else:
        assert not any(url.startswith("/platform/") for url in links)
        assert client.get("/platform/").status_code == 403
        pair = [shop[1].pk, shop[2].pk]
        station = reverse("pos", args=pair)
        assert (station in links) == (role != "supervisor")
        assert (reverse("corrections", args=pair) in links) == (role != "cashier")
        if role == "supervisor":
            assert client.get(station).status_code == 403
        billing = reverse("billing", args=[shop[1].pk])
        assert (billing in links) == (role == "owner")
        if role in ("cashier", "supervisor"):
            assert client.get(billing).status_code in (403, 404)
            assert home + "#team" not in links
    pages = {}
    for link in links:
        url, anchor = urldefrag(link)
        assert url.startswith("/") and not url.startswith("//")
        if url not in pages:
            response = client.get(url)
            assert response.status_code == 200, (role, link)
            assert f'lang="{language}"' in response.content.decode()
            pages[url] = Page(response)
        if anchor:
            assert anchor in pages[url].ids, (role, link)
