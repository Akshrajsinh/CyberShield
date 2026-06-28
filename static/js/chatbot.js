const CyberBuddy = (function () {
  let sendUrl = "";

  function init(endpoint) {
    sendUrl = endpoint;
    const form = document.getElementById("chat-form");
    const input = document.getElementById("chat-input");
    if (!form) return;

    form.addEventListener("submit", (e) => {
      e.preventDefault();
      const message = input.value.trim();
      if (!message) return;
      appendBubble(message, "user");
      input.value = "";
      sendMessage(message);
    });

    document.querySelectorAll(".quick-topic").forEach((btn) => {
      btn.addEventListener("click", () => {
        const topic = btn.getAttribute("data-topic");
        const question = `Tell me about ${topic}`;
        appendBubble(question, "user");
        sendMessage(question);
      });
    });
  }

  function appendBubble(text, who) {
    const win = document.getElementById("chat-window");
    const div = document.createElement("div");
    div.className = `chatbot-bubble ${who} fade-in-up`;
    div.textContent = text;
    win.appendChild(div);
    win.scrollTop = win.scrollHeight;
  }

  function sendMessage(message) {
    const win = document.getElementById("chat-window");
    const typing = document.createElement("div");
    typing.className = "chatbot-bubble bot";
    typing.id = "typing-indicator";
    typing.textContent = "Cyber Buddy is typing...";
    win.appendChild(typing);
    win.scrollTop = win.scrollHeight;

    fetch(sendUrl, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message }),
    })
      .then((r) => r.json())
      .then((data) => {
        document.getElementById("typing-indicator")?.remove();
        appendBubble(data.response || "Sorry, I couldn't process that.", "bot");
      })
      .catch(() => {
        document.getElementById("typing-indicator")?.remove();
        appendBubble("⚠️ Connection error. Please try again.", "bot");
      });
  }

  return { init };
})();
