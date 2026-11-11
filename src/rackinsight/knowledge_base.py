import json
from pathlib import Path

KB_PATH = Path(__file__).resolve().parents[2] / "data" / "knowledge_base" / "failures.json"


def load_kb():
    return json.loads(KB_PATH.read_text())


def find_entries(text):
    """Return every KB entry whose title or log signature appears in the text."""
    text = text.lower()
    matches = []
    for entry in load_kb():
        keywords = entry["log_signatures"] + [entry["title"]]
        if any(k.lower() in text for k in keywords):
            matches.append(entry)
    return matches