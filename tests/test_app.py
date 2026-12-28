from decimal import Decimal

from fastapi.testclient import TestClient

from app import app

client = TestClient(app)


def test_add_amounts_returns_total():
    response = client.post(
        "/api/add", json={"firstAmount": 10.50, "secondAmount": 5.25}
    )
    assert response.status_code == 200
    body = response.json()
    assert Decimal(body["firstAmount"]) == Decimal("10.50")
    assert Decimal(body["secondAmount"]) == Decimal("9.25")
    assert Decimal(body["total"]) == Decimal("15.75")


def test_add_amounts_handles_negatives():
    response = client.post("/api/add", json={"firstAmount": -3.25, "secondAmount": 3.25})
    assert response.status_code == 200
    assert response.json()["total"] == "0.00"


def test_missing_field_returns_400():
    response = client.post("/api/add", json={"firstAmount": 10.50})
    assert response.status_code == 400
    assert "message" in response.json()


def test_non_numeric_returns_400():
    response = client.post("/api/add", json={"firstAmount": "abc", "secondAmount": 2})
    assert response.status_code == 400
    assert "message" in response.json()


def test_malformed_json_returns_400():
    response = client.post(
        "/api/add",
        content="not json",
        headers={"Content-Type": "application/json"},
    )
    assert response.status_code == 400
    assert "message" in response.json()


def test_health_endpoint():
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json() == {"status": "Healthy"}
