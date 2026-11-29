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

export function validWorkerUrl(url: string): boolean {
  return /^https:\/\/[^\s/]+/.test(url.trim());
}

function base(): string {
  return getWorkerUrl() || "/api";
}

function headers(token: string): HeadersInit {
  return { Authorization: `Bearer ${token}` };
}

function emit(name: string): void {
  window.dispatchEvent(new Event(name));
}

async function errorMessage(response: Response): Promise<string> {
  try {
    const body = await response.json();
    const detail = body?.detail;
    if (typeof detail === "string" && detail) {
      if (response.status === 401) return "Invalid dashboard token. Open Settings → Access and paste the DASHBOARD_TOKEN from Kaggle Secrets.";
      if (response.status === 409) return `This goal was blocked by your memory: ${detail}`;
      if (response.status === 413) return "That file is too large (maximum 50 MB).";
      return detail;
    }
  } catch {
    // fall through
  }
  if (response.status === 401) return "Invalid dashboard token. Open Settings → Access.";
  return `Request failed (${response.status}). Check the worker URL in Settings.`;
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
    if (!type.includes("application/json")) {
      throw new Error(response.ok ? "Worker returned an unexpected response." : OFFLINE);
    }
    if (!response.ok) throw new Error(await errorMessage(response));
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

export async function checkHealth(token: string): Promise<boolean> {
  try {
    const response = token
      ? await fetch(`${base()}/models`, { headers: headers(token) })
      : await fetch(`${base()}/health`);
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

async function fetchAsset(token: string, id: number, mime = ""): Promise<string> {
  let response: Response;
  try {
    response = await fetch(`${base()}/assets/${id}/download`, { headers: headers(token) });
  } catch {
    throw new Error(OFFLINE);
  }
  if (!response.ok || (response.headers.get("content-type") || "").includes("text/html")) {
    throw new Error(await errorMessage(response));
  }
  const blob = await response.blob();
  const typed = mime && blob.type !== mime ? new Blob([blob], { type: mime }) : blob;
  return URL.createObjectURL(typed);
}

export async function assetPreviewUrl(
  token: string,
  id: number,
  mime = ""
): Promise<string> {
  emit("visionlab:api-start");
  try {
    return await fetchAsset(token, id, mime);
  } finally {
    emit("visionlab:api-end");
  }
}

export async function downloadAsset(
  token: string,
  id: number,
  filename?: string
): Promise<void> {
  emit("visionlab:api-start");
  try {
    const url = await fetchAsset(token, id);
    const link = document.createElement("a");
    link.href = url;
    link.download = filename || `asset-${id}`;
    document.body.appendChild(link);
    link.click();
    link.remove();
    window.setTimeout(() => URL.revokeObjectURL(url), 30_000);
  } finally {
    emit("visionlab:api-end");
  }
}

export async function searchMemory(token: string, q: string): Promise<unknown[]> {
  return request(`/rag/search?q=${encodeURIComponent(q)}`, {
    headers: headers(token),
  });
}
