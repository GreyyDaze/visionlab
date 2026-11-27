"""Pixel-level image enhancement with SDXL img2img + LCM-LoRA."""

from __future__ import annotations

from pathlib import Path

from PIL import Image

from ..core.generator import enhance_image, load_img2img
from ..core.logging_config import logger
from ..core.media import atomic_save_image
from ..core.security import sanitize_text, validate_media_path, validate_output_path


def enhance(image: str | Path, goal: str, out: str | Path, *,
            strength: float = 0.3, steps: int = 6,
            seed: int | None = None) -> Path:
    """Polish an existing image while keeping its composition."""
    source = validate_media_path(image, images_only=True)
    target = validate_output_path(out)
    prompt = sanitize_text(goal)
    pipe, device = load_img2img()
    with Image.open(source) as handle:
        original = handle.convert("RGB")
    result = enhance_image(
        pipe, device, original, prompt,
        strength=strength, steps=steps, seed=seed,
    )
    atomic_save_image(result, target)
    logger.info("Enhanced %s -> %s (strength=%s)", source, target, strength)
    return target
