"""Build identity so a worker can report which commit it actually pulled."""

from __future__ import annotations

import subprocess
from pathlib import Path

VERSION = "0.1.0"


def get_commit() -> str:
    """Return the short git commit of the running checkout, or 'unknown'."""
    repo = Path(__file__).resolve().parents[1]
    try:
        result = subprocess.run(
            ["git", "rev-parse", "--short", "HEAD"],
            cwd=repo, capture_output=True, text=True, timeout=5, check=True,
        )
        return result.stdout.strip() or "unknown"
    except (OSError, subprocess.SubprocessError):
        return "unknown"


def version_info() -> dict[str, str]:
    return {"version": VERSION, "commit": get_commit()}
