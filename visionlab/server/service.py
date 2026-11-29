"""Job orchestration. Job state lives in Postgres, not in process memory."""

from __future__ import annotations

import uuid
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path

from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import model_spec
from ..core.logging_config import logger
from ..pipelines.chains import CHAINS, STEP_INFO
from ..core.security import sanitize_text, validate_media_path
from . import storage
from .db import Asset, Audit, Job, JobStep, SESSION_FACTORY
from .rag import add_case
from .settings import SETTINGS

EXECUTOR = ThreadPoolExecutor(max_workers=SETTINGS.job_workers, thread_name_prefix="visionlab-job")

MIME_TYPES = {
    ".png": "image/png",
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".webp": "image/webp",
    ".mp4": "video/mp4",
    ".mov": "video/quicktime",
    ".webm": "video/webm",
}


def _mime_for(path: Path) -> str:
    return MIME_TYPES.get(path.suffix.lower(), "application/octet-stream")


def create_job(session: Session, goal: str, chain: str, model: str,
               reference_path: str | None = None) -> Job:
    if chain not in CHAINS:
        from ..core.errors import ValidationError
        raise ValidationError(f"Unknown chain: {chain}")
    if reference_path:
        validate_media_path(reference_path)
    job = Job(
        id=uuid.uuid4().hex,
        goal=sanitize_text(goal),
        chain=chain,
        model=model,
        reference_path=reference_path,
    )
    session.add(job)
    # Seed every step up front so short chains are visible before, during and
    # after execution — even if they finish between two UI polls.
    for index, step in enumerate(CHAINS[chain]):
        session.add(JobStep(job_id=job.id, index=index, type=step["type"], status="queued"))
    session.add(Audit(action="job.created", detail={"chain": chain, "model": model}))
    session.commit()
    return job


def submit_job(job_id: str) -> None:
    EXECUTOR.submit(_run_job, job_id)


def _run_job(job_id: str) -> None:
    with SESSION_FACTORY() as session:
        job = session.get(Job, job_id)
        if job is None:
            return
        job.status = "running"
        job.started_at = datetime.now(timezone.utc)
        session.commit()
        current_step = {"index": 0, "type": "unknown"}

        def on_step(index, step_type, status, result):
            now = datetime.now(timezone.utc)
            current_step.update(index=index, type=step_type)
            label = STEP_INFO.get(step_type, {}).get("title", step_type)
            job.progress = (
                f"{label}…" if status == "running"
                else f"{label} complete" if status == "done"
                else f"{label} failed" if status == "failed"
                else label
            )
            step = session.scalars(
                select(JobStep).where(
                    JobStep.job_id == job.id, JobStep.index == index
                )
            ).first()
            if step is None:
                step = JobStep(job_id=job.id, index=index, type=step_type, status=status)
                session.add(step)
            step.type = step_type
            step.status = status
            if status == "running" and step.started_at is None:
                step.started_at = now
            if status in ("done", "failed"):
                if step.started_at is None:
                    step.started_at = now
                step.finished_at = now
            if status == "failed":
                step.error = (result or {}).get("error") if isinstance(result, dict) else None
            if result:
                output = (
                    result.get("image") or result.get("video") or result.get("reference")
                )
                step.output_path = output
                step.scores = result.get("report", {}).get("scores")
            session.commit()
            if result and status == "done":
                for name in ("image", "video", "reference"):
                    value = result.get(name)
                    if not value:
                        continue
                    path = Path(value)
                    if not path.exists():
                        continue
                    resolved = str(path.resolve())
                    duplicate = session.scalars(
                        select(Asset).where(
                            Asset.job_id == job.id, Asset.path == resolved
                        )
                    ).first()
                    if duplicate:
                        continue
                    key_name = f"{job.id}/{path.name}"
                    storage_key = None
                    if storage.configured():
                        storage_key = storage.upload_file(path, key_name)
                    session.add(Asset(
                        job_id=job.id, kind=name, path=resolved,
                        storage_key=storage_key, size=path.stat().st_size,
                        mime=_mime_for(path),
                    ))
                session.commit()

        def on_candidate(round_no, candidate_no, total, rounds):
            job.updated_at = datetime.now(timezone.utc)
            job.progress = (
                f"Scoring candidate {candidate_no} of {total} "
                f"(round {round_no} of {rounds})"
            )
            session.commit()
            logger.info("Job %s: %s", job.id[:8], job.progress)

        try:
            from ..pipelines.chains import run_chain

            spec = model_spec(job.model)
            loader = spec["loader"]
            # LCM converges in 8 steps and FLUX-schnell in 4; SD 3.5 uses its
            # registered schedule. Text-heavy models render at full resolution.
            step_count = 8 if loader == "sdxl" else spec["steps"]
            render_size = 768 if loader in ("pixart", "animate", "cogvideo") else 1024
            context = run_chain(
                job.chain, job.goal, reference=job.reference_path,
                out_dir=str(SETTINGS.data_dir), model=job.model,
                size=render_size, steps=step_count,
                candidates=3, rounds=2,
                on_step=on_step, on_candidate=on_candidate,
            )
            add_case(session, f"{job.goal} :: {context}", verified=True)
            job.status = "done"
            job.finished_at = datetime.now(timezone.utc)
            session.add(Audit(action="job.done", detail={"job_id": job.id}))
        except Exception as exc:
            job.status = "failed"
            job.error = str(exc)[:500]
            job.finished_at = datetime.now(timezone.utc)
            on_step(
                current_step["index"], current_step["type"], "failed",
                {"error": job.error},
            )
            logger.exception("Job %s failed", job_id)
            session.add(Audit(action="job.failed", detail={"job_id": job.id, "error": job.error}))
        session.commit()


def recover_stale_jobs() -> None:
    """Mark jobs that stopped updating as failed, leaving live jobs alone."""
    from datetime import datetime, timedelta, timezone

    cutoff = datetime.now(timezone.utc) - timedelta(minutes=30)
    with SESSION_FACTORY() as session:
        jobs = session.scalars(
            select(Job).where(Job.status.in_(["queued", "running"]))
        ).all()
        for job in jobs:
            updated = job.updated_at
            if updated.tzinfo is None:
                updated = updated.replace(tzinfo=timezone.utc)
            if updated < cutoff:
                job.status = "failed"
                job.error = "Interrupted by worker restart"
                job.finished_at = datetime.now(timezone.utc)
                for step in session.scalars(
                    select(JobStep).where(
                        JobStep.job_id == job.id,
                        JobStep.status.in_(["queued", "running"]),
                    )
                ):
                    step.status = "failed"
                    step.error = job.error
                    step.finished_at = job.finished_at
        session.commit()
