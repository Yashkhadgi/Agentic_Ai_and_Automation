/**
 * agent.js — Support Agent Workspace & AI Copilot Actions
 */

let selectedTicketId = null;

async function loadAgentTickets() {
  const container = document.getElementById("agentTicketsList");
  if (!container) return;

  const statusFilter = document.getElementById("agentStatusFilter")?.value || "all";
  const endpoint = statusFilter === "all" ? "/api/tickets" : `/api/tickets?status=${statusFilter}`;

  container.innerHTML = `<div style="text-align:center; padding: 2rem; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin"></i> Loading platform tickets...</div>`;

  const res = await apiCall("GET", endpoint);
  if (res.error) {
    container.innerHTML = `<div class="form-alert error">${res.error}</div>`;
    return;
  }

  const tickets = res.tickets || [];
  if (tickets.length === 0) {
    container.innerHTML = `<div style="text-align: center; padding: 3rem; color: var(--text-muted);">No tickets matching filter.</div>`;
    return;
  }

  container.innerHTML = tickets.map(t => `
    <div class="glass-card ticket-card" onclick="selectAgentTicket(${t.id})">
      <div class="ticket-card-top">
        <span class="ticket-id-tag">#${t.id} · Priority: ${t.priority.toUpperCase()}</span>
        <span class="status-badge status-${t.status}">${t.status.replace("_", " ")}</span>
      </div>
      <h4>${t.subject}</h4>
      <p>${t.description}</p>
    </div>
  `).join("");
}

async function selectAgentTicket(id) {
  selectedTicketId = id;
  const detailCard = document.getElementById("agentTicketDetailCard");
  const titleEl = document.getElementById("agentTicketDetailTitle");
  const bodyEl = document.getElementById("agentTicketDetailBody");
  const statusSelect = document.getElementById("agentDetailStatusSelect");
  const aiBox = document.getElementById("agentAiResultBox");

  detailCard.style.display = "block";
  aiBox.style.display = "none";
  titleEl.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Loading ticket #${id}...`;

  const res = await apiCall("GET", `/api/tickets/${id}`);
  if (res.error) {
    titleEl.textContent = `Error loading Ticket #${id}`;
    bodyEl.textContent = res.error;
    return;
  }

  const t = res.ticket;
  titleEl.innerHTML = `<strong>Ticket #${t.id}:</strong> ${t.subject}`;
  statusSelect.value = t.status;

  bodyEl.innerHTML = `
    <div style="margin-bottom: 0.8rem;">
      <span style="color: var(--text-muted);">Category:</span> <strong>${t.category || 'General'}</strong> · 
      <span style="color: var(--text-muted);">Priority:</span> <strong>${t.priority.toUpperCase()}</strong> · 
      <span style="color: var(--text-muted);">Created:</span> ${t.created_at.slice(0, 16).replace('T', ' ')}
    </div>
    <div style="background: rgba(15, 23, 42, 0.6); padding: 1rem; border-radius: 12px; border: 1px solid var(--border-glass);">
      ${t.description}
    </div>
  `;

  if (t.ai_summary) {
    aiBox.style.display = "block";
    aiBox.innerHTML = `<strong>✨ Cached AI Summary:</strong><br/>${marked.parse(t.ai_summary)}`;
  }
}

async function updateSelectedTicketStatus(newStatus) {
  if (!selectedTicketId) return;
  const res = await apiCall("PUT", `/api/tickets/${selectedTicketId}`, { status: newStatus });
  if (res.error) {
    alert("Update error: " + res.error);
    return;
  }
  loadAgentTickets();
}

async function summarizeCurrentTicket() {
  if (!selectedTicketId) {
    alert("Please select a ticket first.");
    return;
  }

  const aiBox = document.getElementById("agentAiResultBox");
  aiBox.style.display = "block";
  aiBox.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Generating AI Summary with Llama 3.1...`;

  const res = await apiCall("POST", `/api/chat/summarize/${selectedTicketId}`);
  if (res.error) {
    aiBox.innerHTML = `<span style="color: #fca5a5;">❌ Error: ${res.error}</span>`;
    return;
  }

  aiBox.innerHTML = `
    <div style="color: #38bdf8; font-weight: 700; margin-bottom: 0.5rem;">✨ AI Executive Summary (Ticket #${selectedTicketId})</div>
    ${marked.parse(res.summary)}
  `;
}

async function draftReplyCurrentTicket() {
  if (!selectedTicketId) {
    alert("Please select a ticket first.");
    return;
  }

  const aiBox = document.getElementById("agentAiResultBox");
  aiBox.style.display = "block";
  aiBox.innerHTML = `<i class="fa-solid fa-spinner fa-spin"></i> Drafting Empathetic Customer Reply...`;

  const res = await apiCall("POST", `/api/chat/reply/${selectedTicketId}`);
  if (res.error) {
    aiBox.innerHTML = `<span style="color: #fca5a5;">❌ Error: ${res.error}</span>`;
    return;
  }

  aiBox.innerHTML = `
    <div style="color: #f59e0b; font-weight: 700; margin-bottom: 0.5rem;">✍️ AI Suggested Customer Reply (Ticket #${selectedTicketId})</div>
    ${marked.parse(res.suggested_reply)}
  `;
}
