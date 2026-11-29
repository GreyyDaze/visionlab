import { useEffect, useState } from "react";
import { ChevronDown, Download, History, Trash2 } from "lucide-react";
import { jobDuration, stepDuration } from "../format";
import type { Job } from "../types";
import AssetPreview from "./AssetPreview";

const STATUS_TEXT: Record<string, string> = {
  queued: "Waiting",
  running: "In progress",
  done: "Finished",
  failed: "Failed",
};

export default function HistoryCard({
  token,
  jobs,
  onDelete,
  onDownload,
  onDeleteAsset,
}: {
  token: string;
  jobs: Job[];
  onDelete: (id: string) => void;
  onDownload: (id: number, filename?: string) => void;
  onDeleteAsset: (id: number) => void;
}) {
  const [expanded, setExpanded] = useState<string[]>([]);
  const [now, setNow] = useState(Date.now());

  useEffect(() => {
    const timer = window.setInterval(() => setNow(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  function toggle(id: string) {
    setExpanded((current) =>
      current.includes(id) ? current.filter((item) => item !== id) : [...current, id]
    );
  }

  return (
    <section className="card p-5 lg:col-span-3">
      <div className="flex items-center gap-2">
        <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
          <History size={17} />
        </div>
        <div>
          <h2 className="text-base font-semibold tracking-tight">Recent work</h2>
          <p className="text-xs text-stone-500">Your last generated jobs</p>
        </div>
      </div>

      <div className="mt-4 divide-y divide-stone-100">
        {jobs.length === 0 && (
          <p className="py-8 text-center text-sm text-stone-400">
            No jobs yet — create your first one.
          </p>
        )}
        {jobs.map((job) => {
          const open = expanded.includes(job.id);
          const timing = jobDuration(job, now);
          return (
            <div key={job.id}>
              <div className="flex items-center gap-2 py-3">
                <button
                  onClick={() => toggle(job.id)}
                  className="flex min-w-0 flex-1 items-center gap-2 text-left"
                >
                  <ChevronDown
                    size={14}
                    className={`shrink-0 text-stone-400 transition ${open ? "rotate-180" : ""}`}
                  />
                  <span className="min-w-0">
                    <span className="block truncate text-sm font-medium text-stone-800">
                      {job.goal}
                    </span>
                    <span className="mt-1 flex flex-wrap items-center gap-1.5">
                      <span className="rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-medium text-teal-800">
                        {job.chain}
                      </span>
                      <span className="rounded-full bg-stone-100 px-2 py-0.5 text-[10px] font-medium text-stone-700">
                        {job.model}
                      </span>
                      <span className="font-mono text-[10px] text-stone-400">
                        {job.id.slice(0, 10)}
                      </span>
                      {timing && (
                        <span className="text-[10px] font-medium text-teal-700">{timing}</span>
                      )}
                    </span>
                  </span>
                </button>
                <div className="flex shrink-0 items-center gap-2">
                  <span className="rounded-full bg-stone-100 px-2.5 py-1 text-[11px] font-medium capitalize text-stone-600">
                    {STATUS_TEXT[job.status] || job.status}
                  </span>
                  <button
                    onClick={() => onDelete(job.id)}
                    className="text-stone-400 hover:text-rose-600"
                    aria-label="Delete job"
                  >
                    <Trash2 size={15} />
                  </button>
                </div>
              </div>

              {open && (
                <div className="mb-4 space-y-3 rounded-lg bg-stone-50 p-3">
                  {job.steps.length === 0 && (
                    <p className="text-xs text-stone-400">No steps recorded.</p>
                  )}
                  {job.steps.map((step) => (
                    <div
                      key={step.index}
                      className="flex items-center justify-between gap-2 text-xs"
                    >
                      <span className="min-w-0 truncate text-stone-700">
                        {step.index + 1}. {step.title || step.type}
                      </span>
                      <span className="shrink-0 text-[11px] capitalize text-stone-500">
                        {STATUS_TEXT[step.status] || step.status}
                        {stepDuration(step, now) && ` · ${stepDuration(step, now)}`}
                      </span>
                    </div>
                  ))}
                  {job.error && (
                    <p className="text-xs text-rose-600">{job.error}</p>
                  )}
                  {job.assets.length > 0 && (
                    <div className="grid gap-3 border-t border-stone-200 pt-3 sm:grid-cols-2">
                      {job.assets.map((asset) => (
                        <div key={asset.id} className="space-y-2">
                          <AssetPreview token={token} asset={asset} />
                          <div className="flex items-center justify-between gap-2">
                            <span className="min-w-0 truncate text-[11px] text-stone-500">
                              {asset.filename} · {(asset.size / 1024).toFixed(0)} KB
                            </span>
                            <div className="flex shrink-0 gap-1">
                              <button
                                onClick={() => onDownload(asset.id, asset.filename)}
                                className="btn-soft text-[11px]"
                              >
                                <Download size={12} />
                                Download
                              </button>
                              <button
                                onClick={() => onDeleteAsset(asset.id)}
                                className="btn-soft text-[11px] text-rose-600"
                              >
                                <Trash2 size={12} />
                              </button>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>
          );
        })}
      </div>
    </section>
  );
}
