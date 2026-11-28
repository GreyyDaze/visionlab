import type { ChainSpec, Job, ModelSpec } from "./types";

// In dev, Vite proxies /api to VITE_API_URL so the browser never calls the
// Kaggle tunnel directly (no CORS problem).
const API = import.meta.env.DEV ? "/api" : import.meta.env.VITE_API_URL || "/api";

const OFFLINE =
  "Worker is offline. Restart the Kaggle notebook and send me the new tunnel URL.";

function headers(token: string): HeadersInit {
  return { Authorization: `Bearer ${token}` };
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API}${path}`, init);
  } catch {
    throw new Error(OFFLINE);
  }
  const type = response.headers.get("content-type") || "";
  if (!response.ok || !type.includes("application/json")) {
    throw new Error(OFFLINE);
  }
  return response.json();
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${API}/health`);
    return response.ok && (response.headers.get("content-type") || "").includes("json");
  } catch {
    return false;
  }
}

export async function listModels(token: string): Promise<ModelSpec[]> {
  return request("/models", { headers: headers(token) });
}

export async function listChains(token: string): Promise<ChainSpec[]> {
  return request("/chains", { headers: headers(token) });
}

export async function submitJob(
  token: string,
  goal: string,
  chain: string,
  model: string,
  reference: File | null
): Promise<string> {
  let referencePath: string | null = null;
  if (reference) {
    const form = new FormData();
    form.append("file", reference);
    const uploaded = await request<{ path: string }>("/uploads/reference", {
      method: "POST",
      headers: headers(token),
      body: form,
    });
    referencePath = uploaded.path;
  }
  const created = await request<{ id: string }>("/jobs", {
    method: "POST",
    headers: { ...headers(token), "Content-Type": "application/json" },
    body: JSON.stringify({ goal, chain, model, reference_path: referencePath }),
  });
  return created.id;
}

export async function getJob(token: string, id: string): Promise<Job> {
  return request(`/jobs/${id}`, { headers: headers(token) });
}

export async function listJobs(token: string): Promise<Job[]> {
  return request("/jobs", { headers: headers(token) });
}

export async function downloadAsset(token: string, id: number): Promise<void> {
  let response: Response;
  try {
    response = await fetch(`${API}/assets/${id}/download`, {
      headers: headers(token),
    });
  } catch {
    throw new Error(OFFLINE);
  }
  const type = response.headers.get("content-type") || "";
  if (!response.ok || type.includes("text/html")) {
    throw new Error(OFFLINE);
  }
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = `asset-${id}`;
  link.click();
  URL.revokeObjectURL(url);
}

export async function searchMemory(token: string, q: string): Promise<unknown[]> {
  return request(`/rag/search?q=${encodeURIComponent(q)}`, {
    headers: headers(token),
  });
}
