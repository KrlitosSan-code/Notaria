from fastapi.testclient import TestClient

from frontend.app import app


def test_root_page_serves_html():
    client = TestClient(app)
    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]
