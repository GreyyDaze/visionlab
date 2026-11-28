"""FastAPI dashboard backend. All actions are fixed and authenticated."""

from __future__ import annotations

import hmac
from pathlib import Path
from typing import Iterator

from fastapi import Depends, FastAPI, File, Header, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse, RedirectResponse
from pydantic import BaseModel
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..core.config import MODEL_REGISTRY
from ..core.errors import ValidationError
from ..core.security import sanitize_text
from ..pipelines.chains import CHAIN_DESCRIPTIONS, STEP_INFO
from .db import Asset, Job, JobStep, get_session, init_db
from .rag import add_case, guard_negative, search
from .service import create_job, recover_stale_jobs, submit_job
from .settings import SETTINGS
from . import storage

app = FastAPI(title="visionlab dashboard", version="0.1.0")

# The frontend runs on localhost while the API runs behind a tunnel.
# Token auth protects the endpoints, so permissive CORS is acceptable here.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.on_event("startup")
def startup() -> None:
    init_db()
    recover_stale_jobs()


def require_token(authorization: str | None = Header(default=None)) -> None:
    expected = SETTINGS.dashboard_token
    if not expected:
        raise HTTPException(503, "DASHBOARD_TOKEN is not configured")
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if not hmac.compare_digest(supplied, expected):
        raise HTTPException(401, "Invalid token")


class JobRequest(BaseModel):
    goal: str
    chain: str
    model: str = "pixart"
    reference_path: str | None = None


class CaseRequest(BaseModel):
    content: str
    verified: bool = False
    negative: bool = False


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.get("/version")
def version() -> dict:
    from ..version import version_info
    return version_info()


@app.get("/models", dependencies=[Depends(require_token)])
def list_models() -> list[dict]:
    return [{"name": name, **spec} for name, spec in MODEL_REGISTRY.items()]


@app.get("/steps", dependencies=[Depends(require_token)])
def list_steps() -> list[dict]:
    return [
        {"type": kind, **info}
        for kind, info in STEP_INFO.items()
    ]


@app.get("/chains", dependencies=[Depends(require_token)])
def list_chains() -> list[dict]:
    return [
        {"name": name, **info}
        for name, info in CHAIN_DESCRIPTIONS.items()
    ]


@app.post("/jobs", dependencies=[Depends(require_token)])
def post_job(request: JobRequest, session: Session = Depends(get_session)) -> dict:
    blocked = guard_negative(session, request.goal)
    if blocked:
        raise HTTPException(409, f"Blocked by negative memory: {blocked[0][:120]}")
    try:
        job = create_job(session, request.goal, request.chain, request.model,
                         request.reference_path)
    except ValidationError as exc:
        raise HTTPException(400, str(exc)) from exc
    submit_job(job.id)
    return {"id": job.id, "status": job.status}


def _serialize_job(session: Session, job: Job) -> dict:
    steps = session.scalars(
        select(JobStep).where(JobStep.job_id == job.id).order_by(JobStep.index)
    ).all()
    assets = session.scalars(select(Asset).where(Asset.job_id == job.id)).all()
    return {
        "id": job.id,
        "goal": job.goal,
        "chain": job.chain,
        "model": job.model,
        "status": job.status,
        "error": job.error,
        "steps": [
            {
                "index": step.index,
                "type": step.type,
                "status": step.status,
                "title": STEP_INFO.get(step.type, {}).get("title", step.type),
                "description": STEP_INFO.get(step.type, {}).get(
                    "description", "Working on this step."
                ),
                "output_path": step.output_path,
                "scores": step.scores,
            }
            for step in steps
        ],
        "assets": [
            {"id": asset.id, "kind": asset.kind, "size": asset.size}
            for asset in assets
        ],
    }


@app.get("/jobs", dependencies=[Depends(require_token)])
def list_jobs(session: Session = Depends(get_session)) -> list[dict]:
    recover_stale_jobs()
    jobs = session.scalars(select(Job).order_by(Job.created_at.desc()).limit(100))
    return [_serialize_job(session, job) for job in jobs]


@app.get("/jobs/{job_id}", dependencies=[Depends(require_token)])
def get_job(job_id: str, session: Session = Depends(get_session)) -> dict:
    recover_stale_jobs()
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    return _serialize_job(session, job)


@app.post("/uploads/reference", dependencies=[Depends(require_token)])
async def upload_reference(file: UploadFile = File(...)) -> dict:
    name = Path(file.filename or "reference.bin").name
    allowed = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".webm"}
    if Path(name).suffix.lower() not in allowed:
        raise HTTPException(400, "Unsupported file type")
    payload = await file.read((SETTINGS.max_upload_mb + 1) * 1024 * 1024)
    if len(payload) > SETTINGS.max_upload_mb * 1024 * 1024:
        raise HTTPException(413, "File too large")
    directory = SETTINGS.data_dir / "uploads"
    directory.mkdir(parents=True, exist_ok=True)
    target = directory / name
    target.write_bytes(payload)
    return {"path": str(target)}


@app.delete("/jobs/{job_id}", dependencies=[Depends(require_token)])
def delete_job(job_id: str, session: Session = Depends(get_session)) -> dict:
    job = session.get(Job, job_id)
    if job is None:
        raise HTTPException(404, "Job not found")
    for step in session.scalars(select(JobStep).where(JobStep.job_id == job_id)):
        session.delete(step)
    for asset in session.scalars(select(Asset).where(Asset.job_id == job_id)):
        session.delete(asset)
    session.delete(job)
    session.commit()
    return {"deleted": job_id}


@app.delete("/assets/{asset_id}", dependencies=[Depends(require_token)])
def delete_asset(asset_id: int, session: Session = Depends(get_session)) -> dict:
    asset = session.get(Asset, asset_id)
    if asset is None:
        raise HTTPException(404, "Asset not found")
    session.delete(asset)
    session.commit()
    return {"deleted": asset_id}


@app.get("/assets/{asset_id}/download", dependencies=[Depends(require_token)])
def download_asset(asset_id: int, session: Session = Depends(get_session)):
    asset = session.get(Asset, asset_id)
    if asset is None:
        raise HTTPException(404, "Asset not found")
    if asset.storage_key and storage.configured():
        return RedirectResponse(storage.signed_url(asset.storage_key))
    path = Path(asset.path)
    if not path.exists():
        raise HTTPException(404, "Asset file missing")
    return FileResponse(path, media_type=asset.mime)


@app.post("/rag/cases", dependencies=[Depends(require_token)])
def post_case(request: CaseRequest, session: Session = Depends(get_session)) -> dict:
    case = add_case(
        session, sanitize_text(request.content),
        verified=request.verified, negative=request.negative,
    )
    return {"id": case.id}


@app.get("/rag/search", dependencies=[Depends(require_token)])
def search_cases(q: str, session: Session = Depends(get_session)) -> list[dict]:
    if SETTINGS.database_url.startswith("sqlite"):
        raise HTTPException(501, "RAG search requires Postgres with pgvector")
    return search(session, sanitize_text(q))
