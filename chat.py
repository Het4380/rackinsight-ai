import sys

sys.path.insert(0, "src")

from rackinsight.knowledge_base import find_entries
from rackinsight.llm import build_prompt, start_chat

print("=" * 60)
print("  RackInsight AI")
print("  Intelligent Diagnostics. Faster Troubleshooting.")
print("=" * 60)
print()
print("Agent: Hi, I'm RackInsight AI, a troubleshooting assistant for")
print("       AI rack testing and validation. Describe a test failure or")
print("       paste a log, and I'll help you find the likely cause.")
print("       I only recommend steps. You approve and perform every action.")
print()
print("Agent: How can I help you today?  (type 'exit' to quit)")

chat = start_chat()
known_entries = {}  # KB entries matched so far in this conversation

while True:
    message = input("\nYou: ").strip()
    if not message:
        continue
    if message.lower() in ("exit", "quit"):
        print("\nAgent: Goodbye. Remember to rerun the validation tests after any fix.")
        break

    for entry in find_entries(message):
        known_entries[entry["id"]] = entry

    response = chat.send_message(build_prompt(message, list(known_entries.values())))
    print(f"\nAgent: {response.text}")