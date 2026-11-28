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
from ..pipelines.chains import CHAINS
from ..core.security import sanitize_text, validate_media_path
from . import storage
from .db import Asset, Audit, Job, JobStep, SESSION_FACTORY
from .rag import add_case
from .settings import SETTINGS

EXECUTOR = ThreadPoolExecutor(max_workers=SETTINGS.job_workers, thread_name_prefix="visionlab-job")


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
        session.commit()
        current_step = {"index": 0, "type": "unknown"}

        def on_step(index, step_type, status, result):
            current_step.update(index=index, type=step_type)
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
                    key_name = f"{job.id}/{path.name}"
                    storage_key = None
                    if storage.configured():
                        storage_key = storage.upload_file(path, key_name)
                    session.add(Asset(
                        job_id=job.id, kind=name, path=str(path.resolve()),
                        storage_key=storage_key, size=path.stat().st_size,
                    ))
                session.commit()

        def on_candidate(round_no, candidate_no):
            job.updated_at = datetime.now(timezone.utc)
            session.commit()
            logger.info(
                "Job %s: round %d candidate %d scored", job.id[:8], round_no, candidate_no
            )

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
            session.add(Audit(action="job.done", detail={"job_id": job.id}))
        except Exception as exc:
            job.status = "failed"
            job.error = str(exc)[:500]
            on_step(
                current_step["index"], current_step["type"], "failed", None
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
        session.commit()
