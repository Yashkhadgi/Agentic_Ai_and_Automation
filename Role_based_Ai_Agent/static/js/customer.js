/**
 * customer.js — Customer Portal Ticket Management
 */

async function loadCustomerTickets() {
  const container = document.getElementById("customerTicketsList");
  if (!container) return;

  container.innerHTML = `<div style="text-align:center; padding: 2rem; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin"></i> Loading your tickets...</div>`;

  const res = await apiCall("GET", "/api/tickets");
  if (res.error) {
    container.innerHTML = `<div class="form-alert error">${res.error}</div>`;
    return;
  }

  const tickets = res.tickets || [];
  if (tickets.length === 0) {
    container.innerHTML = `
      <div style="text-align: center; padding: 3rem 1rem; color: var(--text-muted);">
        <i class="fa-solid fa-ticket-simple" style="font-size: 2.5rem; margin-bottom: 1rem; opacity: 0.5;"></i>
        <p>No support tickets created yet.</p>
        <button class="btn btn-outline btn-sm" style="margin-top: 1rem;" onclick="openCreateTicketModal()">
          <i class="fa-solid fa-plus"></i> Open First Ticket
        </button>
      </div>
    `;
    return;
  }

  container.innerHTML = tickets.map(t => `
    <div class="glass-card ticket-card" onclick="alert('Ticket #' + ${t.id} + '\\nSubject: ' + '${t.subject.replace(/'/g, "\\'")}' + '\\nStatus: ' + '${t.status}')">
      <div class="ticket-card-top">
        <span class="ticket-id-tag">#${t.id} · ${t.category || "General"}</span>
        <span class="status-badge status-${t.status}">${t.status.replace("_", " ")}</span>
      </div>
      <h4>${t.subject}</h4>
      <p>${t.description}</p>
    </div>
  `).join("");
}

function openCreateTicketModal() {
  document.getElementById("createTicketModal").style.display = "flex";
}

function closeCreateTicketModal() {
  document.getElementById("createTicketModal").style.display = "none";
}

async function submitNewTicket(e) {
  e.preventDefault();
  const subject = document.getElementById("newTicketSubject").value.trim();
  const category = document.getElementById("newTicketCategory").value;
  const priority = document.getElementById("newTicketPriority").value;
  const description = document.getElementById("newTicketDescription").value.trim();

  const res = await apiCall("POST", "/api/tickets", { subject, category, priority, description });
  if (res.error) {
    alert("Error creating ticket: " + res.error);
    return;
  }

  closeCreateTicketModal();
  document.getElementById("newTicketSubject").value = "";
  document.getElementById("newTicketDescription").value = "";
  
  loadCustomerTickets();
}
