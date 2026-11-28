"""Prompt shaping so text reaches text encoders without losing the subject."""

from __future__ import annotations

import re

from .security import sanitize_text

# Generic quality words consume scarce CLIP tokens without adding composition.
FILLER_CLAUSES = {
    "8k resolution",
    "8 k resolution",
    "best quality",
    "masterpiece",
    "photorealistic",
    "ultra-realistic",
    "breathtaking scale",
    "professional product photography",
}


def compact_prompt(text: str, max_words: int = 52) -> str:
    """Keep the leading, most descriptive clauses within a token budget.

    CLIP text encoders stop at 77 tokens. SDXL prompts are compacted so the
    subject and scene survive; T5-based models (SD 3.5, FLUX) use the full text.
    """
    cleaned = re.sub(r"\s+", " ", sanitize_text(text)).strip(" ,.")
    kept: list[str] = []
    budget = 0
    for clause in cleaned.split(","):
        clause = clause.strip()
        if not clause or clause.lower() in FILLER_CLAUSES:
            continue
        words = len(clause.split())
        if budget + words > max_words:
            break
        kept.append(clause)
        budget += words
    return ", ".join(kept) or cleaned
