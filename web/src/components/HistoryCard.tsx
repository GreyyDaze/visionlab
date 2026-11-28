import { ArrowUpRight, History } from "lucide-react";
import type { Job } from "../types";

export default function HistoryCard({ jobs }: { jobs: Job[] }) {
  return (
    <section className="card p-5 lg:col-span-2">
      <div className="flex items-center justify-between">
        <div className="flex items-center gap-2">
          <div className="grid h-8 w-8 place-items-center rounded-lg bg-teal-50 text-teal-700">
            <History size={17} />
          </div>
          <div>
            <h2 className="text-base font-semibold tracking-tight">Recent work</h2>
            <p className="text-xs text-stone-500">Your last generated jobs</p>
          </div>
        </div>
        <button className="btn-soft text-xs">
          View all <ArrowUpRight size={14} />
        </button>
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
              <p className="mt-0.5 font-mono text-[11px] text-stone-400">
                {job.id.slice(0, 10)} · {job.chain}
              </p>
            </div>
            <span className="shrink-0 rounded-full bg-stone-100 px-2.5 py-1 text-[11px] font-medium capitalize text-stone-600">
              {job.status}
            </span>
          </div>
        ))}
      </div>
    </section>
  );
}
