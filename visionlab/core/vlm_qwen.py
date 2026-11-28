"""Qwen2.5-VL vision-language access for stronger candidate scoring."""

from __future__ import annotations

import os
from functools import lru_cache
from pathlib import Path
from typing import Any

import torch
from PIL import Image
from qwen_vl_utils import process_vision_info
from transformers import AutoProcessor, Qwen2_5_VLForConditionalGeneration

from .config import SETTINGS, resolve_model
from .errors import ModelError
from .logging_config import logger
from .vlm import get_device


def _critic_device() -> str:
    """Keep the critic off a small GPU that a large generator will fill."""
    forced = os.getenv("VISIONLAB_CRITIC_DEVICE")
    if forced in ("cpu", "cuda"):
        return forced
    # LOW_MEMORY means a small GPU with the generator offloaded: components
    # move onto it during inference, so scoring there would OOM later.
    if os.getenv("VISIONLAB_QWEN_CPU") == "1" or os.getenv("VISIONLAB_LOW_MEMORY") == "1":
        logger.info("Low-memory worker: scoring on CPU to avoid GPU OOM")
        return "cpu"
    device = get_device()
    if device == "cuda" and torch.cuda.mem_get_info()[0] < 6 * 1024 ** 3:
        logger.info("Low GPU headroom; scoring on CPU to avoid OOM")
        return "cpu"
    return device


@lru_cache(maxsize=1)
def load_qwen(model_id: str | None = None):
    """Load Qwen2.5-VL once per process. Returns (processor, model, device)."""
    model_id = model_id or resolve_model("qwen", SETTINGS.qwen_model)
    # Large generators (SD 3.5, FLUX) occupy most of the T4, so the critic
    # switches to CPU automatically when GPU headroom is insufficient.
    device = _critic_device()
    dtype = torch.float16 if device in ("mps", "cuda") else torch.bfloat16
    try:
        processor = AutoProcessor.from_pretrained(model_id)
        model: Any = Qwen2_5_VLForConditionalGeneration.from_pretrained(
            model_id, torch_dtype=dtype, low_cpu_mem_usage=True
        )
        if device in ("cuda", "mps") and torch.cuda.is_available():
            torch.cuda.empty_cache()
        model.to(device)
        model.eval()
    except Exception as exc:
        raise ModelError(f"Failed to load Qwen VLM {model_id}: {exc}") from exc
    logger.info("Loaded Qwen VLM %s on %s (%s)", model_id, device, dtype)
    return processor, model, device


def _as_image(image: str | Path | Image.Image) -> Image.Image:
    if isinstance(image, Image.Image):
        return image.convert("RGB")
    return Image.open(str(image)).convert("RGB")


def _ask(processor, model, device, images, question: str, max_new_tokens: int) -> str:
    content = [{"type": "image", "image": image} for image in images]
    content.append({"type": "text", "text": question})
    messages = [{"role": "user", "content": content}]
    text = processor.apply_chat_template(
        messages, tokenize=False, add_generation_prompt=True
    )
    image_inputs, video_inputs = process_vision_info(messages)
    inputs = processor(
        text=[text], images=image_inputs, videos=video_inputs,
        padding=True, return_tensors="pt",
    )
    inputs = {key: value.to(device) for key, value in inputs.items() if hasattr(value, "to")}
    with torch.inference_mode():
        output = model.generate(**inputs, max_new_tokens=max_new_tokens)
    input_length = inputs["input_ids"].shape[-1]
    trimmed = output[:, input_length:]
    return processor.batch_decode(trimmed, skip_special_tokens=True)[0].strip()


def ask(processor, model, device, image, question: str,
        max_new_tokens: int = 160) -> str:
    return _ask(processor, model, device, [_as_image(image)], question, max_new_tokens)


def ask_two_images(processor, model, device, reference, candidate,
                   question: str, max_new_tokens: int = 80) -> str:
    return _ask(processor, model, device,
                [_as_image(reference), _as_image(candidate)], question, max_new_tokens)
