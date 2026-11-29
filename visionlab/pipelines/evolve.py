"""Self-improving generation loop. No weights are trained."""

from __future__ import annotations

import json
import random
import tempfile
from pathlib import Path
from typing import Any, Callable

from PIL import Image

from ..core.config import SETTINGS
from ..core.critic import load_critic, score_candidate
from ..core.generator import (
    generate_flux_image,
    generate_image,
    generate_sd35_image,
    generate_sdxl_image,
    generate_turbo_image,
    load_generator,
)
from ..core.logging_config import logger
from ..core.media import atomic_save_image
from ..core.motion import build_motion_timeline, make_contact_sheet
from ..core.prompts import compact_prompt
from ..core.security import sanitize_text, validate_media_path
from ..core.vlm import ask, load_cached

STYLE_HINTS = (
    "rich atmospheric detail, cinematic lighting",
    "intricate textures, dramatic depth",
    "vivid color grading, sharp focus",
    "epic wide composition, fine detail",
    "volumetric light, micro detail",
)


def learn_concept(video: str | Path, out: str | Path, *,
                  fps: float = 2.0, max_frames: int = 12) -> dict:
    """Describe a reference video and save a concept brief + keyframe."""
    from ..core.media import extract_frames

    source = validate_media_path(video)
    with tempfile.TemporaryDirectory() as tmp:
        frames = extract_frames(source, fps, max_frames, tmp)
        if not frames:
            raise ValueError("No frames extracted")
        timeline = build_motion_timeline(frames)
        sheet = make_contact_sheet(frames)
        processor, model, device = load_cached()
        question = (
            "Describe this image in detail. Mention the main subjects, their "
            "colors, the background, lighting, and visual style. Be specific."
        )
        description = sanitize_text(
            ask(processor, model, device, sheet, question), SETTINGS.max_prompt_chars
        )
        prompt = description.split("\n\n")[0].strip()
        keyframe = frames[len(frames) // 2]
        atomic_save_image(Image.open(keyframe).convert("RGB"), out)
    brief = {"PROMPT": prompt, "motion_timeline": timeline, "keyframe": str(out)}
    Path(out).with_suffix(".json").write_text(json.dumps(brief, indent=2), encoding="utf-8")
    return brief


def evolve(goal: str, reference: str | Path | None, out: str | Path, *,
           rounds: int = 2, candidates: int = 4, size: int | None = None,
           steps: int | None = None, generator_kind: str = "pixart",
           seed: int = 0, memory_path: str | Path = "evolution_memory.json",
           on_candidate: Callable[[int, int, int, int], None] | None = None) -> dict:
    goal = sanitize_text(goal)
    size = size or SETTINGS.default_size
    steps = steps or SETTINGS.default_steps
    rng = random.Random(seed)
    pipe, device = load_generator(generator_kind)
    processor, model, critic_device, critic_ask, critic_ask_two = load_critic()
    # CLIP-backed models stop at 77 tokens; T5-backed models read the full text.
    needs_compaction = generator_kind in ("sdxl", "sdxl-turbo")

    memory_file = Path(memory_path)
    memory: list[dict[str, Any]] = (
        json.loads(memory_file.read_text(encoding="utf-8")) if memory_file.exists() else []
    )
    best_overall: dict[str, Any] | None = None
    best_prompt = compact_prompt(goal) if needs_compaction else goal
    reference_path = Path(reference) if reference else None

    with tempfile.TemporaryDirectory() as tmp:
        for round_index in range(rounds):
            base = compact_prompt(best_prompt) if needs_compaction else best_prompt
            prompts = [f"{base}, {hint}" if base else f"{goal}, {hint}"
                       for hint in rng.sample(STYLE_HINTS, k=min(len(STYLE_HINTS), candidates))]
            round_records: list[dict[str, Any]] = []
            for index, prompt in enumerate(prompts):
                candidate_seed = seed + round_index * 100 + index
                if generator_kind == "sd35":
                    image = generate_sd35_image(pipe, device, prompt, steps=steps,
                                                seed=candidate_seed, size=size)
                elif generator_kind == "flux":
                    image = generate_flux_image(pipe, device, prompt, steps=steps,
                                                seed=candidate_seed, size=size)
                elif generator_kind == "sdxl":
                    image = generate_sdxl_image(pipe, device, prompt, steps=steps,
                                                seed=candidate_seed, size=size)
                elif generator_kind == "sdxl-turbo":
                    image = generate_turbo_image(
                        pipe, device, prompt, seed=candidate_seed, size=size
                    )
                else:
                    image = generate_image(pipe, device, prompt, steps=steps,
                                           seed=candidate_seed, size=size)
                candidate_path = Path(tmp) / f"r{round_index}c{index}.png"
                atomic_save_image(image, candidate_path)
                scores = score_candidate(
                    processor, model, critic_device, candidate_path, reference_path, goal,
                    ask_fn=critic_ask, ask_two_fn=critic_ask_two,
                )
                record = {"round": round_index + 1, "prompt": prompt,
                          "seed": candidate_seed, "scores": scores}
                round_records.append(record)
                if best_overall is None or scores["total"] > best_overall["scores"]["total"]:
                    best_overall = {**record, "image": image.copy()}
                logger.info("candidate %d: %s", index, scores["total"])
                if on_candidate:
                    on_candidate(round_index + 1, index + 1, candidates * rounds, rounds)

            memory.extend(round_records)
            round_best = max(round_records, key=lambda record: record["scores"]["total"])
            best_prompt = round_best["prompt"]
            if reference_path is None and round_index == 0 and best_overall is not None:
                reference_path = Path(tmp) / "self_reference.png"
                atomic_save_image(best_overall["image"], reference_path)
            memory_file.write_text(json.dumps(memory, indent=2), encoding="utf-8")

    if best_overall is None:
        raise RuntimeError("No candidates generated")
    atomic_save_image(best_overall["image"], out)
    report = {
        "best_prompt": best_overall["prompt"],
        "best_seed": best_overall["seed"],
        "scores": best_overall["scores"],
        "memory": str(memory_file),
    }
    Path(out).with_suffix(".report.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    return report
