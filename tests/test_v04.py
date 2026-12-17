from fastapi.testclient import TestClient

from app.main import app
from app.telemetry import setup_telemetry


def test_config_defaults_to_apikey_mode():
    with TestClient(app) as client:
        assert client.get("/config.json").json() == {"authMode": "apikey"}


def test_tools_listing_respects_role():
    with TestClient(app) as client:
        viewer = client.get("/v1/tools", headers={"X-API-Key": "dev-viewer-key"}).json()["tools"]
        admin = client.get("/v1/tools", headers={"X-API-Key": "dev-admin-key"}).json()["tools"]
    viewer_names = {t["name"] for t in viewer}
    admin_names = {t["name"] for t in admin}
    assert "request_device_restart" not in viewer_names
    assert "request_device_restart" in admin_names
    assert "get_device_status" in viewer_names


def test_telemetry_is_noop_without_connection_string():
    setup_telemetry()  # must not raise when APPLICATIONINSIGHTS_CONNECTION_STRING is unset
