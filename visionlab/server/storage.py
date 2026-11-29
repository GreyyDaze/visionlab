"""Supabase Storage wrapper with lazy client creation."""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from ..core.errors import StorageError
from .settings import SETTINGS


@lru_cache(maxsize=1)
def _client():
    if not SETTINGS.supabase_url or not SETTINGS.supabase_key:
        raise StorageError("SUPABASE_URL and SUPABASE_KEY must be configured")
    from supabase import create_client
    return create_client(SETTINGS.supabase_url, SETTINGS.supabase_key)


def configured() -> bool:
    return bool(SETTINGS.supabase_url and SETTINGS.supabase_key)


def upload_file(path: Path, key: str) -> str:
    """Upload a local file and return its storage key."""
    try:
        _client().storage.from_(SETTINGS.storage_bucket).upload(
            key,
            str(path),
            {"upsert": "true", "content-type": "application/octet-stream"},
        )
    except Exception as exc:
        raise StorageError(f"Upload failed for {key}: {exc}") from exc
    return key


def delete_file(key: str) -> None:
    """Remove a stored object; callers should tolerate missing objects."""
    try:
        _client().storage.from_(SETTINGS.storage_bucket).remove([key])
    except Exception as exc:
        raise StorageError(f"Delete failed for {key}: {exc}") from exc


def signed_url(key: str, expires: int = 3600) -> str:
    try:
        response = _client().storage.from_(SETTINGS.storage_bucket).create_signed_url(
            key, expires
        )
        return str(response["signedURL"])
    except Exception as exc:
        raise StorageError(f"Signed URL failed for {key}: {exc}") from exc
