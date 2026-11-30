"""Security tests for the web app. Gemini is replaced with a fake, so no API calls are made."""
import pytest

import app as web


class FakeAgent:
    def reply(self, message):
        return f"echo: {message}"


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(web, "AgentSession", FakeAgent)
    web.SESSIONS.clear()
    web._hits.clear()
    web.app.config.update(TESTING=True, SESSION_COOKIE_SECURE=False)  # test client uses http
    return web.app.test_client()


def test_normal_message_gets_a_reply(client):
    res = client.post("/api/chat", json={"message": "got XID 79"})
    assert res.status_code == 200
    assert res.get_json()["reply"] == "echo: got XID 79"


def test_empty_message_rejected(client):
    assert client.post("/api/chat", json={"message": "   "}).status_code == 400


def test_too_long_message_rejected(client):
    res = client.post("/api/chat", json={"message": "a" * (web.MAX_MESSAGE_CHARS + 1)})
    assert res.status_code == 400


def test_oversized_request_rejected(client):
    res = client.post("/api/chat", data="x" * 20_000, content_type="application/json")
    assert res.status_code == 413


def test_rate_limit_blocks_spam(client):
    max_hits, _ = web.CHAT_LIMIT
    codes = [client.post("/api/chat", json={"message": "hi"}).status_code for _ in range(max_hits + 5)]
    assert codes[:max_hits] == [200] * max_hits
    assert codes[max_hits:] == [429] * 5


def test_conversation_length_limit(client, monkeypatch):
    monkeypatch.setattr(web, "CHAT_LIMIT", (1000, 60))  # isolate the turn limit from the rate limit
    for _ in range(web.MAX_TURNS):
        assert client.post("/api/chat", json={"message": "hi"}).status_code == 200
    assert client.post("/api/chat", json={"message": "hi"}).status_code == 400


def test_security_headers_present(client):
    headers = client.get("/").headers
    assert "script-src 'self'" in headers["Content-Security-Policy"]
    assert headers["X-Frame-Options"] == "DENY"
    assert headers["X-Content-Type-Options"] == "nosniff"


def test_errors_do_not_leak_details(client, monkeypatch):
    class BrokenAgent:
        def reply(self, message):
            raise RuntimeError("secret internal detail")

    monkeypatch.setattr(web, "AgentSession", BrokenAgent)
    res = client.post("/api/chat", json={"message": "hi"})
    assert res.status_code == 500
    assert "secret internal detail" not in res.get_data(as_text=True)


def test_page_does_not_render_messages_as_html():
    js = open("static/chat.js").read()
    assert "div.textContent = text" in js
    code = "\n".join(line.split("//")[0] for line in js.splitlines())  # ignore comments
    assert "innerHTML" not in code