# Tests for the practice app
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_health():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "ok"}


def test_echo_valid():
    response = client.post("/echo", json={"message": "hello"})
    assert response.status_code == 200
    assert response.json() == {"message": "hello"}


def test_echo_missing_field():
    # "message" is required, so an empty body should be rejected
    response = client.post("/echo", json={})
    assert response.status_code == 422
