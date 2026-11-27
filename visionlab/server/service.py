"""Job orchestration. Job state lives in Postgres, not in process memory."""

from __future__ import annotations

import json
import uuid
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

from sqlalchemy.orm import Session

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
        try:
            from ..pipelines.chains import run_chain

            context = run_chain(
                job.chain, job.goal, reference=job.reference_path,
                out_dir=str(SETTINGS.data_dir), model=job.model,
            )
            state_path = Path(SETTINGS.data_dir) / f"{job.chain}_state.json"
            state = json.loads(state_path.read_text(encoding="utf-8"))
            recipes = CHAINS[job.chain]
            for key, result in state["completed"].items():
                index = int(key)
                step_type = recipes[index]["type"] if index < len(recipes) else "unknown"
                session.add(JobStep(
                    job_id=job.id, index=index, type=step_type, status="done",
                    output_path=result.get("image") or result.get("video") or result.get("reference"),
                    scores=result.get("report", {}).get("scores"),
                ))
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
            add_case(session, f"{job.goal} :: {context}", verified=True)
            job.status = "done"
            session.add(Audit(action="job.done", detail={"job_id": job.id}))
        except Exception as exc:
            job.status = "failed"
            job.error = str(exc)[:500]
            logger.exception("Job %s failed", job_id)
            session.add(Audit(action="job.failed", detail={"job_id": job.id, "error": job.error}))
        session.commit()


def recover_stale_jobs() -> None:
    """Mark jobs left running by a previous process as failed."""
    with SESSION_FACTORY() as session:
        for job in session.query(Job).filter(Job.status.in_(["queued", "running"])):
            job.status = "failed"
            job.error = "Interrupted by worker restart"
        session.commit()
