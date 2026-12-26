import pytest
from fastapi.testclient import TestClient

from src.main import app
from src.tickets import ticket_store

client = TestClient(app)
VALID_HEADERS = {"Authorization": "Bearer demo-token-123"}


@pytest.fixture(autouse=True)
def reset_store():
    ticket_store.reset()


def test_health():
    res = client.get("/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok"}


def test_ask_policy_question_with_sources():
    res = client.post("/ask", json={"question": "How are password reset and account access handled?"})
    assert res.status_code == 200
    data = res.json()
    assert "answer" in data
    assert "account_access.md" in data["source_references"]


def test_ask_blank_input_rejected():
    res = client.post("/ask", json={"question": "   "})
    assert res.status_code == 400


def test_ask_unknown_evidence():
    res = client.post("/ask", json={"question": "What is the office cafeteria lunch menu?"})
    assert res.status_code == 200
    data = res.json()
    assert data["source_references"] == []
    assert "could not find specific evidence" in data["answer"].lower()


def test_approve_ticket_requires_valid_token():
    res = client.post("/tickets/TKT-101/approve", headers={"Authorization": "Bearer wrong-token"})
    assert res.status_code == 401


def test_approve_ticket_once_only():
    first = client.post("/tickets/TKT-101/approve", headers=VALID_HEADERS)
    assert first.status_code == 200
    assert first.json()["status"] == "approved"

    second = client.post("/tickets/TKT-101/approve", headers=VALID_HEADERS)
    assert second.status_code == 409


def test_cancel_ticket_draft():
    res = client.post("/tickets/TKT-102/cancel", headers=VALID_HEADERS)
    assert res.status_code == 200
    assert res.json()["status"] == "cancelled"


def test_simulated_timeout_and_model_error():
    timeout_res = client.post("/ask", json={"question": "simulate_timeout test"})
    assert timeout_res.status_code == 504

    err_res = client.post("/ask", json={"question": "simulate_model_error test"})
    assert err_res.status_code == 500
