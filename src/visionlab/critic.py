"""Combined quality critic: sharpness + reference match + appeal."""

from __future__ import annotations

import re
from typing import Any

from .config import SETTINGS
from .logging_config import logger
from .motion import clarity_score
from .security import sanitize_text
from .vlm import ask, ask_two_images


def _ratings(answer: str, count: int) -> list[float]:
    numbers = [float(value) for value in re.findall(r"-?\d+(?:\.\d+)?", answer)]
    if len(numbers) < count:
        logger.warning("Critic returned %d ratings, expected %d: %s", len(numbers), count, answer)
    while len(numbers) < count:
        numbers.append(5.0)
    return [max(0.0, min(10.0, value)) / 10.0 for value in numbers[:count]]


def score_candidate(processor, model, device, candidate, reference, goal: str) -> dict[str, Any]:
    """Score one candidate. With no reference, weights become appeal/clarity only."""
    clarity = clarity_score(candidate)
    goal = sanitize_text(goal)
    if reference is None:
        question = (
            f"Goal: {goal}\nRate this image's appeal and quality for a professional "
            "product post. Use a ten-point scale. Reply with only one number."
        )
        answer = sanitize_text(
            ask(processor, model, device, candidate, question, max_new_tokens=32), 120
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
        "Rate similarity to the reference and appeal for a professional product post. "
        "Use a ten-point scale. Reply with only two numbers, similarity first."
    )
    answer = sanitize_text(
        ask_two_images(processor, model, device, reference, candidate,
                       question, max_new_tokens=SETTINGS.max_new_tokens // 2), 120
    )
    similarity, appeal = _ratings(answer, 2)
    return {
        "similarity": round(similarity, 3),
        "appeal": round(appeal, 3),
        "clarity": round(clarity, 3),
        "total": round(0.4 * similarity + 0.3 * appeal + 0.3 * clarity, 3),
        "vlm_answer": answer,
    }
