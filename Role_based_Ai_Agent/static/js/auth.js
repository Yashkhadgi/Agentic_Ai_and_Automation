/**
 * auth.js — Authentication logic, 1-Click Judge Demo Logins, and SPA View Router
 */

document.addEventListener("DOMContentLoaded", () => {
  // Check if user is already logged in
  const user = Session.getUser();
  if (user && Session.getToken()) {
    activateRolePortal(user);
  }

  const logoutBtn = document.getElementById("logoutBtn");
  if (logoutBtn) {
    logoutBtn.addEventListener("click", () => {
      Session.clear();
      showView("auth-view");
      document.getElementById("navActions").style.display = "none";
    });
  }
});

function switchAuthTab(tab) {
  document.getElementById("tabLogin").classList.toggle("active", tab === "login");
  document.getElementById("tabRegister").classList.toggle("active", tab === "register");
  document.getElementById("loginForm").style.display = tab === "login" ? "block" : "none";
  document.getElementById("registerForm").style.display = tab === "register" ? "block" : "none";
}

async function handleLogin(e) {
  e.preventDefault();
  const email = document.getElementById("loginEmail").value.trim();
  const password = document.getElementById("loginPassword").value;
  const errBox = document.getElementById("loginError");
  errBox.style.display = "none";

  const res = await apiCall("POST", "/api/auth/login", { email, password });
  if (res.error) {
    errBox.textContent = res.error;
    errBox.style.display = "block";
    return;
  }

  Session.setAuth(res.token, res.user);
  activateRolePortal(res.user);
}

async function handleRegister(e) {
  e.preventDefault();
  const name = document.getElementById("regName").value.trim();
  const email = document.getElementById("regEmail").value.trim();
  const password = document.getElementById("regPassword").value;
  const role = document.getElementById("regRole").value;
  const errBox = document.getElementById("regError");
  errBox.style.display = "none";

  const res = await apiCall("POST", "/api/auth/register", { name, email, password, role });
  if (res.error) {
    errBox.textContent = res.error;
    errBox.style.display = "block";
    return;
  }

  Session.setAuth(res.token, res.user);
  activateRolePortal(res.user);
}

/**
 * ⚡ 1-Click Judge Demo Login
 * Instantly logs in or registers a pre-configured demo account for the chosen role
 */
async function quickLogin(role) {
  const demoUsers = {
    customer: {
      name: "Judge Customer Demo",
      email: "judge.customer@flowzint.in",
      password: "flowzinthackathon",
      role: "customer"
    },
    support_agent: {
      name: "Judge Agent Copilot",
      email: "judge.agent@flowzint.in",
      password: "flowzinthackathon",
      role: "support_agent"
    },
    admin: {
      name: "Judge Admin Executive",
      email: "judge.admin@flowzint.in",
      password: "flowzinthackathon",
      role: "admin"
    }
  };

  const account = demoUsers[role];

  // Try login first
  let res = await apiCall("POST", "/api/auth/login", {
    email: account.email,
    password: account.password
  });

  // If account doesn't exist yet, auto-register it!
  if (res.error) {
    res = await apiCall("POST", "/api/auth/register", account);
  }

  if (res.error) {
    alert("Demo Login error: " + res.error);
    return;
  }

  Session.setAuth(res.token, res.user);
  activateRolePortal(res.user);
}

function showView(viewId) {
  document.querySelectorAll(".view-section").forEach(sec => sec.classList.remove("active"));
  const target = document.getElementById(viewId);
  if (target) target.classList.add("active");
}

function activateRolePortal(user) {
  const navActions = document.getElementById("navActions");
  const rolePill = document.getElementById("navUserRole");
  const userName = document.getElementById("navUserName");

  rolePill.className = `role-pill ${user.role}`;
  rolePill.textContent = user.role.replace("_", " ");
  userName.textContent = user.name;
  navActions.style.display = "flex";

  if (user.role === "customer") {
    showView("customer-view");
    if (typeof loadCustomerTickets === "function") loadCustomerTickets();
  } else if (user.role === "support_agent") {
    showView("agent-view");
    if (typeof loadAgentTickets === "function") loadAgentTickets();
  } else if (user.role === "admin") {
    showView("admin-view");
    if (typeof loadAdminAnalytics === "function") loadAdminAnalytics();
  }
}
