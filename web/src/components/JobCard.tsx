import { CheckCircle2, Clock3, Download, Loader2 } from "lucide-react";
import type { Job } from "../types";

function StatusIcon({ status }: { status: string }) {
  if (status === "done") return <CheckCircle2 size={15} className="text-teal-600" />;
  if (status === "failed") return <Clock3 size={15} className="text-rose-600" />;
  return <Loader2 size={15} className="animate-spin text-amber-600" />;
}

export default function JobCard({
  job,
  onDownload,
}: {
  job: Job | null;
  onDownload: (id: number) => void;
}) {
  return (
    <section className="card p-5">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <Clock3 size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Current job</h2>
          <p className="text-xs text-stone-500">Live progress from the worker</p>
        </div>
      </div>

      {!job ? (
        <div className="mt-6 grid place-items-center rounded-xl border border-dashed border-stone-200 py-10 text-center">
          <div className="text-sm text-stone-500">No active job yet</div>
          <div className="mt-1 text-xs text-stone-400">
            Create one to see its steps here
          </div>
        </div>
      ) : (
        <div className="mt-5 space-y-3">
          <div className="flex items-center justify-between rounded-lg bg-stone-50 px-3 py-2">
            <span className="font-mono text-xs text-stone-600">
              {job.id.slice(0, 10)}
            </span>
            <span className="inline-flex items-center gap-1.5 text-xs font-medium capitalize text-stone-700">
              <StatusIcon status={job.status} />
              {job.status}
            </span>
          </div>

          {job.error && (
            <p className="rounded-lg bg-rose-50 px-3 py-2 text-xs text-rose-700">
              {job.error}
            </p>
          )}

          <div className="space-y-1.5">
            {job.steps.map((step) => (
              <div
                key={step.index}
                className="flex items-center justify-between rounded-lg border border-stone-100 px-3 py-2 text-xs"
              >
                <span className="text-stone-700">
                  {step.index}. {step.type}
                </span>
                <span className="flex items-center gap-1.5 text-stone-500 capitalize">
                  <StatusIcon status={step.status} />
                  {step.status}
                </span>
              </div>
            ))}
          </div>

          {job.assets.length > 0 && (
            <div className="flex flex-wrap gap-2 pt-1">
              {job.assets.map((asset) => (
                <button
                  key={asset.id}
                  onClick={() => onDownload(asset.id)}
                  className="btn-soft text-xs"
                >
                  <Download size={14} />
                  {asset.kind} · {(asset.size / 1024).toFixed(0)} KB
                </button>
              ))}
            </div>
          )}
        </div>
      )}
    </section>
  );
}
