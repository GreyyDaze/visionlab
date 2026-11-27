import { useEffect, useRef, useState } from "react";
import {
  downloadAsset,
  getJob,
  Job,
  listJobs,
  searchMemory,
  submitJob,
} from "./api";

const CHAINS = [
  "simple-reel",
  "concept-copy",
  "quality-polish",
  "best-concept",
  "motion-reel",
];
const MODELS = ["pixart", "sdxl-lcm", "sdxl-turbo", "animate-sd15"];

export default function App() {
  const [token, setToken] = useState(sessionStorage.getItem("token") || "");
  const [goal, setGoal] = useState("premium studio product photo of a ceramic mug");
  const [chain, setChain] = useState(CHAINS[0]);
  const [model, setModel] = useState(MODELS[0]);
  const [reference, setReference] = useState<File | null>(null);
  const [jobs, setJobs] = useState<Job[]>([]);
  const [current, setCurrent] = useState<Job | null>(null);
  const [error, setError] = useState("");
  const [query, setQuery] = useState("");
  const [results, setResults] = useState<unknown[]>([]);
  const poll = useRef<number | null>(null);

  useEffect(() => {
    sessionStorage.setItem("token", token);
  }, [token]);

  useEffect(() => {
    if (!token) return;
    listJobs(token).then(setJobs).catch((e) => setError(String(e)));
  }, [token]);

  useEffect(() => {
    if (poll.current) window.clearInterval(poll.current);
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
          setError(String(e));
        }
      }, 2500);
    }
    return () => {
      if (poll.current) window.clearInterval(poll.current);
    };
  }, [current?.id, current?.status, token]);

  async function start() {
    setError("");
    try {
      const id = await submitJob(token, goal, chain, model, reference);
      setCurrent(await getJob(token, id));
    } catch (e) {
      setError(String(e));
    }
  }

  async function search() {
    try {
      setResults(await searchMemory(token, query));
    } catch (e) {
      setError(String(e));
    }
  }

  return (
    <div className="min-h-screen bg-slate-950 text-slate-100 p-6">
      <div className="max-w-5xl mx-auto space-y-6">
        <header className="flex items-center justify-between">
          <h1 className="text-2xl font-semibold tracking-tight">visionlab</h1>
          <input
            type="password"
            value={token}
            onChange={(e) => setToken(e.target.value)}
            placeholder="API token"
            className="w-64 rounded bg-slate-800 px-3 py-2 text-sm"
          />
        </header>

        <section className="grid gap-4 rounded-xl bg-slate-900 p-5">
          <textarea
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            rows={3}
            className="w-full rounded bg-slate-800 p-3 text-sm"
            placeholder="Describe the product or scene you want"
          />
          <div className="grid grid-cols-1 gap-3 md:grid-cols-3">
            <select value={chain} onChange={(e) => setChain(e.target.value)} className="rounded bg-slate-800 p-2 text-sm">
              {CHAINS.map((c) => <option key={c}>{c}</option>)}
            </select>
            <select value={model} onChange={(e) => setModel(e.target.value)} className="rounded bg-slate-800 p-2 text-sm">
              {MODELS.map((m) => <option key={m}>{m}</option>)}
            </select>
            <input
              type="file"
              accept="image/*,video/*"
              onChange={(e) => setReference(e.target.files?.[0] || null)}
              className="text-sm"
            />
          </div>
          <button onClick={start} className="justify-self-start rounded bg-indigo-600 px-5 py-2 text-sm font-medium">
            Generate
          </button>
          {error && <p className="text-sm text-rose-400">{error}</p>}
        </section>

        {current && (
          <section className="rounded-xl bg-slate-900 p-5">
            <h2 className="mb-2 text-lg font-medium">Job {current.id.slice(0, 8)} — {current.status}</h2>
            {current.error && <p className="text-rose-400 text-sm">{current.error}</p>}
            <div className="space-y-1">
              {current.steps.map((step) => (
                <div key={step.index} className="flex justify-between text-sm text-slate-300">
                  <span>{step.index}: {step.type}</span>
                  <span>{step.status}</span>
                </div>
              ))}
            </div>
            <div className="mt-4 flex flex-wrap gap-3">
              {current.assets.map((asset) => (
                <button
                  key={asset.id}
                  onClick={() => downloadAsset(token, asset.id)}
                  className="rounded bg-slate-700 px-3 py-2 text-sm"
                >
                  {asset.kind} · {(asset.size / 1024).toFixed(0)} KB
                </button>
              ))}
            </div>
          </section>
        )}

        <section className="rounded-xl bg-slate-900 p-5">
          <h2 className="mb-3 text-lg font-medium">History</h2>
          <div className="space-y-1">
            {jobs.map((job) => (
              <div key={job.id} className="flex justify-between text-sm">
                <span className="truncate">{job.goal}</span>
                <span className="ml-3 text-slate-400">{job.status}</span>
              </div>
            ))}
          </div>
        </section>

        <section className="rounded-xl bg-slate-900 p-5">
          <h2 className="mb-3 text-lg font-medium">Memory search</h2>
          <div className="flex gap-2">
            <input
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              className="flex-1 rounded bg-slate-800 p-2 text-sm"
              placeholder="Search learned cases"
            />
            <button onClick={search} className="rounded bg-indigo-600 px-4 text-sm">Search</button>
          </div>
          <pre className="mt-3 max-h-60 overflow-auto text-xs text-slate-400">
            {JSON.stringify(results, null, 2)}
          </pre>
        </section>
      </div>
    </div>
  );
}
