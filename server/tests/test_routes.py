from fastapi.testclient import TestClient

from main import create_app
from shared.settings import load_settings
from sites.demo_source import DemoSource


def test_sites_endpoint_returns_camel_case_json():
    app = create_app(load_settings({"HISTORY_DB": ":memory:"}), DemoSource())
    with TestClient(app) as client:
        response = client.get("/api/sites")
    assert response.status_code == 200
    site = response.json()[0]
    assert site["name"] == "Demo" and site["agentOnline"] is True
    assert site["guests"][0]["downloadBitsPerSecond"] == 1_000_000
