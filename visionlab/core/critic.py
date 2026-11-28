"""Combined quality critic: sharpness + reference match + appeal."""

from __future__ import annotations

import re
from typing import Any

from PIL import Image

from .config import SETTINGS
from .logging_config import logger
from .motion import clarity_score
from .security import sanitize_text
from .vlm import ask, ask_two_images, load_cached


def load_critic():
    """Return (processor, model, device, ask, ask_two_images) for the configured backend."""
    if SETTINGS.critic_backend == "qwen":
        from .vlm_qwen import ask as qwen_ask
        from .vlm_qwen import ask_two_images as qwen_ask_two
        from .vlm_qwen import load_qwen

        processor, model, device = load_qwen()
        return processor, model, device, qwen_ask, qwen_ask_two
    processor, model, device = load_cached()
    return processor, model, device, ask, ask_two_images


def _small(image: Any, max_side: int = 320) -> Image.Image:
    """Shrink images before CPU VLM scoring; full-size images stall for hours."""
    img = image.convert("RGB") if isinstance(image, Image.Image) else Image.open(str(image)).convert("RGB")
    img.thumbnail((max_side, max_side))
    return img


def _ratings(answer: str, count: int) -> list[float]:
    numbers = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", answer)]
    if len(numbers) < count:
        logger.warning("Critic returned %d ratings, expected %d: %s", len(numbers), count, answer)
    while len(numbers) < count:
        numbers.append(5.0)
    return [max(0.0, min(10.0, value)) / 10.0 for value in numbers[:count]]


def score_candidate(processor, model, device, candidate, reference, goal: str,
                    ask_fn: Any = None, ask_two_fn: Any = None) -> dict[str, Any]:
    """Score one candidate. With no reference, weights become appeal/clarity only."""
    ask_fn = ask_fn or ask
    ask_two_fn = ask_two_fn or ask_two_images
    clarity = clarity_score(candidate)
    goal = sanitize_text(goal)
    if reference is None:
        question = (
            f"Goal: {goal}\nRate how well this image matches the goal, from 1 to 10. "
            "Reply with ONLY a single integer from 1 to 10. No words, no explanation."
        )
        answer = sanitize_text(
            ask_fn(processor, model, device, _small(candidate), question, max_new_tokens=12), 120
        )
        appeal = _ratings(answer, 1)[0]
        return {
            "similarity": None,
            "appeal": round(appeal, 3),
            "clarity": round(clarity, 3),
            "total": round(0.5 * appeal + 0.5 * clarity, 3),
            "vlm_answer": answer,
        }

    question = (
        f"Goal: {goal}\nThe first image is a reference style; the second is a candidate. "
        "Give two integer scores from 1 to 10: first similarity to the reference, "
        "second similarity to the goal. Reply with ONLY two numbers like '7, 8'. "
        "No words, no explanation."
    )
    answer = sanitize_text(
        ask_two_fn(processor, model, device, _small(reference), _small(candidate),
                   question, max_new_tokens=16), 120
    )
    similarity, appeal = _ratings(answer, 2)
    return {
        "similarity": round(similarity, 3),
        "appeal": round(appeal, 3),
        "clarity": round(clarity, 3),
        "total": round(0.4 * similarity + 0.3 * appeal + 0.3 * clarity, 3),
        "vlm_answer": answer,
    }
