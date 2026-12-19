from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    res = client.get("/healthz")
    assert res.status_code == 200
    assert res.json()["status"] == "healthy"

def test_standard_payment():
    res = client.post("/api/v1/payments/validate", json={
        "account_id": "ACC12345678",
        "amount": 1500.00,
        "currency": "INR"
    })
    assert res.status_code == 200
    assert res.json()["status"] == "APPROVED"

def test_high_value_rbi_hold():
    res = client.post("/api/v1/payments/validate", json={
        "account_id": "ACC12345678",
        "amount": 750000.00,
        "currency": "INR"
    })
    assert res.status_code == 200
    assert res.json()["status"] == "HOLD_FOR_AML_REVIEW"
