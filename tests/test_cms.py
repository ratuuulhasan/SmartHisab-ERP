from io import BytesIO

import pytest
from tests.mfa_fixtures import verified_session
from django.core.exceptions import PermissionDenied
from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import Client
from django.urls import reverse
from PIL import Image

from apps.authentication.models import User
from apps.subscriptions.models import Event
from apps.tenants.services import open_business
from apps.website.models import Entry, Revision
from apps.website.services import change

pytestmark = pytest.mark.django_db


@pytest.fixture
def editor(client):
    verified_session(client, User.objects.create_superuser("editor@example.invalid", "cms-fixture-only"))
    return client


def edit(kind, slug, lang="en"):
    return reverse("platform:website-edit", args=[lang, kind, slug])


def act(editor, endpoint, version, action="save", expected=302, **fields):
    response = editor.post(endpoint, {"version": version, "action": action, **fields})
    assert response.status_code == expected, response.content[:800]


def publish(editor, kind, slug, **fields):
    url = edit(kind, slug)
    act(editor, url, 0, **fields)
    act(editor, url, 1, "publish")


@pytest.mark.parametrize("slug", ["privacy", "terms", "refund", "retention"])
@pytest.mark.parametrize("lang", ["bn", "en"])
def test_policy_publication_boundary(editor, slug, lang):
    endpoint = edit("page", slug, lang)
    viewer = Client()
    path = reverse("public:" + slug)
    marker = f"Reviewed fixture {slug} {lang}"

    def visible(language):
        viewer.cookies["django_language"] = language
        response = viewer.get(path)
        assert response.status_code == 200
        return marker.encode() in response.content

    act(editor, endpoint, 0, title="Policy fixture", body=marker)
    act(editor, endpoint, 1, "publish", expected=400)
    assert not visible(lang)
    act(editor, endpoint, 1, "publish", approved="yes")
    assert visible(lang)
    assert not visible("bn" if lang == "en" else "en")
    act(editor, endpoint, 2, "withdraw")
    assert not visible(lang)


def test_platform_gate_and_revocation(client):
    url = edit("page", "about")
    assert client.get(url).status_code == 302
    actor = User.objects.create_user("shop@example.invalid", is_staff=True)
    open_business(actor, "Customer business")
    verified_session(client, actor)
    assert client.get("/platform/website/").status_code == 403
    act(client, url, 0, expected=403)
    actor.is_superuser = True
    User.objects.filter(pk=actor.pk).update(is_superuser=False)
    with pytest.raises(PermissionDenied):
        change(actor, "en", "page", "about", "save", {"version": "0"}, {})
    assert not Entry.objects.exists()


def test_editor_and_stale_writes(editor):
    viewer = Client()
    url = edit("page", "about")
    assert editor.get("/platform/website/").status_code == 200
    assert editor.get("/platform/website/?kind=faq&slug=new").url == edit("faq", "new")
    assert editor.get(edit("page", "unknown")).status_code == 404
    assert editor.get(url).status_code == 200
    csrf = Client(enforce_csrf_checks=True)
    verified_session(csrf, User.objects.get(is_superuser=True))
    act(csrf, url, 0, expected=403)
    act(editor, url, 0, title="Private draft", body="One", description='A "quote"')
    assert b"Private draft" in editor.get(url).content
    assert b"Private draft" not in editor.get("/about/?preview=1").content
    act(editor, url, 0, "publish", expected=400)
    act(editor, url, 1, "publish")
    act(editor, url, 2, title="Next draft", body="Two")
    html = viewer.get("/about/").content
    assert b"Private draft" in html and b"Next draft" not in html and b"&quot;quote&quot;" in html
    viewer.cookies["django_language"] = "bn"
    assert b"Private draft" not in viewer.get("/about/").content
    act(editor, url, 3, "discard")
    act(editor, url, 4, "withdraw")
    assert b"Private draft" not in editor.get("/about/").content
    assert Event.objects.filter(action__startswith="cms.", business=None).count() == 5


@pytest.mark.parametrize("kind,slug,fields", [
    ("faq", "new", dict(title="<script>alert(1)</script>", body="Answer", position=1)),
    ("social", "test", dict(title="Link", url="javascript:alert(1)", position=1)),
    ("social", "test", dict(title="Link", url="https://user@example.org/", position=1)),
    ("navigation", "test", dict(title="Link", destination="platform:dashboard", position=1)),
    ("brand", "site", dict(title="Name", color="red;x:y")),
    ("logo", "site", dict(image=SimpleUploadedFile("logo.png", b"<svg/>"))),
])
def test_rejected_input(editor, kind, slug, fields):
    act(editor, edit(kind, slug), 0, expected=400, **fields)
    assert not Revision.objects.exists()


@pytest.mark.parametrize("kind", ["logo", "favicon"])
def test_published_image_access(editor, kind):
    url = edit(kind, "site")
    file = BytesIO()
    Image.new("RGB", (100, 100)).save(file, format="PNG")
    upload = SimpleUploadedFile("photo.png", file.getvalue() + b"hidden-trailer")
    act(editor, url, 0, image=upload)
    pk = Revision.objects.get().pk
    private = reverse("platform:website-image", args=[pk])
    public = reverse("public:image", args=[pk])
    viewer = Client()
    assert viewer.get(public).status_code == 404
    assert viewer.get(private).status_code == 302
    assert viewer.get("/").content.count(b"smarthisab.svg") == 2
    assert editor.get(private).status_code == 200
    act(editor, url, 1, "publish")
    image = viewer.get(public)
    assert image["Content-Type"] == "image/png" and b"hidden-trailer" not in image.content
    assert public.encode() in viewer.get("/").content
    assert viewer.get("/").content.count(b"smarthisab.svg") == 1
    for path in ("/accounts/login/", "/platform/"):
        browser = viewer if path == "/accounts/login/" else editor
        assert public.encode() in browser.get(path).content
    act(editor, url, 2, "withdraw")
    assert public.encode() not in viewer.get("/accounts/login/").content
    assert viewer.get(public).status_code == 404
    assert viewer.get("/").content.count(b"smarthisab.svg") == 2


def test_blog_and_legal_publication(editor):
    url = edit("post", "first")
    act(editor, url, 0, title="Retail guide", body="Private notes", category="retail", position=1)
    assert editor.get("/blog/first/").status_code == 404
    act(editor, url, 1, "publish", expected=400)
    publish(editor, "category", "retail", title="Retail news", position=1)
    act(editor, url, 1, "publish")
    assert b"Retail guide" in editor.get("/blog/?category=retail").content
    assert b"Private notes" in editor.get("/blog/first/").content
    act(editor, edit("category", "retail"), 2, "withdraw", expected=400)
    act(editor, url, 2, "withdraw")
    assert editor.get("/blog/first/").status_code == 404
    legal = edit("page", "terms")
    act(editor, legal, 0, title="Revised terms", body="Private legal text")
    act(editor, legal, 1, "publish", expected=400)
    assert b"Private legal text" not in editor.get("/terms/").content
    act(editor, legal, 1, "publish", approved="yes")
    assert b"Private legal text" in editor.get("/terms/").content


def test_public_overrides(editor):
    publish(editor, "brand", "site", title="Custom identity", color="#841234")
    publish(editor, "hero", "home", title="Custom headline", body="Welcome", eyebrow="Retail", highlight="Today")
    publish(editor, "faq", "first", title="Extra question", body="Extra answer", position=0)
    publish(editor, "navigation", "first", title="Guide link", position=0, destination="demo")
    publish(editor, "notice", "announcement", title="Custom notice", body="Opening day")
    publish(editor, "social", "chat", title="Chat", position=1, url="https://wa.me/123")
    html = Client().get("/").content
    for marker in (b"Custom identity", b"#841234", b"Custom headline", b"Extra answer",
                   b"Guide link", b"Custom notice", b"https://wa.me/123"):
        assert marker in html
    assert b"Custom identity" not in editor.get("/app/").content


def test_publication_scope_and_consent(editor):
    url = edit("testimonial", "permission")
    act(editor, url, 0, title="Test only", body="Consent fixture", position=1)
    act(editor, url, 1, "publish", expected=400)
    assert b"Consent fixture" not in editor.get("/").content
    act(editor, url, 1, "publish", approved="yes")
    assert b"Consent fixture" in editor.get("/").content
    publish(editor, "feature", "inventory", title="Stock desk", body="Receiving",
            step_1="Inspect", step_2="Count", step_3="Record")
    assert b"Stock desk" in editor.get("/solutions/wholesale/").content
    assert b"Inspect" in editor.get("/features/inventory/").content
    publish(editor, "heading", "solutions", title="Browse", hidden="on")
    assert b'class="industries"' not in editor.get("/").content
    assert b'class="industries"' in editor.get("/solutions/").content
    bn = edit("page", "about", "bn")
    act(editor, bn, 0, title="পরিচিতি", body="বাংলা সংস্করণ")
    act(editor, bn, 1, "publish")
    assert "বাংলা সংস্করণ" not in editor.get("/about/").content.decode()
    editor.cookies["django_language"] = "bn"
    assert "বাংলা সংস্করণ" in editor.get("/about/").content.decode()
