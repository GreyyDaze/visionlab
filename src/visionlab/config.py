"""Central configuration. All tunable values live here, not in script bodies."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True)
class Settings:
    cache_dir: Path = Path(
        os.getenv("VISIONLAB_CACHE", str(Path.home() / ".cache" / "visionlab"))
    )
    pixart_model: str = "PixArt-alpha/PixArt-Sigma-XL-2-1024-MS"
    sdxl_model: str = "stabilityai/stable-diffusion-xl-base-1.0"
    sdxl_lcm_lora: str = "latent-consistency/lcm-lora-sdxl"
    sd15_model: str = "runwayml/stable-diffusion-v1-5"
    animatediff_adapter: str = "guoyww/animatediff-motion-adapter-v1-5-2"
    vlm_model: str = "HuggingFaceTB/SmolVLM-256M-Instruct"

    ffmpeg_timeout_s: int = int(os.getenv("VISIONLAB_FFMPEG_TIMEOUT", "180"))
    network_timeout_s: int = int(os.getenv("VISIONLAB_NETWORK_TIMEOUT", "20"))
    max_prompt_chars: int = 600
    max_new_tokens: int = 160
    default_size: int = 256
    default_steps: int = 20


SETTINGS = Settings()
