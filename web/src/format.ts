import type { Job, JobStep } from "./types";

export function duration(ms: number): string {
  const total = Math.max(0, Math.floor(ms / 1000));
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const seconds = total % 60;
  if (hours) return `${hours}h ${minutes}m`;
  if (minutes) return `${minutes}m ${seconds}s`;
  return `${seconds}s`;
}

export function stepDuration(step: JobStep, now: number): string | null {
  if (!step.started_at) return null;
  const start = new Date(step.started_at).getTime();
  const end = step.finished_at ? new Date(step.finished_at).getTime() : now;
  return duration(end - start);
}

export function jobDuration(job: Job, now: number): string | null {
  const start = job.started_at || job.created_at;
  if (!start) return null;
  const started = new Date(start).getTime();
  const end = job.finished_at ? new Date(job.finished_at).getTime() : now;
  return duration(end - started);
}
