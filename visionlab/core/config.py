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
    sdxl_turbo_model: str = "stabilityai/sdxl-turbo"
    # Ungated mirrors of the gated official repos so jobs run without HF_TOKEN.
    sd35_model: str = "adamo1139/stable-diffusion-3.5-medium-ungated"
    flux_model: str = "YuCollection/FLUX.1-schnell-Diffusers"
    cogvideox_model: str = "THUDM/CogVideoX-2b"
    sdxl_lcm_lora: str = "latent-consistency/lcm-lora-sdxl"
    sd15_model: str = "runwayml/stable-diffusion-v1-5"
    animatediff_adapter: str = "guoyww/animatediff-motion-adapter-v1-5-2"
    vlm_model: str = "HuggingFaceTB/SmolVLM-256M-Instruct"
    qwen_model: str = "Qwen/Qwen2.5-VL-3B-Instruct"
    critic_backend: str = os.getenv("VISIONLAB_CRITIC", "qwen")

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
    "sdxl_turbo": "stabilityai/sdxl-turbo",
    "sd35_medium": "adamo1139/stable-diffusion-3.5-medium-ungated",
    "flux_schnell": "YuCollection/FLUX.1-schnell-Diffusers",
    "cogvideox2b": "THUDM/CogVideoX-2b",
    "sd15": "runwayml/stable-diffusion-v1-5",
    "animatediff": "guoyww/animatediff-motion-adapter-v1-5-2",
    "lcm_sdxl": "latent-consistency/lcm-lora-sdxl",
    "lcm_sd15": "latent-consistency/lcm-lora-sdv1-5",
    "vlm": "HuggingFaceTB/SmolVLM-256M-Instruct",
    "qwen": "Qwen/Qwen2.5-VL-3B-Instruct",
}


MODEL_REGISTRY = {
    "pixart": {
        "label": "PixArt Sigma", "kind": "image", "output": "image",
        "best_for": "Lightweight 1024px product stills on smaller GPUs.",
        "loader": "pixart", "repo_key": "pixart",
        "steps": 25, "size_gb": 3, "quality": "good", "speed": "medium",
    },
    "sdxl-lcm": {
        "label": "SDXL + LCM", "kind": "image", "output": "image",
        "best_for": "Best all-round quality with fast 4–8 step generation.",
        "loader": "sdxl", "repo_key": "sdxl",
        "lora_key": "lcm_sdxl", "steps": 6, "size_gb": 7,
        "quality": "high", "speed": "fast",
    },
    "sdxl-turbo": {
        "label": "SDXL Turbo", "kind": "image", "output": "image",
        "best_for": "Quick drafts and previews; not for final quality.",
        "loader": "sdxl-turbo", "repo_key": "sdxl_turbo",
        "steps": 1, "size_gb": 7, "quality": "draft", "speed": "very-fast",
    },
    "animate-sd15": {
        "label": "AnimateDiff", "kind": "video", "output": "video",
        "best_for": "Cheap subject motion; output is low resolution.",
        "loader": "animate", "repo_key": "sd15",
        "adapter_key": "animatediff", "steps": 20, "size_gb": 4,
        "quality": "draft", "speed": "medium",
    },
    "sd35-medium": {
        "label": "SD 3.5 Medium", "kind": "image", "output": "image",
        "best_for": "Tricky prompts and precise concepts; heavier to run.",
        "loader": "sd35", "repo_key": "sd35_medium",
        "steps": 25, "size_gb": 8, "quality": "high", "speed": "medium",
    },
    "flux-schnell": {
        "label": "FLUX.1 schnell", "kind": "image", "output": "image",
        "best_for": "Strongest prompt fidelity and cinematic detail; 4 steps.",
        "loader": "flux", "repo_key": "flux_schnell",
        "steps": 4, "size_gb": 24, "quality": "high", "speed": "medium",
    },
    "cogvideox-2b": {
        "label": "CogVideoX 2B", "kind": "video", "output": "video",
        "best_for": "Smoother, higher-quality motion; slower to render.",
        "loader": "cogvideo", "repo_key": "cogvideox2b",
        "steps": 50, "size_gb": 5, "quality": "good", "speed": "slow",
    },
}


def model_spec(name: str) -> dict:
    if name not in MODEL_REGISTRY:
        raise KeyError(f"Unknown model: {name}")
    return MODEL_REGISTRY[name]


def resolve_model(key: str, repo_id: str | None = None,
                  model_dir: Path | None = None) -> str:
    """Use a locally cloned model when present, otherwise the Hub repo id."""
    repo = repo_id or LOCAL_MODEL_REPOS[key]
    directory = model_dir or SETTINGS.model_dir
    local = directory / key
    return str(local) if local.is_dir() else repo
