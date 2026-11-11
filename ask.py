import sys

sys.path.insert(0, "src")

from rackinsight.knowledge_base import find_entries
from rackinsight.llm import ask_gemini

question = " ".join(sys.argv[1:])
entries = find_entries(question)

print(f"[KB matches: {[e['id'] for e in entries] or 'none'}]\n")
print(ask_gemini(question, entries))