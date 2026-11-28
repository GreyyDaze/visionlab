import type { ChainSpec, Job, ModelSpec } from "./types";

// In dev, Vite proxies /api to VITE_API_URL so the browser never calls the
// Kaggle tunnel directly (no CORS problem).
const API = import.meta.env.DEV ? "/api" : import.meta.env.VITE_API_URL || "/api";

function headers(token: string): HeadersInit {
  return { Authorization: `Bearer ${token}` };
}

export async function listModels(token: string): Promise<ModelSpec[]> {
  const response = await fetch(`${API}/models`, { headers: headers(token) });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function listChains(token: string): Promise<ChainSpec[]> {
  const response = await fetch(`${API}/chains`, { headers: headers(token) });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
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
    const response = await fetch(`${API}/uploads/reference`, {
      method: "POST",
      headers: headers(token),
      body: form,
    });
    if (!response.ok) throw new Error(await response.text());
    referencePath = (await response.json()).path;
  }
  const response = await fetch(`${API}/jobs`, {
    method: "POST",
    headers: { ...headers(token), "Content-Type": "application/json" },
    body: JSON.stringify({ goal, chain, model, reference_path: referencePath }),
  });
  if (!response.ok) throw new Error(await response.text());
  return (await response.json()).id as string;
}

export async function getJob(token: string, id: string): Promise<Job> {
  const response = await fetch(`${API}/jobs/${id}`, { headers: headers(token) });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function listJobs(token: string): Promise<Job[]> {
  const response = await fetch(`${API}/jobs`, { headers: headers(token) });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}

export async function downloadAsset(token: string, id: number): Promise<void> {
  const response = await fetch(`${API}/assets/${id}/download`, {
    headers: headers(token),
  });
  if (!response.ok) throw new Error(await response.text());
  const url = URL.createObjectURL(await response.blob());
  const link = document.createElement("a");
  link.href = url;
  link.download = `asset-${id}`;
  link.click();
  URL.revokeObjectURL(url);
}

export async function searchMemory(token: string, q: string): Promise<unknown[]> {
  const response = await fetch(`${API}/rag/search?q=${encodeURIComponent(q)}`, {
    headers: headers(token),
  });
  if (!response.ok) throw new Error(await response.text());
  return response.json();
}
