"""Environment-driven platform settings. No credentials are stored in code."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


def _env(name: str, default: str = "") -> str:
    """Read an env value, tolerating quotes copied from a .env file."""
    return os.getenv(name, default).strip().strip('"').strip("'")


@dataclass(frozen=True)
class PlatformSettings:
    database_url: str = _env("DATABASE_URL", "sqlite:///./data/visionlab.db")
    supabase_url: str = _env("SUPABASE_URL")
    supabase_key: str = _env("SUPABASE_KEY")
    storage_bucket: str = _env("SUPABASE_BUCKET", "visionlab")
    dashboard_token: str = _env("DASHBOARD_TOKEN")
    max_upload_mb: int = int(os.getenv("VISIONLAB_MAX_UPLOAD_MB", "50"))
    job_workers: int = int(os.getenv("VISIONLAB_JOB_WORKERS", "2"))
    data_dir: Path = Path(os.getenv("VISIONLAB_DATA_DIR", "data"))


SETTINGS = PlatformSettings()
