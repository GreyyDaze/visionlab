"""Environment-driven platform settings. No credentials are stored in code."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class PlatformSettings:
    database_url: str = os.getenv("DATABASE_URL", "sqlite:///./data/visionlab.db")
    supabase_url: str = os.getenv("SUPABASE_URL", "")
    supabase_key: str = os.getenv("SUPABASE_KEY", "")
    storage_bucket: str = os.getenv("SUPABASE_BUCKET", "visionlab")
    dashboard_token: str = os.getenv("DASHBOARD_TOKEN", "")
    max_upload_mb: int = int(os.getenv("VISIONLAB_MAX_UPLOAD_MB", "50"))
    job_workers: int = int(os.getenv("VISIONLAB_JOB_WORKERS", "2"))
    data_dir: Path = Path(os.getenv("VISIONLAB_DATA_DIR", "data"))


SETTINGS = PlatformSettings()
