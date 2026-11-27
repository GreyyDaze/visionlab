"""Frame-level video inspection using the small VLM."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path

from ..core.media import extract_frames
from ..core.motion import build_motion_timeline
from ..core.security import sanitize_text, validate_media_path, validate_output_path
from ..core.vlm import ask, load_cached


def watch(video: str | Path, question: str, *, fps: float = 1.0,
          max_frames: int = 20, summary: bool = False,
          out: str | Path | None = None) -> list[dict]:
    source = validate_media_path(video)
    results: list[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        frames = extract_frames(source, fps, max_frames, tmp)
        if not frames:
            raise ValueError("No frames extracted")
        processor, model, device = load_cached()
        question = sanitize_text(question)
        for index, frame in enumerate(frames):
            answer = sanitize_text(
                ask(processor, model, device, frame, question, max_new_tokens=64), 200
            )
            results.append({"timestamp_s": round(index / fps, 1),
                            "frame": frame.name, "answer": answer})
        if summary:
            observations = "\n".join(
                f"{item['timestamp_s']}s: {item['answer']}" for item in results
            )
            summary_question = (
                "Based on these observations sampled from a video:\n"
                f"{observations}\n\nGive a short overall summary."
            )
            results.append({
                "timestamp_s": None,
                "frame": frames[0].name,
                "answer": sanitize_text(
                    ask(processor, model, device, frames[0], summary_question, 200), 400
                ),
            })
    if out:
        target = validate_output_path(out)
        target.write_text(json.dumps(results, indent=2), encoding="utf-8")
    return results


def motion_report(video: str | Path, *, fps: float = 2.0,
                  max_frames: int = 12) -> list[str]:
    source = validate_media_path(video)
    with tempfile.TemporaryDirectory() as tmp:
        frames = extract_frames(source, fps, max_frames, tmp)
        return build_motion_timeline(frames)
