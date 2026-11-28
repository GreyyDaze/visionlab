"""Remotion rendering: turn a generated still into a designed Reel."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

from .config import SETTINGS
from .errors import ValidationError
from .logging_config import logger
from .security import (
    run_command,
    sanitize_text,
    validate_media_path,
    validate_output_path,
)


def render_reel(image: str | Path, out: str | Path, *, title: str,
                subtitle: str, accent: str = "#0d9488") -> Path:
    """Render a 1080x1920 Reel from one still using the Remotion project."""
    source = validate_media_path(image, images_only=True)
    target = validate_output_path(out)
    project = Path(__file__).resolve().parents[2] / "render"
    public = project / "public"
    if not (project / "package.json").exists():
        raise ValidationError(f"Remotion project missing: {project}")
    if not (project / "node_modules").exists():
        raise ValidationError("Run `npm install` inside the render/ directory first")

    public.mkdir(parents=True, exist_ok=True)
    still = public / "product.png"
    shutil.copyfile(source, still)

    props = {
        "image": "product.png",
        "title": sanitize_text(title, 80),
        "subtitle": sanitize_text(subtitle, 120),
        "accent": accent,
    }
    props_path = public / "props.json"
    props_path.write_text(json.dumps(props), encoding="utf-8")

    run_command(
        [
            "npm", "run", "render", "--", "ProductReel",
            f"--props={props_path}",
            f"--out={target}",
        ],
        timeout=SETTINGS.git_timeout_s,
        cwd=project,
    )
    logger.info("Rendered Reel to %s", target)
    return target
