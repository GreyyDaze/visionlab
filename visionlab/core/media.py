"""ffmpeg-backed media operations with validation, timeouts and typed errors."""

from __future__ import annotations

import io
import tempfile
from pathlib import Path

from PIL import Image

from .errors import ValidationError
from .logging_config import logger
from .security import (
    atomic_write_bytes,
    run_command,
    validate_media_path,
    validate_output_path,
)


def atomic_save_image(image: Image.Image, path: str | Path) -> Path:
    target = validate_output_path(path)
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    atomic_write_bytes(target, buffer.getvalue())
    return target


def extract_frames(video: str | Path, fps: float, max_frames: int,
                   out_dir: str | Path) -> list[Path]:
    source = validate_media_path(video)
    if fps <= 0 or max_frames <= 0:
        raise ValidationError("fps and max_frames must be positive")
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    pattern = str(directory / "frame_%04d.jpg")
    run_command([
        "ffmpeg", "-hide_banner", "-loglevel", "error", "-i", str(source),
        "-vf", f"fps={fps}", "-frames:v", str(max_frames), pattern,
    ])
    frames = sorted(directory.glob("frame_*.jpg"))
    logger.info("Extracted %d frames from %s", len(frames), source.name)
    return frames


def _zoompan_filter(motion: str, total_frames: int, zoom: float,
                    fps: int, size: tuple[int, int]) -> str:
    width, height = size
    step = zoom / total_frames
    progress = f"min(on/{total_frames},1)"
    center_x, center_y = "iw/2-(iw/zoom/2)", "ih/2-(ih/zoom/2)"
    if motion == "zoom-in":
        z, x, y = f"min(1+on*{step:.6f},1+{zoom})", center_x, center_y
    elif motion == "zoom-out":
        z, x, y = f"max(1+{zoom}-on*{step:.6f},1)", center_x, center_y
    elif motion in ("pan-left", "pan-right", "tilt-up", "tilt-down"):
        z = f"1+{zoom}"
        if motion == "pan-right":
            x, y = f"(iw-iw/zoom)*{progress}", center_y
        elif motion == "pan-left":
            x, y = f"(iw-iw/zoom)*(1-{progress})", center_y
        elif motion == "tilt-down":
            x, y = center_x, f"(ih-ih/zoom)*{progress}"
        else:
            x, y = center_x, f"(ih-ih/zoom)*(1-{progress})"
    else:
        raise ValidationError(f"Unknown motion type: {motion}")
    return (
        f"zoompan=z='{z}':d=1:x='{x}':y='{y}':s={width}x{height}:fps={fps}"
    )


def make_clip(image: str | Path, out: str | Path, *, duration: float, fps: int,
              size: tuple[int, int], zoom: float, motion: str,
              smooth: bool = False) -> Path:
    source = validate_media_path(image, images_only=True)
    target = validate_output_path(out)
    width, height = size
    scale = (
        f"scale={2 * width}:{2 * height}:force_original_aspect_ratio=increase,"
        f"crop={2 * width}:{2 * height}"
    )
    total_frames = max(1, int(duration * fps))
    filters = [scale, _zoompan_filter(motion, total_frames, zoom, fps, size)]
    output_fps = fps
    if smooth:
        filters.append(
            "minterpolate=fps=60:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1"
        )
        output_fps = 60
    filters.append("format=yuv420p")
    run_command([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-loop", "1", "-framerate", str(fps), "-t", str(duration), "-i", str(source),
        "-vf", ",".join(filters), "-c:v", "libx264", "-r", str(output_fps),
        "-pix_fmt", "yuv420p", str(target),
    ])
    return target


def concat_clips(clips: list[Path], out: str | Path) -> Path:
    if not clips:
        raise ValidationError("No clips to concatenate")
    target = validate_output_path(out)
    with tempfile.NamedTemporaryFile("w", suffix=".txt", delete=False) as handle:
        for clip in clips:
            handle.write(f"file '{clip}'\n")
        listing = Path(handle.name)
    try:
        run_command([
            "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
            "-f", "concat", "-safe", "0", "-i", str(listing),
            "-c", "copy", str(target),
        ])
    finally:
        listing.unlink(missing_ok=True)
    return target


def encode_frames(frames: list[Path], out: str | Path, fps: int) -> Path:
    if not frames:
        raise ValidationError("No frames to encode")
    target = validate_output_path(out)
    run_command([
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-framerate", str(fps), "-i", str(frames[0].parent / "frame_%04d.png"),
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
        str(target),
    ])
    return target
