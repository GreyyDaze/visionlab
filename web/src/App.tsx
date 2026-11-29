import { useEffect, useRef, useState } from "react";
import AssetsCard from "./components/AssetsCard";
import ChainsCard from "./components/ChainsCard";
import GenerateCard from "./components/GenerateCard";
import HistoryCard from "./components/HistoryCard";
import JobCard from "./components/JobCard";
import MemoryCard from "./components/MemoryCard";
import Sidebar, { MobileNav, type Page } from "./components/Sidebar";
import Topbar from "./components/Topbar";
import {
  checkHealth,
  deleteAsset,
  deleteJob,
  downloadAsset,
  getJob,
  getWorkerUrl,
  listChains,
  listJobs,
  listModels,
  searchMemory,
  submitJob,
} from "./api";
import { FALLBACK_CHAINS, FALLBACK_MODELS } from "./constants";
import SettingsPage from "./components/SettingsPage";
import type { Asset, ChainSpec, Job, ModelSpec } from "./types";

const TITLES: Record<Page, [string, string]> = {
  dashboard: ["Hello, creator", "Here's what's happening in your studio today."],
  generate: ["Generate", "Create a new image or video from a goal."],
  library: ["Library", "Everything you've generated, in one place."],
  chains: ["Recipes", "Multi-step recipes built from the models."],
  memory: ["Memory", "Search what the system has learned."],
  files: ["Files", "Download your generated assets."],
  settings: ["Settings", "Connection and access settings."],
};

const REFERENCE_REQUIRED = ["concept-copy", "best-concept"];

function errorMessage(e: unknown): string {
  return e instanceof Error ? e.message : String(e);
}

export default function App() {
  const [page, setPage] = useState<Page>("dashboard");
  const [token, setToken] = useState(localStorage.getItem("visionlab_token") || "");
  const [goal, setGoal] = useState(
    "premium studio product photo of a ceramic mug on marble, soft light"
  );
  const [chains, setChains] = useState<ChainSpec[]>([]);
  const [models, setModels] = useState<ModelSpec[]>([]);
  const [chain, setChain] = useState("image-only");
  const [model, setModel] = useState("sd35-medium");
  const [reference, setReference] = useState<File | null>(null);
  const [apiBusy, setApiBusy] = useState(0);
  const [online, setOnline] = useState<boolean | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [current, setCurrent] = useState<Job | null>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<unknown[]>([]);
  const poll = useRef<number | null>(null);

  useEffect(() => {
    if (token) localStorage.setItem("visionlab_token", token);
    else localStorage.removeItem("visionlab_token");
  }, [token]);

  useEffect(() => {
    const start = () => setApiBusy((value) => value + 1);
    const end = () => setApiBusy((value) => Math.max(0, value - 1));
    window.addEventListener("visionlab:api-start", start);
    window.addEventListener("visionlab:api-end", end);
    return () => {
      window.removeEventListener("visionlab:api-start", start);
      window.removeEventListener("visionlab:api-end", end);
    };
  }, []);

  useEffect(() => {
    let active = true;
    const refresh = () => checkHealth(token).then((value) => active && setOnline(value));
    refresh();
    const timer = window.setInterval(refresh, 5000);
    return () => {
      active = false;
      window.clearInterval(timer);
    };
  }, [token]);

  useEffect(() => {
    if (!token) return;
    listJobs(token)
      .then((items) => {
        setJobs(items);
        setCurrent((previous) =>
          previous ??
          items.find((item) => ["queued", "running"].includes(item.status)) ??
          items[0] ??
          null
        );
      })
      .catch((e) => setError(String(e)));
    listModels(token)
      .then(setModels)
      .catch(() => setModels(FALLBACK_MODELS));
    listChains(token)
      .then(setChains)
      .catch(() => setChains(FALLBACK_CHAINS));
  }, [token]);

  function handleChainChange(value: string) {
    setChain(value);
    // Only motion-reel uses a video generator; other video recipes render a
    // still with camera motion and must keep an image model selected.
    const preferredKind = value === "motion-reel" ? "video" : "image";
    const options = models.filter((item) => item.kind === preferredKind);
    const preferred =
      options.find((item) => item.name === (value === "motion-reel" ? "animate-sd15" : "sd35-medium")) ??
      options.find((item) => item.name === "sdxl-lcm") ??
      options[0];
    if (preferred) setModel(preferred.name);
  }

  useEffect(() => {
    if (poll.current) window.clearInterval(poll.current);
    if (online === false) return;
    if (current && ["queued", "running"].includes(current.status)) {
      poll.current = window.setInterval(async () => {
        try {
          const updated = await getJob(token, current.id);
          setCurrent(updated);
          if (!["queued", "running"].includes(updated.status)) {
            if (poll.current) window.clearInterval(poll.current);
            setJobs(await listJobs(token));
          }
        } catch (e) {
          setError(errorMessage(e));
        }
      }, 2500);
    }
    return () => {
      if (poll.current) window.clearInterval(poll.current);
    };
  }, [current?.id, current?.status, token, online]);

  async function start(override?: {
    goal?: string;
    chain?: string;
    model?: string;
    reference?: File | null;
  }) {
    setError("");
    const useGoal = override?.goal ?? goal;
    const useChain = override?.chain ?? chain;
    const useModel = override?.model ?? model;
    const useRef = override?.reference !== undefined ? override.reference : reference;
    if (REFERENCE_REQUIRED.includes(useChain) && !useRef) {
      setError(
        "This recipe needs a reference video. Upload one in Create, then generate again."
      );
      return;
    }
    try {
      const id = await submitJob(token, useGoal, useChain, useModel, useRef);
      const created = await getJob(token, id);
      setJobs((items) => [created, ...items.filter((item) => item.id !== id)]);
      setCurrent(created);
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  function retry(job: Job) {
    setGoal(job.goal);
    setChain(job.chain);
    setModel(job.model);
    void start({ goal: job.goal, chain: job.chain, model: job.model, reference: null });
  }

  async function removeJob(id: string) {
    try {
      await deleteJob(token, id);
      setJobs(await listJobs(token));
      if (current?.id === id) setCurrent(null);
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  async function removeAsset(id: number) {
    try {
      await deleteAsset(token, id);
      setJobs(await listJobs(token));
      if (current) setCurrent(await getJob(token, current.id));
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  async function search() {
    try {
      setResults(await searchMemory(token, query));
    } catch (e) {
      setError(errorMessage(e));
    }
  }

  // Older workers return jobs without assets; ignore those instead of
  // rendering undefined rows and breaking Library/Files.
  const assets: Asset[] = Array.from(
    new Map(
      [...(current?.assets ?? []), ...jobs.flatMap((job) => job.assets ?? [])]
        .filter((asset): asset is Asset => Boolean(asset && typeof asset.id === "number"))
        .map((asset) => [asset.id, asset])
    ).values()
  );
  const generateProps = {
    goal,
    setGoal,
    chain,
    onChainChange: handleChainChange,
    model,
    setModel,
    models,
    chains,
    reference,
    setReference,
    onGenerate: start,
    onOpenSettings: () => setPage("settings"),
    busy: current?.status === "queued" || current?.status === "running",
    error,
    tokenReady: Boolean(token),
  };
  const memoryProps = {
    query,
    setQuery,
    onSearch: search,
    results,
    busy: apiBusy > 0,
  };

  return (
    <div className="flex min-h-screen">
      {apiBusy > 0 && (
        <div className="fixed inset-x-0 top-0 z-50 h-0.5 overflow-hidden bg-teal-100">
          <div className="h-full w-1/3 animate-pulse bg-teal-600" />
        </div>
      )}
      <Sidebar
        active={page}
        onNavigate={setPage}
        online={online}
        tokenReady={Boolean(token)}
      />
      <main className="min-w-0 flex-1 px-6 py-7 lg:px-9">
        <MobileNav active={page} onNavigate={setPage} />
        <div className="mx-auto max-w-6xl">
          <Topbar title={TITLES[page][0]} subtitle={TITLES[page][1]} />

          {(!token || !getWorkerUrl()) && page !== "settings" && (
            <div className="mb-5 rounded-xl border border-amber-200 bg-amber-50 px-4 py-3 text-xs text-amber-900">
              <p className="font-medium">One-time setup</p>
              <p className="mt-1">
                {!getWorkerUrl()
                  ? "Run the Kaggle notebook, copy its printed Worker URL, then paste it in Settings. "
                  : ""}
                {!token
                  ? "Add the DASHBOARD_TOKEN from Kaggle Secrets in Settings → Access."
                  : ""}
              </p>
              <button
                onClick={() => setPage("settings")}
                className="btn-soft mt-2 text-xs"
              >
                Open Settings
              </button>
            </div>
          )}

          {online === false && (
            <div className="mb-5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-3 text-xs text-rose-800">
              Cannot reach the worker with the current settings. Check the
              tunnel URL and token in Settings; restart Kaggle if the URL expired.
            </div>
          )}

          {page === "settings" && (
            <SettingsPage
              token={token}
              onToken={setToken}
              online={online}
              onSaved={() => {
                setOnline(null);
                setError("");
                checkHealth(token).then(setOnline);
                if (token) {
                  listModels(token).then(setModels).catch(() => setModels(FALLBACK_MODELS));
                  listChains(token).then(setChains).catch(() => setChains(FALLBACK_CHAINS));
                  listJobs(token)
      .then((items) => {
        setJobs(items);
        setCurrent((previous) =>
          previous ??
          items.find((item) => ["queued", "running"].includes(item.status)) ??
          items[0] ??
          null
        );
      })
      .catch((e) => setError(String(e)));
                }
              }}
            />
          )}

          {page !== "settings" && (
          <div className="grid gap-5 lg:grid-cols-3">
            {page === "dashboard" && (
              <>
                <GenerateCard {...generateProps} />
                <JobCard
                  token={token}
                  job={current}
                  onRetry={retry}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                />
                <HistoryCard
                  token={token}
                  jobs={jobs}
                  onDelete={removeJob}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                  onDeleteAsset={removeAsset}
                />
                <MemoryCard {...memoryProps} />
              </>
            )}
            {page === "generate" && (
              <>
                <GenerateCard {...generateProps} />
                <JobCard
                  token={token}
                  job={current}
                  onRetry={retry}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                />
                <HistoryCard
                  token={token}
                  jobs={jobs}
                  onDelete={removeJob}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                  onDeleteAsset={removeAsset}
                />
              </>
            )}
            {page === "library" && (
              <>
                <AssetsCard
                  token={token}
                  assets={assets}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                  onDelete={removeAsset}
                />
                <HistoryCard
                  token={token}
                  jobs={jobs}
                  onDelete={removeJob}
                  onDownload={(id, name) => downloadAsset(token, id, name)}
                  onDeleteAsset={removeAsset}
                />
              </>
            )}
            {page === "chains" && (
              <ChainsCard
                chains={chains}
                onUse={(name, destination) => {
                  handleChainChange(name);
                  setPage(destination);
                }}
              />
            )}
            {page === "memory" && <MemoryCard {...memoryProps} />}
            {page === "files" && (
              <AssetsCard
                token={token}
                assets={assets}
                onDownload={(id, name) => downloadAsset(token, id, name)}
                onDelete={removeAsset}
              />
            )}
          </div>
          )}
        </div>
      </main>
    </div>
  );
}
