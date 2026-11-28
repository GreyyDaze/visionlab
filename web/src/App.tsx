import { useEffect, useRef, useState } from "react";
import GenerateCard from "./components/GenerateCard";
import HistoryCard from "./components/HistoryCard";
import JobCard from "./components/JobCard";
import MemoryCard from "./components/MemoryCard";
import Sidebar from "./components/Sidebar";
import Topbar from "./components/Topbar";
import {
  downloadAsset,
  getJob,
  listJobs,
  searchMemory,
  submitJob,
} from "./api";
import type { Job } from "./types";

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
  const [goal, setGoal] = useState(
    "premium studio product photo of a ceramic mug on marble, soft light"
  );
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
    <div className="flex min-h-screen">
      <Sidebar tokenReady={Boolean(token)} />
      <main className="min-w-0 flex-1 px-6 py-7 lg:px-9">
        <div className="mx-auto max-w-6xl">
          <Topbar token={token} onToken={setToken} />

          <div className="grid gap-5 lg:grid-cols-3">
            <GenerateCard
              goal={goal}
              setGoal={setGoal}
              chain={chain}
              setChain={setChain}
              model={model}
              setModel={setModel}
              reference={reference}
              setReference={setReference}
              onGenerate={start}
              busy={current?.status === "queued" || current?.status === "running"}
              error={error}
              tokenReady={Boolean(token)}
            />
            <JobCard
              job={current}
              onDownload={(id) => downloadAsset(token, id)}
            />
            <HistoryCard jobs={jobs} />
            <MemoryCard
              query={query}
              setQuery={setQuery}
              onSearch={search}
              results={results}
            />
          </div>
        </div>
      </main>
    </div>
  );
}
