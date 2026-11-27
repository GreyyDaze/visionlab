"""Fetch model weights with git-lfs as an alternative to the Hub client."""

from __future__ import annotations

from pathlib import Path

from ..core.config import LOCAL_MODEL_REPOS, SETTINGS
from ..core.errors import NetworkError, ValidationError
from ..core.logging_config import logger
from ..core.security import run_command


def fetch_models(names: list[str], *, model_dir: Path | None = None) -> list[Path]:
    """Clone the requested model repositories into the local model directory."""
    unknown = [name for name in names if name not in LOCAL_MODEL_REPOS]
    if unknown:
        raise ValidationError(f"Unknown model names: {', '.join(unknown)}")

    directory = model_dir or SETTINGS.model_dir
    directory.mkdir(parents=True, exist_ok=True)
    run_command(["git", "lfs", "version"], error_type=NetworkError)

    fetched: list[Path] = []
    for name in names:
        target = directory / name
        if target.exists():
            logger.info("Model already present: %s", target)
            continue
        repo = LOCAL_MODEL_REPOS[name]
        logger.info("Cloning %s into %s", repo, target)
        run_command(
            ["git", "clone", f"https://huggingface.co/{repo}", str(target)],
            timeout=SETTINGS.git_timeout_s,
            error_type=NetworkError,
        )
        fetched.append(target)
    return fetched
