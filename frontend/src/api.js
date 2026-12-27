const API_BASE = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

export function getSessionId() {
  let id = localStorage.getItem("askdocly_session_id");
  if (!id) {
    id = crypto.randomUUID();
    localStorage.setItem("askdocly_session_id", id);
  }
  return id;
}

async function request(path, options = {}) {
  const headers = {
    "X-Session-Id": getSessionId(),
    ...(options.headers || {}),
  };
  const res = await fetch(`${API_BASE}${path}`, { ...options, headers });
  const data = await res.json().catch(() => ({}));
  if (!res.ok) {
    throw new Error(data.detail || `Request failed (${res.status})`);
  }
  return data;
}

export function listDocuments() {
  return request("/documents");
}

export function uploadDocument(file) {
  const form = new FormData();
  form.append("file", file);
  return request("/upload", { method: "POST", body: form });
}

export function deleteDocument(documentId) {
  return request(`/documents/${documentId}`, { method: "DELETE" });
}

export function askQuestion(question) {
  return request("/ask", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ question }),
  });
}

export function submitFeedback(payload) {
  return request("/feedback", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
}
