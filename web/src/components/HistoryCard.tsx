import { History, Trash2 } from "lucide-react";
import type { Job } from "../types";

export default function HistoryCard({
  jobs,
  onDelete,
}: {
  jobs: Job[];
  onDelete: (id: string) => void;
}) {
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
        {jobs.map((job) => (
          <div key={job.id} className="flex items-center justify-between gap-4 py-3">
            <div className="min-w-0">
              <p className="truncate text-sm font-medium text-stone-800">
                {job.goal}
              </p>
              <div className="mt-1 flex flex-wrap items-center gap-1.5">
                <span className="rounded-full bg-teal-50 px-2 py-0.5 text-[10px] font-medium text-teal-800">
                  {job.chain}
                </span>
                <span className="rounded-full bg-stone-100 px-2 py-0.5 text-[10px] font-medium text-stone-700">
                  {job.model}
                </span>
                <span className="font-mono text-[10px] text-stone-400">
                  {job.id.slice(0, 10)}
                </span>
              </div>
            </div>
            <div className="flex shrink-0 items-center gap-2">
              <span className="rounded-full bg-stone-100 px-2.5 py-1 text-[11px] font-medium capitalize text-stone-600">
                {job.status}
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
        ))}
      </div>
    </section>
  );
}
