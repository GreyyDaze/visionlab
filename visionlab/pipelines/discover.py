"""Online reference discovery: search videos, score thumbnails, keep the best."""

from __future__ import annotations

import json
import tempfile
import urllib.request
from pathlib import Path

from PIL import Image

from ..core.config import SETTINGS
from ..core.critic import score_candidate
from ..core.errors import NetworkError
from ..core.logging_config import logger
from ..core.media import atomic_save_image
from ..core.security import retry_call, sanitize_text, thumbnail_url
from ..core.vlm import load_cached


def search_videos(query: str, limit: int) -> list[dict]:
    import yt_dlp
    options = {
        "quiet": True,
        "extract_flat": True,
        "skip_download": True,
        "playlistend": limit,
        "ignoreerrors": True,
        "socket_timeout": SETTINGS.network_timeout_s,
    }
    with yt_dlp.YoutubeDL(options) as downloader:
        info = downloader.extract_info(f"ytsearch{limit}:{query}", download=False)
    entries = (info or {}).get("entries", []) or []
    return [
        {"id": entry["id"], "title": entry.get("title", ""),
         "url": f"https://www.youtube.com/watch?v={entry['id']}"}
        for entry in entries if entry and entry.get("id")
    ]


def _fetch_bytes(url: str) -> bytes:
    with urllib.request.urlopen(url, timeout=SETTINGS.network_timeout_s) as response:
        return response.read()


def discover(query: str, out: str | Path, goal: str | None = None,
             limit: int = 8) -> dict:
    goal = sanitize_text(goal or query)
    results = retry_call(lambda: search_videos(query, limit), attempts=3)
    if not results:
        raise NetworkError("No videos found (search blocked or rate-limited)")
    processor, model, device = load_cached()
    scored: list[dict] = []
    with tempfile.TemporaryDirectory() as tmp:
        for index, result in enumerate(results):
            try:
                url = thumbnail_url(result["id"])
                payload = retry_call(lambda: _fetch_bytes(url), attempts=3)
                thumb = Path(tmp) / f"thumb_{index:03d}.jpg"
                thumb.write_bytes(payload)
                result["thumbnail"] = str(thumb)
                result["scores"] = score_candidate(processor, model, device,
                                                   thumb, None, goal)
                scored.append(result)
            except Exception as exc:
                logger.warning("Skipping %s: %s", result["id"], exc)
        if not scored:
            raise NetworkError("No thumbnails could be scored")
        best = max(scored, key=lambda item: item["scores"]["total"])
        atomic_save_image(Image.open(best["thumbnail"]).convert("RGB"), out)
    Path(out).with_suffix(".json").write_text(
        json.dumps({"query": query, "best": best, "results": scored}, indent=2),
        encoding="utf-8",
    )
    return best
