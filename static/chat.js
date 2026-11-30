const messages = document.getElementById("messages");
const form = document.getElementById("chat-form");
const input = document.getElementById("input");
const send = document.getElementById("send");

// textContent (not innerHTML) so nothing in a message can run as HTML or script
function addMessage(text, cls) {
  const div = document.createElement("div");
  div.className = "msg " + cls;
  div.textContent = text;
  messages.appendChild(div);
  messages.scrollTop = messages.scrollHeight;
  return div;
}

function greet() {
  messages.replaceChildren();
  addMessage("Hi, I'm RackInsight AI, a troubleshooting assistant for AI rack testing and validation. " +
             "Describe a test failure and I'll help you find the likely cause. " +
             "I only recommend steps. You approve and perform every action.", "agent");
  addMessage("How can I help you today?", "agent");
}

form.addEventListener("submit", async (e) => {
  e.preventDefault();
  const text = input.value.trim();
  if (!text) return;
  addMessage(text, "you");
  input.value = "";
  send.disabled = true;
  const thinking = addMessage("Thinking...", "agent thinking");
  try {
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message: text }),
    });
    const data = await res.json();
    thinking.remove();
    if (res.ok) addMessage(data.reply, "agent");
    else addMessage(data.error || "Something went wrong.", "error");
  } catch {
    thinking.remove();
    addMessage("Couldn't reach the server.", "error");
  }
  send.disabled = false;
  input.focus();
});

// Enter sends, Shift+Enter adds a new line
input.addEventListener("keydown", (e) => {
  if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); form.requestSubmit(); }
});

document.getElementById("reset").addEventListener("click", async () => {
  await fetch("/api/reset", { method: "POST" });
  greet();
});

greet();
