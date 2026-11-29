import { useEffect, useState } from "react";
import {
  CheckCircle2,
  ChevronDown,
  Clock3,
  Download,
  Loader2,
  XCircle,
} from "lucide-react";
import type { Job, JobStep } from "../types";
import AssetPreview from "./AssetPreview";

const STATUS_TEXT: Record<string, string> = {
  queued: "Waiting",
  running: "In progress",
  done: "Finished",
  failed: "Failed",
};

function StatusIcon({ status }: { status: string }) {
  if (status === "done") return <CheckCircle2 size={15} className="text-teal-600" />;
  if (status === "failed") return <XCircle size={15} className="text-rose-600" />;
  if (status === "running") return <Loader2 size={15} className="animate-spin text-amber-600" />;
  return <Clock3 size={15} className="text-stone-400" />;
}

function StepRow({
  step,
  model,
  open,
  onToggle,
}: {
  step: JobStep;
  model: string;
  open: boolean;
  onToggle: () => void;
}) {
  const title = step.title || step.type;
  const detail = step.description || "Working on this step.";

  return (
    <div className="rounded-lg border border-stone-200/80 bg-white">
      <button
        onClick={onToggle}
        className="flex w-full items-center justify-between gap-2 px-3 py-2.5 text-left"
      >
        <span className="flex min-w-0 items-center gap-2">
          <StatusIcon status={step.status} />
          <span className="truncate text-xs font-medium text-stone-800">
            {step.index + 1}. {title}
          </span>
        </span>
        <span className="flex shrink-0 items-center gap-2">
          <span className="text-[11px] text-stone-500">
            {STATUS_TEXT[step.status] || step.status}
          </span>
          <ChevronDown
            size={14}
            className={`text-stone-400 transition ${open ? "rotate-180" : ""}`}
          />
        </span>
      </button>

      {open && (
        <div className="space-y-2 border-t border-stone-100 px-3 py-3 text-[11px] leading-relaxed text-stone-500">
          <p>{detail}</p>
          <p>Model: {model}</p>
          {step.output_path && (
            <p className="break-all font-mono text-stone-400">
              Output: {step.output_path}
            </p>
          )}
          {step.scores && (
            <pre className="whitespace-pre-wrap font-mono text-stone-400">
              {JSON.stringify(step.scores, null, 2)}
            </pre>
          )}
        </div>
      )}
    </div>
  );
}

export default function JobCard({
  token,
  job,
  onDownload,
}: {
  token: string;
  job: Job | null;
  onDownload: (id: number) => void;
}) {
  const [openSteps, setOpenSteps] = useState<number[]>([]);

  useEffect(() => {
    if (job) setOpenSteps(job.steps.map((step) => step.index));
  }, [job?.id, job?.steps.length]);

  function toggle(index: number) {
    setOpenSteps((current) =>
      current.includes(index)
        ? current.filter((item) => item !== index)
        : [...current, index]
    );
  }

  if (!job) {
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
        <div className="mt-5 grid h-72 place-items-center rounded-xl border border-dashed border-stone-200 text-center">
          <div>
            <div className="text-sm text-stone-500">No active job yet</div>
            <div className="mt-1 text-xs text-stone-400">
              Create one to see its steps here
            </div>
          </div>
        </div>
      </section>
    );
  }

  const finished = job.steps.filter((step) => step.status === "done").length;

  return (
    <section className="card p-5">
      <div className="flex items-center justify-between gap-2">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
            <Clock3 size={17} />
          </div>
          <div>
            <h2 className="text-base font-semibold tracking-tight">Current job</h2>
            <p className="text-xs text-stone-500">Live progress from the worker</p>
          </div>
        </div>
        <span className="inline-flex items-center gap-1.5 rounded-full bg-stone-100 px-2.5 py-1 text-[11px] font-medium text-stone-700">
          <StatusIcon status={job.status} />
          {STATUS_TEXT[job.status] || job.status}
        </span>
      </div>

      <p className="mt-4 flex flex-wrap items-center gap-2 text-[11px] text-stone-500">
        <span className="rounded-full bg-teal-50 px-2 py-0.5 font-medium text-teal-800">
          {job.chain}
        </span>
        <span className="rounded-full bg-stone-100 px-2 py-0.5 font-medium text-stone-700">
          {job.model}
        </span>
      </p>
      <p className="mt-2 truncate text-xs text-stone-600" title={job.goal}>
        {job.goal}
      </p>
      <div className="mt-2 flex items-center gap-2">
        <div className="h-1.5 flex-1 overflow-hidden rounded-full bg-stone-100">
          <div
            className="h-full rounded-full bg-teal-500 transition-all"
            style={{
              width: `${job.steps.length ? (finished / job.steps.length) * 100 : 0}%`,
            }}
          />
        </div>
        <span className="text-[11px] text-stone-500">
          {finished}/{job.steps.length} steps
        </span>
      </div>

      {job.error && (
        <p className="mt-3 rounded-lg bg-rose-50 px-3 py-2 text-xs text-rose-700">
          {job.error}
        </p>
      )}

      <div className="mt-4 h-72 space-y-2 overflow-y-auto pr-1">
        {job.steps.map((step) => (
          <StepRow
            key={step.index}
            step={step}
            model={job.model}
            open={openSteps.includes(step.index)}
            onToggle={() => toggle(step.index)}
          />
        ))}
      </div>

      {job.assets.length > 0 && (
        <div className="mt-4 space-y-3">
          <div className="grid gap-3 sm:grid-cols-2">
            {job.assets
              .filter((asset) => asset.kind === "image")
              .map((asset) => (
                <AssetPreview
                  key={`preview-${asset.id}`}
                  token={token}
                  id={asset.id}
                  kind={asset.kind}
                />
              ))}
          </div>
          <div className="flex flex-wrap gap-2">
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
        </div>
      )}
    </section>
  );
}
