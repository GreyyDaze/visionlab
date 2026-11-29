import { useEffect, useState } from "react";
import { CheckCircle2, KeyRound, Link2, Server, XCircle } from "lucide-react";
import {
  clearWorkerUrl,
  getVersion,
  getWorkerUrl,
  setWorkerUrl,
  validWorkerUrl,
} from "../api";

export default function SettingsPage({
  token,
  onToken,
  online,
  onSaved,
}: {
  token: string;
  onToken: (value: string) => void;
  online: boolean | null;
  onSaved: () => void;
}) {
  const [url, setUrl] = useState(getWorkerUrl());
  const [build, setBuild] = useState("checking…");
  const [urlError, setUrlError] = useState("");

  useEffect(() => {
    getVersion().then((value) => setBuild(`${value.version} (${value.commit})`));
  }, [online]);

  function save() {
    if (url.trim() && !validWorkerUrl(url)) {
      setUrlError("Enter a full URL starting with https://");
      return;
    }
    setUrlError("");
    setWorkerUrl(url);
    onSaved();
  }

  function clear() {
    clearWorkerUrl();
    setUrl("");
    onSaved();
  }

  return (
    <div className="grid gap-5 lg:grid-cols-2">
      <section className="card p-5">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
            <Server size={17} />
          </div>
          <div>
            <h2 className="text-base font-semibold tracking-tight">Connection</h2>
            <p className="text-xs text-stone-500">Kaggle worker URL and status</p>
          </div>
        </div>

        <div className="mt-5 rounded-lg border border-stone-200 bg-stone-50 p-4">
          <div className="flex items-center gap-2 text-sm font-medium text-stone-800">
            {online === true ? (
              <CheckCircle2 size={16} className="text-teal-600" />
            ) : (
              <XCircle size={16} className="text-rose-600" />
            )}
            {online === true
              ? "Connected"
              : !token
                ? "Token needed"
                : "Worker offline"}
          </div>
          <p className="mt-1 text-xs text-stone-500">
            {online === true
              ? "The dashboard can reach the API with your token."
              : !token
                ? "Paste DASHBOARD_TOKEN in Access to the right."
                : "Start the Kaggle notebook, then paste its new tunnel URL below."}
          </p>
          <p className="mt-2 font-mono text-[11px] text-stone-400">
            Worker build: {build}
          </p>
        </div>

        <div className="mt-4">
          <label className="mb-1.5 flex items-center gap-1.5 text-xs font-medium text-stone-600">
            <Link2 size={14} />
            Worker URL
          </label>
          <input
            value={url}
            onChange={(event) => setUrl(event.target.value)}
            placeholder="https://...trycloudflare.com"
            className="field"
          />
          <div className="mt-2 flex gap-2">
            <button onClick={save} className="btn-primary text-xs">
              Save & reconnect
            </button>
            <button onClick={clear} className="btn-soft text-xs">
              Clear
            </button>
          </div>
          {urlError && <p className="mt-2 text-[11px] text-rose-600">{urlError}</p>}
          <p className="mt-2 text-[11px] leading-relaxed text-stone-400">
            Saved only in this browser. Every API call uses the latest value
            immediately — no restart needed.
          </p>
        </div>

        <div className="mt-4 rounded-lg bg-amber-50 p-4 text-xs leading-relaxed text-amber-900">
          The URL changes every Kaggle session. Restart the notebook, run all
          cells, then paste the new URL here.
        </div>
      </section>

      <section className="card p-5">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
            <KeyRound size={17} />
          </div>
          <div>
            <h2 className="text-base font-semibold tracking-tight">Access</h2>
            <p className="text-xs text-stone-500">API authentication</p>
          </div>
        </div>

        <div className="mt-5">
          <label className="mb-1.5 block text-xs font-medium text-stone-600">
            Dashboard token
          </label>
          <input
            type="password"
            value={token}
            onChange={(event) => onToken(event.target.value)}
            placeholder="Paste DASHBOARD_TOKEN from Kaggle Secrets"
            className="field"
          />
          <div className="mt-2 flex items-center gap-3">
            <p className="text-[11px] leading-relaxed text-stone-400">
              Saved only in this browser. Never added to the repository.
            </p>
            {token && (
              <button
                onClick={() => onToken("")}
                className="shrink-0 text-[11px] text-rose-600 hover:underline"
              >
                Forget token
              </button>
            )}
          </div>
          <p className="mt-3 rounded-lg bg-stone-50 p-3 text-[11px] leading-relaxed text-stone-500">
            Find it in Kaggle → Notebook Settings → Secrets → DASHBOARD_TOKEN.
            The same value is used by the worker to protect the API.
          </p>
        </div>
      </section>
    </div>
  );
}
