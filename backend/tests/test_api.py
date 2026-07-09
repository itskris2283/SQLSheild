import pytest
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)


def test_root():
    response = client.get("/")
    assert response.status_code == 200
    data = response.json()
    assert data["app"] == "SQLShield"


def test_health():
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert data["version"] == "1.0.0"


def test_validate_safe_query():
    response = client.post("/api/v1/validate", json={"sql": "SELECT * FROM sales"})
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is True
    assert data["risk_level"] == "SAFE"


def test_validate_unsafe_query():
    response = client.post("/api/v1/validate", json={"sql": "DELETE FROM sales"})
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
    assert data["risk_level"] == "BLOCKED"


def test_explain():
    response = client.post(
        "/api/v1/explain",
        json={"sql": "SELECT * FROM sales", "question": "Show all sales"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["sql"] == "SELECT * FROM sales"
    assert "sales" in data["explanation"].lower()


def test_validate_drop():
    response = client.post("/api/v1/validate", json={"sql": "DROP TABLE customers"})
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False


def test_validate_multiple_statements():
    response = client.post("/api/v1/validate", json={"sql": "SELECT 1; SELECT 2"})
    assert response.status_code == 200
    data = response.json()
    assert data["valid"] is False
