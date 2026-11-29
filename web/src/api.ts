import type { ChainSpec, Job, ModelSpec } from "./types";

const STORAGE_KEY = "visionlab_worker_url";
const OFFLINE =
  "Worker is offline. Restart the Kaggle notebook and paste the new tunnel URL in Settings.";

export function getWorkerUrl(): string {
  return (localStorage.getItem(STORAGE_KEY) || import.meta.env.VITE_API_URL || "").replace(/\/$/, "");
}

export function setWorkerUrl(url: string): void {
  const clean = url.trim().replace(/\/$/, "");
  if (clean) localStorage.setItem(STORAGE_KEY, clean);
}

export function clearWorkerUrl(): void {
  localStorage.removeItem(STORAGE_KEY);
}

// Read on every call so changing the URL in Settings takes effect immediately.
function base(): string {
  return getWorkerUrl() || (import.meta.env.DEV ? "/api" : "/api");
}

function headers(token: string): HeadersInit {
  return { Authorization: `Bearer ${token}` };
}

function emit(name: string): void {
  window.dispatchEvent(new Event(name));
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  emit("visionlab:api-start");
  try {
    let response: Response;
    try {
      response = await fetch(`${base()}${path}`, init);
    } catch {
      throw new Error(OFFLINE);
    }
    const type = response.headers.get("content-type") || "";
    if (!response.ok || !type.includes("application/json")) {
      throw new Error(OFFLINE);
    }
    return await response.json();
  } finally {
    emit("visionlab:api-end");
  }
}

export async function getVersion(): Promise<{ version: string; commit: string }> {
  try {
    const response = await fetch(`${base()}/version`);
    if (!response.ok || !(response.headers.get("content-type") || "").includes("json")) {
      return { version: "?", commit: "unknown" };
    }
    return await response.json();
  } catch {
    return { version: "?", commit: "unknown" };
  }
}

export async function checkHealth(): Promise<boolean> {
  try {
    const response = await fetch(`${base()}/health`);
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

export async function deleteJob(token: string, id: string): Promise<void> {
  await request(`/jobs/${id}`, { method: "DELETE", headers: headers(token) });
}

export async function deleteAsset(token: string, id: number): Promise<void> {
  await request(`/assets/${id}`, { method: "DELETE", headers: headers(token) });
}

export async function assetPreviewUrl(token: string, id: number): Promise<string> {
  emit("visionlab:api-start");
  try {
    let response: Response;
    try {
      response = await fetch(`${base()}/assets/${id}/download`, {
        headers: headers(token),
      });
    } catch {
      throw new Error(OFFLINE);
    }
    if (!response.ok || (response.headers.get("content-type") || "").includes("text/html")) {
      throw new Error(OFFLINE);
    }
    const blob = await response.blob();
    const type = response.headers.get("content-type") || "";
    // Storage returns octet-stream; tag it so <img> renders the PNG reliably.
    const image = type.includes("octet-stream")
      ? new Blob([blob], { type: "image/png" })
      : blob;
    return URL.createObjectURL(image);
  } finally {
    emit("visionlab:api-end");
  }
}

export async function downloadAsset(token: string, id: number): Promise<void> {
  emit("visionlab:api-start");
  try {
    let response: Response;
    try {
      response = await fetch(`${base()}/assets/${id}/download`, {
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
  } finally {
    emit("visionlab:api-end");
  }
}

export async function searchMemory(token: string, q: string): Promise<unknown[]> {
  return request(`/rag/search?q=${encodeURIComponent(q)}`, {
    headers: headers(token),
  });
}
