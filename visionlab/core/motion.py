"""Pure motion/clarity analysis. No I/O side effects beyond reading images."""

from __future__ import annotations

from pathlib import Path

import numpy as np
from PIL import Image


def clarity_score(path: str | Path) -> float:
    """Normalized Laplacian variance: higher means sharper."""
    gray = np.asarray(Image.open(path).convert("L").resize((256, 256)), dtype=np.float32)
    laplacian = (
        gray[:-2, 1:-1]
        + gray[2:, 1:-1]
        + gray[1:-1, :-2]
        + gray[1:-1, 2:]
        - 4 * gray[1:-1, 1:-1]
    )
    return min(1.0, float(laplacian.var()) / 1000.0)


def build_motion_timeline(paths: list[Path], threshold: int = 15) -> list[str]:
    """Describe frame-to-frame change using downsampled grayscale differences."""
    timeline: list[str] = []
    previous: np.ndarray | None = None
    for index, path in enumerate(paths):
        current = np.asarray(
            Image.open(path).convert("L").resize((64, 64)), dtype=np.int16
        )
        if previous is not None:
            changed = np.abs(current - previous) > threshold
            fraction = float(changed.mean())
            if fraction > 0.01:
                ys, xs = np.nonzero(changed)
                horizontal = "right" if xs.mean() > 32 else "left"
                vertical = "lower" if ys.mean() > 32 else "upper"
                timeline.append(
                    f"frame {index}: {fraction:.0%} of pixels changed, "
                    f"mostly in the {vertical}-{horizontal} area"
                )
            else:
                timeline.append(f"frame {index}: scene nearly unchanged")
        previous = current
    return timeline


def make_contact_sheet(paths: list[Path], columns: int = 3, cell: int = 256) -> Image.Image:
    rows = (len(paths) + columns - 1) // columns
    sheet = Image.new("RGB", (columns * cell, rows * cell), "white")
    for index, path in enumerate(paths):
        image = Image.open(path).convert("RGB")
        image.thumbnail((cell, cell))
        x = (index % columns) * cell + (cell - image.width) // 2
        y = (index // columns) * cell + (cell - image.height) // 2
        sheet.paste(image, (x, y))
    return sheet
