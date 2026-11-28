import { CheckCircle2, KeyRound, Server, XCircle } from "lucide-react";

export default function SettingsPage({
  token,
  onToken,
  online,
}: {
  token: string;
  onToken: (value: string) => void;
  online: boolean | null;
}) {
  const url = import.meta.env.VITE_API_URL || "not set";

  return (
    <div className="grid gap-5 lg:grid-cols-2">
      <section className="card p-5">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
            <Server size={17} />
          </div>
          <div>
            <h2 className="text-base font-semibold tracking-tight">Connection</h2>
            <p className="text-xs text-stone-500">Kaggle worker status</p>
          </div>
        </div>

        <div className="mt-5 rounded-lg border border-stone-200 bg-stone-50 p-4">
          <div className="flex items-center gap-2 text-sm font-medium text-stone-800">
            {online === true ? (
              <CheckCircle2 size={16} className="text-teal-600" />
            ) : (
              <XCircle size={16} className="text-rose-600" />
            )}
            {online === true ? "Worker online" : "Worker offline"}
          </div>
          <p className="mt-1 text-xs text-stone-500">
            {online === true
              ? "The dashboard can reach the API."
              : "The Kaggle notebook stopped or the tunnel URL changed."}
          </p>
        </div>

        <div className="mt-4">
          <label className="mb-1.5 block text-xs font-medium text-stone-600">
            Worker URL
          </label>
          <p className="break-all rounded-lg bg-stone-50 px-3 py-2 font-mono text-[11px] text-stone-500">
            {url}
          </p>
        </div>

        <div className="mt-4 rounded-lg bg-amber-50 p-4 text-xs leading-relaxed text-amber-900">
          To reconnect: restart the Kaggle kernel, uncomment the pull line in the
          first notebook cell, run all cells, then send me the new Worker URL.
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
            placeholder="Paste DASHBOARD_TOKEN from .env"
            className="field"
          />
          <p className="mt-2 text-[11px] leading-relaxed text-stone-400">
            The token is kept only in this browser session. It is never added to
            the repository.
          </p>
        </div>
      </section>
    </div>
  );
}
