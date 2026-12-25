# API tests. The model is always faked here.
import json
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from src import main, tickets
from src.llm import ModelError, ModelTimeout

client = TestClient(main.app)
good = {"X-Token": "test-token"}


@pytest.fixture(autouse=True)
def setup(monkeypatch):
    tickets.drafts.clear()
    tickets.submitted.clear()
    monkeypatch.setenv("DEMO_TOKEN", "test-token")
    monkeypatch.setattr(main, "ask_model", lambda question, evidence: "fake answer")


def ask(question, asset_id=None):
    return client.post("/ask", json={"question": question, "asset_id": asset_id})


def test_health():
    assert client.get("/health").json() == {"status": "ok"}


def test_policy_question():
    body = ask("Who handles a locked account?").json()
    assert body["answer"] == "fake answer"
    assert body["sources"] == ["account_access.md"]
    assert body["ticket_draft_id"] is None


def test_unknown_question():
    body = ask("What is the cafeteria lunch menu?").json()
    assert body["sources"] == []
    assert body["answer"] != "fake answer"


def test_blank_question():
    assert ask("   ").status_code == 422


def test_no_approval_means_not_submitted():
    assert ask("My account is locked").json()["ticket_draft_id"] == "1"
    assert tickets.submitted == []


def test_all_sample_tickets_make_drafts():
    path = Path(__file__).parent.parent / "data" / "tickets.json"
    for sample in json.loads(path.read_text()):
        body = ask(sample["description"], sample["asset_id"]).json()
        assert body["ticket_draft_id"] is not None, sample


def test_invalid_token():
    ask("My account is locked")
    for action in ["approve", "cancel"]:
        url = "/tickets/1/" + action
        assert client.post(url).status_code == 401
        assert client.post(url, headers={"X-Token": "wrong"}).status_code == 401
    assert tickets.submitted == []


def test_approve_only_once():
    ask("My account is locked")
    assert client.post("/tickets/1/approve", headers=good).status_code == 200
    assert client.post("/tickets/1/approve", headers=good).status_code == 409


def test_cancel():
    ask("My account is locked")
    assert client.post("/tickets/1/cancel", headers=good).json()["status"] == "cancelled"
    assert client.post("/tickets/1/approve", headers=good).status_code == 409


def test_unknown_ticket():
    assert client.post("/tickets/99/approve", headers=good).status_code == 404


def test_missing_asset_id():
    ask("My monitor does not turn on.")
    assert client.post("/tickets/1/approve", headers=good).status_code == 409


@pytest.mark.parametrize("error, code", [(ModelError, 502), (ModelTimeout, 504)])
def test_model_problems(monkeypatch, error, code):
    def fail(question, evidence):
        raise error("problem")

    monkeypatch.setattr(main, "ask_model", fail)
    assert ask("Who handles a locked account?").status_code == code
