import pytest


pytestmark = pytest.mark.anyio


async def test_root_redirects_to_api_documentation(client):
    response = await client.get("/")
    assert response.status_code == 307
    assert response.headers["location"] == "/docs"


async def test_documentation_uses_local_assets(client):
    response = await client.get("/docs")
    assert response.status_code == 200
    assert "/swagger-assets/swagger-ui-bundle.js" in response.text
    assert "cdn.jsdelivr.net" not in response.text
    assert (await client.get("/swagger-assets/swagger-ui.css")).status_code == 200
    schema = (await client.get("/openapi.json")).json()
    assert schema["openapi"] == "3.0.3"


async def test_health_check(client):
    response = await client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "healthy"}


async def test_register_rejects_duplicate_email(client):
    user = {"name": "Test User", "email": "test@example.com", "password": "password123"}
    assert (await client.post("/api/v1/auth/register", json=user)).status_code == 201
    assert (await client.post("/api/v1/auth/register", json=user)).status_code == 409


async def test_issue_lifecycle_and_activity_log(client, auth_headers):
    created = await client.post("/api/v1/issues", headers=auth_headers, json={
        "title": "Checkout returns HTTP 500",
        "description": "The checkout endpoint fails for an empty discount code.",
        "priority": "high",
    })
    assert created.status_code == 201
    issue_id = created.json()["id"]

    updated = await client.patch(f"/api/v1/issues/{issue_id}", headers=auth_headers,
                                 json={"status": "in_progress"})
    assert updated.status_code == 200
    assert updated.json()["status"] == "in_progress"

    detail = await client.get(f"/api/v1/issues/{issue_id}", headers=auth_headers)
    assert [event["action"] for event in detail.json()["activities"]] == ["created", "updated"]


async def test_issues_require_authentication(client):
    assert (await client.get("/api/v1/issues")).status_code == 401
