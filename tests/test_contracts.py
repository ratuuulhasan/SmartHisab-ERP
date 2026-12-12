import json
from pathlib import Path

import pytest
from django.urls import resolve

from apps.authentication.models import User
from apps.tenants.models import AccessEvent, Branch
from apps.tenants.services import open_business


def test_published_operations_resolve_to_their_session_views():
    spec = json.loads((Path(__file__).resolve().parents[1] / "docs" / "openapi.json").read_text())
    for suffix, operations in spec["paths"].items():
        if suffix.startswith("/webhooks/"):
            from apps.integrations.webhooks import receive
            path = suffix.replace("{connection}", "a49ee621-0c63-447a-a6e0-e35c49a63fba")
            assert resolve("/api/v1" + path).func is receive and set(operations) == {"post"}
            continue
        route = suffix.replace("{id}", "1").replace("{business}", "1").replace("{branch}", "1")
        endpoint = resolve("/api/v1" + route.replace("{kind}", "trial").replace("{operation}", "lead")).func.cls
        for method in operations:
            assert method in endpoint.http_method_names


@pytest.mark.django_db
def test_audit_is_atomic_and_input_scope_is_required(client, configured_trial):
    user = User.objects.create_user("audit@example.com")
    business = open_business(user, "Audit example")
    client.force_login(user)
    client.post("/switch/business/", {"id": business.pk})
    fields = {"name": "Staging", "business": business.pk, "branch": ""}
    assert client.post("/manage/branch/", fields).status_code == 302
    branch = Branch.objects.get(business=business)
    assert AccessEvent.objects.filter(business=business, actor=user, action="branch.save", target_id=branch.pk).count() == 1
    assert client.post("/manage/branch/", fields).status_code == 200
    assert client.post("/manage/branch/", {"name": "No scope"}).status_code == 403
    assert AccessEvent.objects.filter(action="branch.save").count() == 1


@pytest.mark.django_db
def test_rejected_api_input_has_field_error_and_trace(client):
    client.force_login(User.objects.create_user("format@example.com"))
    response = client.post("/api/v1/businesses/switch/", {"business_id": "invalid"})
    assert response.status_code == 400
    assert response.json()["request_id"] == response["X-Request-ID"]
    assert "business_id" in response.json()["fields"]
