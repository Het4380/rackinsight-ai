from email import message
from email.mime import text

from click import prompt

from rackinsight.knowledge_base import find_entries
from rackinsight.llm import build_prompt, start_chat


class AgentSession:
    """One technician's conversation with the agent."""

    def __init__(self):
        self.chat = start_chat()
        self.known_entries = {}  # KB entries matched so far in this conversation

        def reply(self, message):
            for entry in find_entries(message):
                self.known_entries[entry["id"]] = entry
            prompt = build_prompt(message, list(self.known_entries.values()))

            text = (self.chat.send_message(prompt).text or "").strip()
            if not text:  # Gemini occasionally returns an empty reply; ask once more
                text = (self.chat.send_message("Please respond to my last message.").text or "").strip()
            return text or "Sorry, I didn't get a response. Please send that again."