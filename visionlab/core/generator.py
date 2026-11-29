"""Image and animation generators with device/dtype policy and memory guards."""

from __future__ import annotations

import os
from functools import lru_cache

import torch

from .config import SETTINGS, resolve_model
from .errors import ModelError
from .logging_config import logger
from .prompts import compact_prompt
from .vlm import get_device


def _apply_memory_policy(pipe, device: str, *, large: bool = False) -> None:
    for hook in ("enable_attention_slicing", "enable_vae_slicing", "enable_vae_tiling"):
        if hasattr(pipe, hook):
            if hook == "enable_attention_slicing":
                getattr(pipe, hook)("max")
            else:
                getattr(pipe, hook)()
    if device == "cuda" and os.getenv("VISIONLAB_LOW_MEMORY") == "1":
        # Large pipelines (SD 3.5, FLUX) run far faster with component-level
        # offload than with sequential layer-by-layer offload.
        if large and hasattr(pipe, "enable_model_cpu_offload"):
            pipe.enable_model_cpu_offload()
            return
        if hasattr(pipe, "enable_sequential_cpu_offload"):
            pipe.enable_sequential_cpu_offload()
            return
    pipe.to(device)


@lru_cache(maxsize=3)
def load_generator(kind: str = "pixart"):
    """Load a generation pipeline once per process. Returns (pipe, device)."""
    device = get_device()
    dtype = torch.float16 if device in ("mps", "cuda") else torch.bfloat16
    try:
        if kind == "pixart":
            from diffusers import PixArtSigmaPipeline
            pipe = PixArtSigmaPipeline.from_pretrained(
                resolve_model("pixart", SETTINGS.pixart_model),
                torch_dtype=dtype, low_cpu_mem_usage=True,
            )
        elif kind == "sdxl":
            from diffusers import AutoPipelineForText2Image, LCMScheduler
            pipe = AutoPipelineForText2Image.from_pretrained(
                resolve_model("sdxl", SETTINGS.sdxl_model),
                torch_dtype=dtype, low_cpu_mem_usage=True,
            )
            pipe.load_lora_weights(resolve_model("lcm_sdxl", SETTINGS.sdxl_lcm_lora))
            pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
        elif kind == "sdxl-turbo":
            from diffusers import AutoPipelineForText2Image
            pipe = AutoPipelineForText2Image.from_pretrained(
                resolve_model("sdxl_turbo", SETTINGS.sdxl_turbo_model),
                torch_dtype=dtype, low_cpu_mem_usage=True,
            )
        elif kind == "sd35":
            from diffusers import StableDiffusion3Pipeline
            pipe = StableDiffusion3Pipeline.from_pretrained(
                resolve_model("sd35_medium", SETTINGS.sd35_model),
                torch_dtype=dtype, low_cpu_mem_usage=True,
            )
        elif kind == "flux":
            from diffusers import FluxPipeline
            # FLUX is unstable in fp16; bfloat16 is the recommended dtype.
            pipe = FluxPipeline.from_pretrained(
                resolve_model("flux_schnell", SETTINGS.flux_model),
                torch_dtype=torch.bfloat16, low_cpu_mem_usage=True,
            )
        elif kind == "cogvideo":
            from diffusers import CogVideoXPipeline
            pipe = CogVideoXPipeline.from_pretrained(
                resolve_model("cogvideox2b", SETTINGS.cogvideox_model),
                torch_dtype=dtype, low_cpu_mem_usage=True,
            )
        elif kind == "animate":
            from diffusers import AnimateDiffPipeline, DDIMScheduler, MotionAdapter
            adapter = MotionAdapter.from_pretrained(
                resolve_model("animatediff", SETTINGS.animatediff_adapter),
                torch_dtype=dtype,
            )
            pipe = AnimateDiffPipeline.from_pretrained(
                resolve_model("sd15", SETTINGS.sd15_model), motion_adapter=adapter,
                torch_dtype=dtype, low_cpu_mem_usage=True
            )
            pipe.scheduler = DDIMScheduler.from_config(
                pipe.scheduler.config, beta_schedule="linear", clip_sample=False
            )
        else:
            raise ModelError(f"Unknown generator: {kind}")
    except Exception as exc:
        message = str(exc)
        if "gated repo" in message or " 401 " in message or "restricted" in message:
            raise ModelError(
                f"{kind} requires Hugging Face access. Accept the model licence on "
                "huggingface.co, add HF_TOKEN to Kaggle Secrets, then restart the "
                "kernel. Pick SDXL + LCM to run without a token."
            ) from exc
        raise ModelError(f"Failed to load {kind} generator: {message}") from exc

    _apply_memory_policy(pipe, device, large=kind in ("sd35", "flux"))
    logger.info("Loaded %s generator on %s (%s)", kind, device, dtype)
    return pipe, device


def _generator(seed: int | None, device: str):
    return torch.Generator(device="cpu").manual_seed(seed) if seed is not None else None


def generate_image(pipe, device, prompt: str, *, steps: int, seed: int | None,
                   size: int):
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, num_inference_steps=steps, width=size, height=size,
            generator=_generator(seed, device),
        )
    return result.images[0]


def generate_sdxl_image(pipe, device, prompt: str, *, steps: int, seed: int | None,
                        size: int):
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, num_inference_steps=steps, guidance_scale=1.0,
            width=size, height=size, generator=_generator(seed, device),
        )
    return result.images[0]


def generate_sd35_image(pipe, device, prompt: str, *, steps: int, seed: int | None,
                        size: int):
    # CLIP-L/G cap at 77 tokens; T5 reads the full prompt. Give each encoder
    # what it can handle instead of silently truncating the scene.
    short = compact_prompt(prompt)
    with torch.inference_mode():
        result = pipe(
            prompt=short, prompt_2=short, prompt_3=prompt,
            num_inference_steps=steps, width=size, height=size,
            generator=_generator(seed, device),
        )
    return result.images[0]


def generate_flux_image(pipe, device, prompt: str, *, steps: int, seed: int | None,
                        size: int):
    # Flux uses `prompt` for CLIP (77 tokens) and `prompt_2` for T5.
    with torch.inference_mode():
        result = pipe(
            prompt=compact_prompt(prompt), prompt_2=prompt,
            num_inference_steps=steps, guidance_scale=0.0,
            width=size, height=size, generator=_generator(seed, device),
            max_sequence_length=256,
        )
    return result.images[0]


def generate_turbo_image(pipe, device, prompt: str, *, seed: int | None, size: int):
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, num_inference_steps=1, guidance_scale=0.0,
            width=size, height=size, generator=_generator(seed, device),
        )
    return result.images[0]


@lru_cache(maxsize=1)
def load_img2img():
    """Load SDXL + LCM-LoRA for image-to-image enhancement."""
    from diffusers import AutoPipelineForImage2Image, LCMScheduler

    device = get_device()
    dtype = torch.float16 if device in ("mps", "cuda") else torch.bfloat16
    pipe = AutoPipelineForImage2Image.from_pretrained(
        resolve_model("sdxl", SETTINGS.sdxl_model),
        torch_dtype=dtype, low_cpu_mem_usage=True,
    )
    pipe.load_lora_weights(resolve_model("lcm_sdxl", SETTINGS.sdxl_lcm_lora))
    pipe.scheduler = LCMScheduler.from_config(pipe.scheduler.config)
    _apply_memory_policy(pipe, device)
    logger.info("Loaded SDXL img2img on %s (%s)", device, dtype)
    return pipe, device


def enhance_image(pipe, device, image, prompt: str, *, strength: float,
                  steps: int, seed: int | None):
    if not 0.0 < strength <= 1.0:
        raise ValueError("strength must be between 0 and 1")
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, image=image, strength=strength,
            num_inference_steps=steps, guidance_scale=1.0,
            generator=_generator(seed, device),
        )
    return result.images[0]


def generate_cogvideo(pipe, device, prompt: str, *, frames: int,
                      steps: int, seed: int | None):
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, num_frames=frames, num_inference_steps=steps,
            guidance_scale=6.0, generator=_generator(seed, device),
        )
    return result.frames[0]


def generate_animation(pipe, device, prompt: str, negative_prompt: str, *,
                       frames: int, steps: int, seed: int | None, size: int):
    with torch.inference_mode():
        result = pipe(
            prompt=prompt, negative_prompt=negative_prompt, num_frames=frames,
            num_inference_steps=steps, guidance_scale=7.5, width=size, height=size,
            generator=_generator(seed, device),
        )
    return result.frames[0]
