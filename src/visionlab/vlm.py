"""Vision-language model access with per-process caching."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import torch
from PIL import Image
from transformers import AutoModelForImageTextToText, AutoProcessor

from .config import SETTINGS, resolve_model
from .errors import ModelError
from .logging_config import logger


def get_device() -> str:
    if torch.backends.mps.is_available():
        return "mps"
    if torch.cuda.is_available():
        return "cuda"
    return "cpu"


@lru_cache(maxsize=2)
def load_cached(model_id: str | None = None):
    """Load a VLM once per process. Returns (processor, model, device)."""
    model_id = model_id or resolve_model("vlm", SETTINGS.vlm_model)
    try:
        processor = AutoProcessor.from_pretrained(model_id)
        model: Any = AutoModelForImageTextToText.from_pretrained(
            model_id, dtype=torch.float32, low_cpu_mem_usage=True
        )
        device = "cpu" if os.getenv("VISIONLAB_VLM_CPU") == "1" else get_device()
        model.to(device)
        model.eval()
    except Exception as exc:  # pragma: no cover - depends on downloads
        raise ModelError(f"Failed to load VLM {model_id}: {exc}") from exc
    logger.info("Loaded VLM %s on %s", model_id, device)
    return processor, model, device


def _as_image(image: str | Path | Image.Image) -> Image.Image:
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    return Image.open(str(image)).convert("RGB")


def _generate(processor, model, device, messages, max_new_tokens: int) -> str:
    inputs = processor.apply_chat_template(
        messages, add_generation_prompt=True, tokenize=True,
        return_dict=True, return_tensors="pt",
    )
    inputs = {key: value.to(device) for key, value in inputs.items() if hasattr(value, "to")}
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=max_new_tokens)
    new_tokens = output[:, inputs["input_ids"].shape[-1]:]
    return processor.batch_decode(new_tokens, skip_special_tokens=True)[0].strip()


def ask(processor, model, device, image, question: str,
        max_new_tokens: int | None = None) -> str:
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": _as_image(image)},
            {"type": "text", "text": question},
        ],
    }]
    return _generate(processor, model, device, messages,
                     max_new_tokens or SETTINGS.max_new_tokens)


def ask_two_images(processor, model, device, reference, candidate,
                   question: str, max_new_tokens: int = 64) -> str:
    messages = [{
        "role": "user",
        "content": [
            {"type": "image", "image": _as_image(reference)},
            {"type": "image", "image": _as_image(candidate)},
            {"type": "text", "text": question},
        ],
    }]
    return _generate(processor, model, device, messages, max_new_tokens)
