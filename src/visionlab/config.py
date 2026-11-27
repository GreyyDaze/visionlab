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
    qwen_model: str = "Qwen/Qwen2.5-VL-3B-Instruct"
    critic_backend: str = os.getenv("VISIONLAB_CRITIC", "smolvlm")

    model_dir: Path = Path(
        os.getenv(
            "VISIONLAB_MODEL_DIR",
            str(Path(__file__).resolve().parents[2] / "models"),
        )
    )
    ffmpeg_timeout_s: int = int(os.getenv("VISIONLAB_FFMPEG_TIMEOUT", "180"))
    network_timeout_s: int = int(os.getenv("VISIONLAB_NETWORK_TIMEOUT", "20"))
    git_timeout_s: int = int(os.getenv("VISIONLAB_GIT_TIMEOUT", "3600"))
    max_prompt_chars: int = 600
    max_new_tokens: int = 160
    default_size: int = 256
    default_steps: int = 20


SETTINGS = Settings()

LOCAL_MODEL_REPOS = {
    "pixart": "PixArt-alpha/PixArt-Sigma-XL-2-1024-MS",
    "sdxl": "stabilityai/stable-diffusion-xl-base-1.0",
    "sd15": "runwayml/stable-diffusion-v1-5",
    "animatediff": "guoyww/animatediff-motion-adapter-v1-5-2",
    "lcm_sdxl": "latent-consistency/lcm-lora-sdxl",
    "lcm_sd15": "latent-consistency/lcm-lora-sdv1-5",
    "vlm": "HuggingFaceTB/SmolVLM-256M-Instruct",
    "qwen": "Qwen/Qwen2.5-VL-3B-Instruct",
}


def resolve_model(key: str, repo_id: str | None = None,
                  model_dir: Path | None = None) -> str:
    """Use a locally cloned model when present, otherwise the Hub repo id."""
    repo = repo_id or LOCAL_MODEL_REPOS[key]
    directory = model_dir or SETTINGS.model_dir
    local = directory / key
    return str(local) if local.is_dir() else repo
