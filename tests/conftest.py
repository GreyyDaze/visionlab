"""Shared test helpers. No test may redefine these."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


def make_image(path: Path, color: str = "white", size: tuple[int, int] = (64, 64)) -> Path:
    Image.new("RGB", size, color).save(path)
    return path


def make_noise_image(path: Path, size: tuple[int, int] = (256, 256), seed: int = 0) -> Path:
    array = np.random.default_rng(seed).integers(0, 255, size, dtype=np.uint8)
    Image.fromarray(array).save(path)
    return path
