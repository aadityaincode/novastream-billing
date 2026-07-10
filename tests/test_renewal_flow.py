"""Happy-path tests for the renewal endpoint."""

from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_healthz() -> None:
    resp = client.get("/healthz")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_renewal_succeeds_for_known_plan() -> None:
    resp = client.post(
        "/api/v1/subscriptions/renew",
        json={
            "user_id": "USR-10442",
            "plan_code": "PREMIUM_ANNUAL",
            "payment_method_id": "PM-88123",
        },
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["status"] == "success"
    assert body["txn_id"].startswith("TXN-")


def test_renewal_declined_for_unknown_plan() -> None:
    resp = client.post(
        "/api/v1/subscriptions/renew",
        json={
            "user_id": "USR-10442",
            "plan_code": "GOLD_WEEKLY",
            "payment_method_id": "PM-88123",
        },
    )
    assert resp.status_code == 402
