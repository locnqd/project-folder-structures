"""First test: the API starts and can describe itself."""

from fastapi.testclient import TestClient

from main import app


def test_the_api_describes_itself():
    answer = TestClient(app).get("/openapi.json")
    assert answer.status_code == 200
    assert answer.json()["paths"]
