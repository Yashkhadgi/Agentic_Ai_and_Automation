/**
 * chat.js — Agentic AI Chat Controller with Markdown & Tool Cards
 */

async function sendChatMessage(e, agentType, inputId, containerId) {
  e.preventDefault();
  const inputEl = document.getElementById(inputId);
  const containerEl = document.getElementById(containerId);
  const message = inputEl.value.trim();
  if (!message) return;

  // Clear input
  inputEl.value = "";

  // Append user message bubble
  appendChatBubble(containerEl, message, "user");

  // Show "Agentic AI Thinking..." bubble
  const thinkingId = "thinking-" + Date.now();
  appendThinkingBubble(containerEl, thinkingId);
  containerEl.scrollTop = containerEl.scrollHeight;

  // Send request to /api/chat
  const res = await apiCall("POST", "/api/chat", { message });

  // Remove thinking bubble
  const thinkingEl = document.getElementById(thinkingId);
  if (thinkingEl) thinkingEl.remove();

  if (res.error) {
    appendChatBubble(containerEl, `❌ **AI Error**: ${res.error}`, "assistant");
  } else {
    appendChatBubble(containerEl, res.response, "assistant");

    // If the chat created or modified tickets, auto-refresh lists!
    if (typeof loadCustomerTickets === "function" && document.getElementById("customer-view").classList.contains("active")) {
      loadCustomerTickets();
    }
    if (typeof loadAgentTickets === "function" && document.getElementById("agent-view").classList.contains("active")) {
      loadAgentTickets();
    }
  }

  containerEl.scrollTop = containerEl.scrollHeight;
}

function appendChatBubble(containerEl, markdownText, role) {
  const wrapper = document.createElement("div");
  wrapper.className = `message ${role}`;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";

  if (role === "user") {
    bubble.textContent = markdownText;
  } else {
    // Parse Markdown securely via Marked.js
    bubble.innerHTML = marked.parse(markdownText);
  }

  wrapper.appendChild(bubble);
  containerEl.appendChild(wrapper);
}

function appendThinkingBubble(containerEl, id) {
  const wrapper = document.createElement("div");
  wrapper.className = "message assistant";
  wrapper.id = id;

  const bubble = document.createElement("div");
  bubble.className = "message-bubble";
  bubble.innerHTML = `<span style="color: var(--cyan);"><i class="fa-solid fa-spinner fa-spin"></i> Agentic AI Reasoning & Tool Calling...</span>`;

  wrapper.appendChild(bubble);
  containerEl.appendChild(wrapper);
}

async function clearChatHistory(agentType) {
  const confirmClear = confirm("Are you sure you want to clear your conversation history with the AI?");
  if (!confirmClear) return;

  const res = await apiCall("DELETE", "/api/chat/history");
  if (!res.error) {
    const activeView = document.querySelector(".view-section.active");
    if (activeView) {
      const chatContainer = activeView.querySelector(".chat-messages");
      if (chatContainer) {
        chatContainer.innerHTML = `
          <div class="message assistant">
            <div class="message-bubble">
              <strong>🧹 Memory Cleared!</strong>
              <p>Previous conversation context has been reset. How can I assist you next?</p>
            </div>
          </div>
        `;
      }
    }
  }
}
