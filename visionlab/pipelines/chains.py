"""Composable, resumable recipes built from existing pipelines."""

from __future__ import annotations

import json
import tempfile
from pathlib import Path
from typing import Any, Callable

from ..core.config import model_spec
from ..core.errors import ValidationError
from ..core.generator import generate_animation, generate_cogvideo, load_generator
from ..core.logging_config import logger
from ..core.media import concat_clips, encode_frames, make_clip
from ..core.prompts import compact_prompt
from ..core.security import atomic_write_bytes, validate_output_path
from .discover import discover
from .enhance import enhance
from .evolve import evolve, learn_concept

STEP_INFO = {
    "generate": {
        "title": "Creating images",
        "description": "Making several options from your goal, then scoring them to find the best one.",
    },
    "discover": {
        "title": "Finding a reference",
        "description": "Searching online videos and picking the most useful visual reference.",
    },
    "learn": {
        "title": "Learning from the reference",
        "description": "Reading the style, colors, lighting and motion from your reference.",
    },
    "remix": {
        "title": "Creating from the concept",
        "description": "Generating a new image that follows what was learned.",
    },
    "enhance": {
        "title": "Polishing the image",
        "description": "Improving the chosen image while keeping its original composition.",
    },
    "video": {
        "title": "Making the video",
        "description": "Adding camera movement and rendering a vertical Reel.",
    },
    "animate": {
        "title": "Animating the subject",
        "description": "Making the product itself move with AnimateDiff.",
    },
}

CHAIN_DESCRIPTIONS = {
    "image-only": {
        "label": "Image only", "output": "image",
        "description": "Generate several images and keep the best one. No video.",
        "best_for": "When you just need a polished still image.",
    },
    "image-polish": {
        "label": "Image + polish", "output": "image",
        "description": "Generate an image, then enhance that exact image. No video.",
        "best_for": "When the first image is good but needs detail cleanup.",
    },
    "simple-reel": {
        "label": "Simple Reel", "output": "video",
        "description": "Generate an image, then make a moving clip with camera motion.",
        "best_for": "One product image turned into a quick social clip.",
    },
    "concept-copy": {
        "label": "Concept Copy", "output": "video",
        "description": "Learn from a reference video and remix the concept.",
        "best_for": "When you want to mimic a reference video's look.",
    },
    "quality-polish": {
        "label": "Quality Polish", "output": "video",
        "description": "Generate a still, enhance that exact image, then make a Reel.",
        "best_for": "Highest-quality still before making the video.",
    },
    "best-concept": {
        "label": "Best Concept", "output": "video",
        "description": "Find a reference online, learn, generate, polish, and animate.",
        "best_for": "When you want online inspiration remixed into a video.",
    },
    "motion-reel": {
        "label": "Motion Reel", "output": "video",
        "description": "Generate an image, then animate the subject with AnimateDiff.",
        "best_for": "When the product itself must move.",
    },
}

CHAINS = {
    "image-only": [{"type": "generate"}],
    "image-polish": [{"type": "generate"}, {"type": "enhance"}],
    "simple-reel": [{"type": "generate"}, {"type": "video"}],
    "concept-copy": [{"type": "learn"}, {"type": "remix"}, {"type": "video"}],
    "quality-polish": [{"type": "generate"}, {"type": "enhance"}, {"type": "video"}],
    "best-concept": [
        {"type": "discover"}, {"type": "learn"}, {"type": "remix"},
        {"type": "enhance"}, {"type": "video"},
    ],
    "motion-reel": [{"type": "generate"}, {"type": "animate"}],
}


def _state_path(out_dir: Path, name: str) -> Path:
    return out_dir / f"{name}_state.json"


def _load_state(path: Path, goal: str) -> dict[str, Any]:
    if path.exists():
        state = json.loads(path.read_text(encoding="utf-8"))
        if state.get("goal") == goal:
            return state
    return {"goal": goal, "completed": {}}


def _save_state(path: Path, state: dict[str, Any]) -> None:
    atomic_write_bytes(path, json.dumps(state, indent=2).encode("utf-8"))


def _animate(prompt: str, out: Path, *, model: str, frames: int, steps: int,
             size: int, fps: int, seed: int) -> Path:
    loader = model_spec(model)["loader"]
    pipe, device = load_generator(loader)
    if loader == "cogvideo":
        images = generate_cogvideo(
            pipe, device, prompt, frames=frames, steps=steps, seed=seed
        )
    else:
        images = generate_animation(
            pipe, device, prompt, "blurry, low quality, distorted, watermark",
            frames=frames, steps=steps, seed=seed, size=size,
        )
    with tempfile.TemporaryDirectory() as tmp:
        paths = []
        for index, image in enumerate(images):
            path = Path(tmp) / f"frame_{index:04d}.png"
            image.save(path)
            paths.append(path)
        encode_frames(paths, out, fps)
    return out


def run_chain(name: str, goal: str, *, reference: str | None = None,
              out_dir: str | Path = "data", model: str = "pixart",
              size: int = 768, steps: int | None = None,
              candidates: int = 2, rounds: int = 1,
              strength: float = 0.3, motion: str = "zoom-in",
              on_step: Callable[[int, str, str, dict[str, Any] | None], None] | None = None,
              on_candidate: Callable[[int, int, int, int], None] | None = None,
              ) -> dict[str, Any]:
    """Run a named chain, skipping steps already recorded in its state file."""
    if name not in CHAINS:
        raise ValidationError(f"Unknown chain: {name}")
    spec = model_spec(model)
    directory = Path(out_dir)
    directory.mkdir(parents=True, exist_ok=True)
    state_file = _state_path(directory, name)
    state = _load_state(state_file, goal)
    context: dict[str, Any] = {"goal": goal, "reference": reference}
    context.update(state["completed"].get(str(len(state["completed"]) - 1), {}))

    for index, step in enumerate(CHAINS[name]):
        key = str(index)
        step_type = step["type"]
        if key in state["completed"]:
            context.update(state["completed"][key])
            logger.info("Skipping completed step %d (%s)", index, step_type)
            if on_step:
                on_step(index, step_type, "done", state["completed"][key])
            continue
        if on_step:
            on_step(index, step_type, "running", None)
        out = directory / f"{name}_{index}_{step_type}"
        result: dict[str, Any] = {}
        seed = 1000 + index

        if step_type == "generate":
            report = evolve(
                goal, context.get("reference"), out.with_suffix(".png"),
                generator_kind=spec["loader"], size=size,
                steps=steps or spec["steps"], candidates=candidates,
                rounds=rounds, seed=seed, on_candidate=on_candidate,
            )
            result = {"image": str(out.with_suffix(".png")), "report": report}
        elif step_type == "discover":
            reference_path = out.with_suffix(".reference.png")
            discover(goal, reference_path, goal=goal, limit=6)
            result = {"reference": str(reference_path)}
        elif step_type == "learn":
            source = context.get("reference")
            if not source:
                raise ValidationError("learn step requires a reference video")
            brief = learn_concept(source, out.with_suffix(".keyframe.png"))
            result = {"concept": brief["PROMPT"], "reference": brief["keyframe"]}
        elif step_type == "remix":
            prompt = context.get("concept") or goal
            report = evolve(
                prompt, context.get("reference"), out.with_suffix(".png"),
                generator_kind=spec["loader"], size=size,
                steps=steps or spec["steps"], candidates=candidates,
                rounds=rounds, seed=seed, on_candidate=on_candidate,
            )
            result = {"image": str(out.with_suffix(".png")), "report": report}
        elif step_type == "enhance":
            image = context.get("image")
            if not image:
                raise ValidationError("enhance step requires an image")
            result = {
                "image": str(enhance(
                    image, goal, out.with_suffix(".png"),
                    strength=strength, steps=steps or 6, seed=seed,
                ))
            }
        elif step_type == "video":
            image = context.get("image")
            if not image:
                raise ValidationError("video step requires an image")
            result = {"video": str(make_clip(
                image, out.with_suffix(".mp4"), duration=4,
                fps=30, size=(1080, 1920), zoom=0.10,
                motion=motion, smooth=False,
            ))}
        elif step_type == "animate":
            result = {"video": str(_animate(
                compact_prompt(goal), out.with_suffix(".mp4"), model=model,
                frames=16, steps=steps or 20,
                size=min(size, 512), fps=8, seed=seed,
            ))}
        else:
            raise ValidationError(f"Unknown chain step: {step_type}")

        context.update(result)
        state["completed"][key] = result
        _save_state(state_file, state)
        if on_step:
            on_step(index, step_type, "done", result)

    return context
