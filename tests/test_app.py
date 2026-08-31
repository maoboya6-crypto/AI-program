"""End-to-end API tests for the AI-program FastAPI application."""

from fastapi.testclient import TestClient

from app import __version__
from app.assistant import assistant
from app.main import app

client = TestClient(app)


def test_health():
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.json() == {"status": "ok", "version": __version__}


def test_index_served():
    res = client.get("/")
    assert res.status_code == 200
    assert "AI-program" in res.text


def test_chat_greeting():
    res = client.post("/api/chat", json={"message": "hello"})
    assert res.status_code == 200
    body = res.json()
    assert body["intent"] == "greeting"
    assert "Hello" in body["reply"]


def test_chat_calc():
    res = client.post("/api/chat", json={"message": "calc 2 * (3 + 4)"})
    assert res.status_code == 200
    assert res.json() == {"intent": "calc", "reply": "= 14"}


def test_chat_bare_expression():
    res = client.post("/api/chat", json={"message": "10 / 4"})
    assert res.json() == {"intent": "calc", "reply": "= 2.5"}


def test_chat_reverse():
    res = client.post("/api/chat", json={"message": "reverse hello"})
    assert res.json() == {"intent": "reverse", "reply": "olleh"}


def test_chat_count():
    res = client.post("/api/chat", json={"message": "count one two three"})
    assert res.json() == {"intent": "count", "reply": "That's 3 words."}


def test_chat_sentiment():
    res = client.post("/api/chat", json={"message": "sentiment I really love this"})
    assert res.json() == {"intent": "sentiment", "reply": "Sentiment: positive."}


def test_chat_echo():
    res = client.post("/api/chat", json={"message": "tell me a story"})
    assert res.json()["intent"] == "echo"


def test_calc_rejects_unsafe_input():
    result = assistant.handle("calc __import__('os').system('echo hi')")
    assert result.intent == "calc"
    assert "couldn't evaluate" in result.reply
