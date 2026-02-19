from fastapi.testclient import TestClient

from prompt_engineering_system.main import create_app


def test_livez() -> None:
    client = TestClient(create_app())
    response = client.get("/health/livez")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}

