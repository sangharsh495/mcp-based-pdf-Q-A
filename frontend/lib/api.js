const API_BASE = "/api";

async function parseResponse(res) {
  const text = await res.text();
  try {
    return JSON.parse(text);
  } catch {
    throw new Error(text || `Server error (${res.status})`);
  }
}

export async function apiPost(path, body) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(body),
  });
  const data = await parseResponse(res);
  if (!res.ok) {
    throw new Error(data.detail || "Request failed");
  }
  return data;
}

export async function apiUpload(path, formData) {
  const res = await fetch(`${API_BASE}${path}`, {
    method: "POST",
    body: formData,
  });
  const data = await parseResponse(res);
  if (!res.ok) {
    throw new Error(data.detail || "Upload failed");
  }
  return data;
}

export function apiUrl(path) {
  return `${API_BASE}${path}`;
}
