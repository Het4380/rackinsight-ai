import os
import secrets
import sys

sys.path.insert(0, "src")

from dotenv import load_dotenv
from flask import Flask, jsonify, render_template, request, session

from rackinsight.agent import AgentSession

load_dotenv()

app = Flask(__name__)
app.secret_key = os.environ["FLASK_SECRET_KEY"]

# Session cookie only sent over HTTPS, hidden from JavaScript, not sent to other sites
app.config.update(
    SESSION_COOKIE_SECURE=True,
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
)

SESSIONS = {}  # browser session id -> AgentSession


def get_agent():
    sid = session.get("sid")
    if sid not in SESSIONS:
        sid = secrets.token_hex(16)
        session["sid"] = sid
        SESSIONS[sid] = AgentSession()
    return SESSIONS[sid]


@app.get("/")
def index():
    return render_template("index.html")


@app.post("/api/chat")
def chat():
    data = request.get_json(silent=True) or {}
    message = str(data.get("message", "")).strip()
    if not message:
        return jsonify(error="Message is empty."), 400
    try:
        reply = get_agent().reply(message)
    except Exception:
        app.logger.exception("Agent error")
        return jsonify(error="The agent ran into a problem. Please try again."), 500
    return jsonify(reply=reply)


@app.post("/api/reset")
def reset():
    SESSIONS.pop(session.pop("sid", None), None)
    return jsonify(ok=True)


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5001,
        debug=False,
        ssl_context=("certs/cert.pem", "certs/key.pem"),
    )