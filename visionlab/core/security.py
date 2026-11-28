"""Validation, sanitization, and safe process/network boundaries."""

from __future__ import annotations

import os
import re
import subprocess
import tempfile
import time
from pathlib import Path
from typing import Callable, TypeVar
from urllib.parse import urlparse

from .config import SETTINGS
from .errors import MediaError, SecurityError, ValidationError, VisionLabError
from .logging_config import logger

MEDIA_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp", ".mp4", ".mov", ".avi", ".webm"}
IMAGE_SUFFIXES = {".png", ".jpg", ".jpeg", ".webp"}
ALLOWED_THUMBNAIL_HOSTS = {"i.ytimg.com"}
_CONTROL_CHARS = re.compile(r"[\x00-\x08\x0b\x0c\x0e-\x1f\x7f]")


def sanitize_text(text: str, max_chars: int | None = None) -> str:
    """Strip control characters and cap length. External text is data, never code."""
    cleaned = _CONTROL_CHARS.sub(" ", text)
    cleaned = re.sub(r"\s+", " ", cleaned).strip()
    limit = max_chars or SETTINGS.max_prompt_chars
    if len(cleaned) > limit:
        logger.warning("Truncating external text from %d to %d chars", len(cleaned), limit)
        cleaned = cleaned[:limit].rstrip()
    return cleaned


def validate_media_path(path: str | Path, *, images_only: bool = False) -> Path:
    resolved = Path(path).expanduser().resolve()
    if not resolved.exists():
        raise ValidationError(f"File does not exist: {resolved}")
    allowed = IMAGE_SUFFIXES if images_only else MEDIA_SUFFIXES
    if resolved.suffix.lower() not in allowed:
        raise ValidationError(f"Unsupported media type: {resolved.suffix}")
    return resolved


def validate_directory(path: str | Path) -> Path:
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_dir():
        raise ValidationError(f"Not a directory: {resolved}")
    return resolved


def validate_file(path: str | Path, allowed_suffixes: set[str]) -> Path:
    resolved = Path(path).expanduser().resolve()
    if not resolved.is_file():
        raise ValidationError(f"Not a file: {resolved}")
    if resolved.suffix.lower() not in allowed_suffixes:
        raise ValidationError(f"Unsupported file type: {resolved.suffix}")
    return resolved


def validate_output_path(path: str | Path) -> Path:
    resolved = Path(path).expanduser().resolve()
    if resolved.exists() and not resolved.is_file():
        raise ValidationError(f"Output path is a directory: {resolved}")
    resolved.parent.mkdir(parents=True, exist_ok=True)
    return resolved


def assert_allowed_url(url: str, allowed_hosts: set[str]) -> str:
    parsed = urlparse(url)
    if parsed.scheme != "https" or parsed.hostname not in allowed_hosts:
        raise SecurityError(f"Blocked URL: {url}")
    if ".." in parsed.path or "@" in parsed.netloc:
        raise SecurityError(f"Blocked suspicious URL: {url}")
    return url


def thumbnail_url(video_id: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9_-]{11}", video_id):
        raise ValidationError(f"Invalid video id: {video_id!r}")
    return assert_allowed_url(
        f"https://i.ytimg.com/vi/{video_id}/hqdefault.jpg", ALLOWED_THUMBNAIL_HOSTS
    )


T = TypeVar("T")


def retry_call(fn: Callable[[], T], *, attempts: int = 3, base_delay: float = 0.5,
               exceptions: tuple[type[Exception], ...] = (Exception,)) -> T:
    """Retry a transient operation with exponential backoff."""
    for attempt in range(1, attempts + 1):
        try:
            return fn()
        except exceptions as exc:
            if attempt == attempts:
                raise
            delay = base_delay * (2 ** (attempt - 1))
            logger.warning("Retry %d/%d after %.1fs: %s", attempt, attempts, delay, exc)
            time.sleep(delay)
    raise AssertionError("unreachable")


def run_command(command: list[str], *, timeout: int | None = None,
                error_type: type[VisionLabError] | None = None,
                cwd: Path | None = None) -> None:
    """Run a command without a shell, with a timeout and typed errors."""
    if not command or any(not isinstance(part, str) for part in command):
        raise SecurityError("Command must be a non-empty list of strings")
    logger.debug("Running: %s", " ".join(command))
    try:
        subprocess.run(
            command,
            check=True,
            shell=False,
            timeout=timeout or SETTINGS.ffmpeg_timeout_s,
            cwd=str(cwd) if cwd else None,
            capture_output=True,
            text=True,
        )
    except subprocess.TimeoutExpired as exc:
        raise (error_type or MediaError)(f"Command timed out: {command[0]}") from exc
    except subprocess.CalledProcessError as exc:
        raise (error_type or MediaError)(
            f"Command failed ({command[0]}, exit {exc.returncode}): "
            f"{exc.stderr.strip()[:400]}"
        ) from exc


def atomic_write_bytes(path: Path, data: bytes) -> None:
    """Write bytes via a temp file in the same directory, then rename."""
    target = validate_output_path(path)
    with tempfile.NamedTemporaryFile(dir=target.parent, delete=False) as handle:
        temp_path = Path(handle.name)
        handle.write(data)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temp_path, target)
