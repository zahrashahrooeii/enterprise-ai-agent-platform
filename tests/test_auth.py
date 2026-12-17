from fastapi.testclient import TestClient

from app.auth import Principal, principal_from_claims, role_from_claims
from app.main import app


def test_role_mapping_prefers_admin():
    assert role_from_claims({"roles": ["viewer", "admin"]}) == "admin"
    assert role_from_claims({"roles": ["viewer"]}) == "viewer"
    assert role_from_claims({"roles": ["unrelated"]}) is None
    assert role_from_claims({}) is None


def test_principal_uses_username_claim():
    principal = principal_from_claims({"roles": ["viewer"], "preferred_username": "ops@example.com"})
    assert principal == Principal(actor="ops@example.com", role="viewer")
    assert principal_from_claims({"roles": []}) is None


def test_query_requires_valid_api_key():
    with TestClient(app) as client:
        body = {"question": "Why is DEV-101 failing?"}
        assert client.post("/v1/agent/query", json=body).status_code == 401
        assert client.post("/v1/agent/query", json=body, headers={"X-API-Key": "wrong"}).status_code == 401
        ok = client.post("/v1/agent/query", json=body, headers={"X-API-Key": "dev-viewer-key"})
        assert ok.status_code == 200
        assert "Diverter 3 timeout" in ok.json()["answer"]


def test_query_rejects_short_question():
    with TestClient(app) as client:
        resp = client.post("/v1/agent/query", json={"question": "hi"}, headers={"X-API-Key": "dev-viewer-key"})
        assert resp.status_code == 422


def test_dashboard_is_served():
    with TestClient(app) as client:
        resp = client.get("/")
        assert resp.status_code == 200
        assert "Enterprise AI Agent Platform" in resp.text
