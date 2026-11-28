"""Follow job progress from the database and print live updates."""

from __future__ import annotations

import time
from typing import Any

from sqlalchemy import select

from ..core.logging_config import logger
from .db import Job, JobStep, SESSION_FACTORY


def follow(interval: int = 3) -> None:
    """Print a line whenever a job or any of its steps changes."""
    seen: dict[str, Any] = {}
    logger.info("Monitoring jobs every %ss. Press Ctrl+C to stop.", interval)
    try:
        while True:
            with SESSION_FACTORY() as session:
                jobs = session.scalars(
                    select(Job).order_by(Job.created_at.desc()).limit(10)
                ).all()
                for job in jobs:
                    steps = session.scalars(
                        select(JobStep)
                        .where(JobStep.job_id == job.id)
                        .order_by(JobStep.index)
                    ).all()
                    state = (
                        job.status,
                        tuple((step.index, step.status) for step in steps),
                    )
                    if seen.get(job.id) == state:
                        continue
                    seen[job.id] = state
                    print(f"[{job.status}] {job.id[:8]} {job.chain} - {job.goal[:60]}")
                    for step in steps:
                        print(f"   {step.index + 1}. {step.type}: {step.status}")
            time.sleep(interval)
    except KeyboardInterrupt:
        logger.info("Monitor stopped")
