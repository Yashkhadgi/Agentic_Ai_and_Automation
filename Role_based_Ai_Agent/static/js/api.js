/**
 * api.js — Shared API Wrapper & JWT Session Store
 */

const API_BASE = "";

const Session = {
  getToken() {
    return localStorage.getItem("flowzint_token");
  },
  getUser() {
    const raw = localStorage.getItem("flowzint_user");
    return raw ? JSON.parse(raw) : null;
  },
  setAuth(token, user) {
    localStorage.setItem("flowzint_token", token);
    localStorage.setItem("flowzint_user", JSON.stringify(user));
  },
  clear() {
    localStorage.removeItem("flowzint_token");
    localStorage.removeItem("flowzint_user");
  }
};

async function apiCall(method, path, body = null) {
  const headers = { "Content-Type": "application/json" };
  const token = Session.getToken();
  if (token) {
    headers["Authorization"] = `Bearer ${token}`;
  }

  const options = { method, headers };
  if (body) {
    options.body = JSON.stringify(body);
  }

  try {
    const res = await fetch(`${API_BASE}${path}`, options);
    const data = await res.json();
    if (!res.ok) {
      return { error: data.error || `HTTP error ${res.status}` };
    }
    return data;
  } catch (err) {
    return { error: "Network error. Make sure the backend Flask server is running." };
  }
}
