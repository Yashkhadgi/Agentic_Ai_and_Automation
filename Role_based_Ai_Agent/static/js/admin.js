/**
 * admin.js — Executive Command Center & Platform Analytics
 */

async function loadAdminAnalytics() {
  const res = await apiCall("GET", "/api/admin/analytics");
  if (res.error) {
    console.error("Admin Analytics error:", res.error);
    return;
  }

  // Update stat counters
  const tickets = res.tickets || {};
  const users = res.users || {};
  const byStatus = tickets.by_status || {};

  document.getElementById("statTotalTickets").textContent = tickets.total_tickets || 0;
  document.getElementById("statOpenTickets").textContent = byStatus["open"] || 0;
  document.getElementById("statResolvedTickets").textContent = byStatus["resolved"] || 0;
  document.getElementById("statTotalUsers").textContent = users.total_users || 0;

  // Load default tab (Recent Tickets)
  renderAdminTicketsTable(res.recent_tickets || []);
}

function switchAdminTab(tab) {
  document.getElementById("tabAdminTickets").classList.toggle("active", tab === "tickets");
  document.getElementById("tabAdminUsers").classList.toggle("active", tab === "users");

  if (tab === "tickets") {
    loadAdminAnalytics();
  } else {
    loadAdminUsersTable();
  }
}

function renderAdminTicketsTable(tickets) {
  const container = document.getElementById("adminTableContent");
  if (!container) return;

  if (tickets.length === 0) {
    container.innerHTML = `<div style="text-align:center; padding: 2.5rem; color: var(--text-muted);">No tickets recorded yet.</div>`;
    return;
  }

  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Subject</th>
          <th>Status</th>
          <th>Priority</th>
          <th>Created</th>
          <th>Actions</th>
        </tr>
      </thead>
      <tbody>
        ${tickets.map(t => `
          <tr>
            <td><strong>#${t.id}</strong></td>
            <td>${t.subject}</td>
            <td><span class="status-badge status-${t.status}">${t.status}</span></td>
            <td style="text-transform: uppercase; font-size: 0.8rem; font-weight: 600;">${t.priority}</td>
            <td>${t.created_at.slice(0, 10)}</td>
            <td>
              <button class="btn btn-outline btn-sm" onclick="deleteAdminTicket(${t.id})" title="Delete Ticket" style="color: #f87171;">
                <i class="fa-solid fa-trash"></i>
              </button>
            </td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

async function loadAdminUsersTable() {
  const container = document.getElementById("adminTableContent");
  if (!container) return;

  container.innerHTML = `<div style="text-align:center; padding: 2rem; color: var(--text-muted);"><i class="fa-solid fa-spinner fa-spin"></i> Loading users...</div>`;

  const res = await apiCall("GET", "/api/admin/users");
  if (res.error) {
    container.innerHTML = `<div class="form-alert error">${res.error}</div>`;
    return;
  }

  const users = res.users || [];
  container.innerHTML = `
    <table class="data-table">
      <thead>
        <tr>
          <th>ID</th>
          <th>Name</th>
          <th>Email Address</th>
          <th>Assigned Role</th>
          <th>Registered</th>
        </tr>
      </thead>
      <tbody>
        ${users.map(u => `
          <tr>
            <td><strong>#${u.id}</strong></td>
            <td>${u.name}</td>
            <td style="color: var(--text-muted);">${u.email}</td>
            <td><span class="role-pill ${u.role}">${u.role.replace("_", " ")}</span></td>
            <td>${u.created_at.slice(0, 10)}</td>
          </tr>
        `).join("")}
      </tbody>
    </table>
  `;
}

async function deleteAdminTicket(id) {
  if (!confirm(`Permanently delete Ticket #${id}?`)) return;

  const res = await apiCall("DELETE", `/api/tickets/${id}`);
  if (res.error) {
    alert("Delete error: " + res.error);
    return;
  }
  loadAdminAnalytics();
}
