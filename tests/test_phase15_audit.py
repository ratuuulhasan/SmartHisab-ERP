"""Phase 15 evidence on disposable PostgreSQL data only. No provider calls."""
from collections import Counter, deque
from decimal import Decimal
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit

import pytest
from tests.mfa_fixtures import verified_session
from django.db.models import Sum
from django.db import connection
from django.test.utils import CaptureQueriesContext
from django.urls import resolve, Resolver404
from django.test import Client

from apps.accounting.reports import REPORTS
from apps.authentication.models import User
from apps.pos.services import post
from apps.trading.models import Balance, Movement
from tests.test_accounting import book, reports
from tests.test_pos import context, counter, sale
from tests.test_trading import command, line, shop

pytestmark = pytest.mark.django_db


class Controls(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = Counter()
        self.targets = []
        self.unprotected = 0
        self.needs_token = False

    def handle_endtag(self, tag):
        if tag == "form":
            self.unprotected += int(self.needs_token)
            self.needs_token = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("a", "button", "input", "select", "form", "nav"):
            self.tags[tag] += 1
        if tag == "form" and a.get("method", "get").lower() == "post":
            self.needs_token = True
        if tag == "input" and a.get("name") == "csrfmiddlewaretoken":
            self.needs_token = False
        if tag in ("a", "form"):
            self.targets.append((tag, a.get("href" if tag == "a" else "action", "")))


def crawl(client, role, roots):
    queue = deque(roots)
    seen, failures, tags, codes = set(), set(), Counter(), Counter()
    while queue:
        path = queue.popleft()
        if path in seen:
            continue
        seen.add(path)
        assert len(seen) < 900
        response = client.get(path)
        codes[response.status_code] += 1
        if response.status_code >= 400:
            failures.add((path, response.status_code))
        if response.status_code != 200 or "text/html" not in response.get("Content-Type", ""):
            continue
        parser = Controls()
        parser.feed(response.content.decode())
        tags.update(parser.tags)
        if parser.unprotected:
            failures.add((path, "Review POST CSRF fields"))
        for tag, link in parser.targets:
            url = urlsplit(urljoin(path, link))
            if url.netloc or url.scheme or not url.path.startswith("/"):
                continue
            try:
                resolve(url.path)
            except Resolver404:
                failures.add((url.path, "unresolved"))
                continue
            if tag == "a" and link and not link.startswith("#"):
                queue.append(url.path + ("?" + url.query if url.query else ""))
    print("AUDIT", role, "responses", dict(codes), "tags", dict(tags), "exceptions", sorted(failures))
    assert not failures


def test_navigation(shop, counter):
    user, business, branch, *_ = shop
    crawl(Client(), "visitor", ["/", "/signup/", "/accounts/login/", "/accounts/reset/",
                               "/demo/request/", "/contact/sales/"])
    bn = Client()
    bn.cookies["django_language"] = "bn"
    crawl(bn, "visitor-bn", ["/", "/signup/", "/accounts/login/", "/accounts/reset/",
                             "/demo/request/", "/contact/sales/"])
    admin = Client()
    verified_session(admin, User.objects.create_superuser("audit@example.invalid", "fixture-only"))
    crawl(admin, "operator", ["/platform/"])
    owner = Client()
    owner.force_login(user)
    assert owner.post("/switch/business/", {"id": business.pk}).status_code == 302
    assert owner.post("/switch/branch/", {"business": business.pk, "id": branch.pk}).status_code == 302
    crawl(owner, "owner", ["/app/", f"/billing/{business.pk}/"] +
          [f"/books/{business.pk}/{branch.pk}/reports/{kind}/" for kind in REPORTS])


def test_purchase_to_sale_independent_totals(shop, counter):
    shift, item, _ = counter
    contact = shop[4]
    # Initial A 3 x 4 and B 2 x 5. Add A 2 x 7 plus freight 1.50.
    order = command(shop, "order", warehouse=shop[3].pk, contact=contact.pk, lines=[line(item, 2, 7)])
    receipt = command(shop, "receive", source=order.pk, lines=[line(item, 2)], landed="1.50")
    assert receipt.total == Decimal("15.50")
    data = sale(shift, item, expected="20", lines=[line(item, 2)], cash="5", bank="6", customer=contact.pk)
    invoice = post(*context(shop), "sale", data)
    assert post(*context(shop), "sale", data).pk == invoice.pk
    invoice.refresh_from_db()
    assert invoice.due == 9
    stock = Balance.objects.get(variant=item)
    assert (stock.qty, stock.value) == (3, Decimal("16.50"))
    assert Movement.objects.filter(variant=item).aggregate(q=Sum("qty"), v=Sum("value")) == {
        "q": stock.qty, "v": stock.value}
    assert reports(shop, "stock")[1]["rows"] == [(Decimal("26.50"), Decimal("26.50"), 0)]
    assert reports(shop, "parties")[0]["rows"][0][1:] == (9, Decimal("15.50"), 9, Decimal("15.50"), 0, 0)
    assert reports(shop, "profit")[0]["rows"][-1][-1] == 9
    assets, claims = reports(shop, "balance")
    assert assets["rows"][-1][-1] == claims["rows"][-1][-1] == Decimal("46.50")
    assert reports(shop, "cash")[0]["rows"][-1][-1] == 11


def test_ledger_delivery_observations(shop, client):
    user, business, branch, *_ = shop
    client.force_login(user)
    client.post("/switch/business/", {"id": business.pk})
    client.post("/switch/branch/", {"business": business.pk, "id": branch.pk})
    for n in range(31):
        book(shop, "journal", debit="Bank", credit="Opening equity", amount=1, reason=f"Audit {n}")
    path = f"/books/{business.pk}/{branch.pk}/reports/ledger/"
    with CaptureQueriesContext(connection) as captured:
        page = client.get(path)
    queries = list(captured)
    assert queries
    first = client.get("/api/v1" + path, {"page": 1})
    api = client.get("/api/v1" + path, {"page": 2})
    assert first.status_code == api.status_code == page.status_code == 200
    first_rows = first.json()["tables"][0]["rows"]
    second_rows = api.json()["tables"][0]["rows"]
    assert (len(first_rows), len(second_rows)) == (25, 6)
    assert len({row[1] for row in first_rows + second_rows}) == 31
    assert first.json()["next"] == 2 and api.json()["previous"] == 1
    assert api.json()["count"] == 31 and api.json()["next"] is None
    assert not any("FOR UPDATE" in q["sql"] for q in queries)
    assert client.get("/api/v1" + path, {"page": 0}).status_code == 400
    assert client.get("/api/v1" + path, {"page": 3}).status_code == 404
    assert client.get("/api/v1" + path, {"account": "Bank", "page": 2}).json()["tables"][0]["rows"][-1][-1] == "31.00"
    assert client.get(path + "export/csv/?page=2").content.count(b"Audit ") == 31
    for response in (first, api, page):
        assert {"private", "no-store"} <= set(response["Cache-Control"].split(", "))
    print("AUDIT ledger", "html rows", len(page.context["tables"][0]["page"]),
          "API rows page=2", len(api.json()["tables"][0]["rows"]), "same pages", first.json() == api.json(),
          "html queries", len(queries),
          "business locks", sum("FOR UPDATE" in q["sql"] and "tenants_business" in q["sql"] for q in queries),
          "cache", page.get("Cache-Control"), api.get("Cache-Control"))
    assert reports(shop, "balance")[0]["rows"][-1][-1] == 31
