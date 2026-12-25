# These tests use a fake model, so nothing is sent to Gemini
import httpx
import pytest

from src.llm import ModelError, ModelTimeout, ask_model


class FakeResponse:
    def raise_for_status(self):
        pass

    def json(self):
        return {"candidates": [{"content": {"parts": [{"text": "Go to the IT desk."}]}}]}


# Runs before every test: use a fake key
@pytest.fixture(autouse=True)
def fake_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "fake-key")


def test_model_answer(monkeypatch):
    monkeypatch.setattr(httpx, "post", lambda *args, **kwargs: FakeResponse())
    assert ask_model("question", ["rule"]) == "Go to the IT desk."


def test_model_timeout(monkeypatch):
    def slow(*args, **kwargs):
        raise httpx.ReadTimeout("too slow")

    monkeypatch.setattr(httpx, "post", slow)
    with pytest.raises(ModelTimeout):
        ask_model("question", ["rule"])


def test_model_failure(monkeypatch):
    def broken(*args, **kwargs):
        raise httpx.ConnectError("no connection")

    monkeypatch.setattr(httpx, "post", broken)
    with pytest.raises(ModelError):
        ask_model("question", ["rule"])


def test_missing_key(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "")
    with pytest.raises(ModelError):
        ask_model("question", ["rule"])
