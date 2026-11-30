# -*- coding: utf-8 -*-

from __future__ import annotations

import json
import time
from pathlib import Path
from tempfile import gettempdir

from plugin.models import NowPlaying, parse_now_playing

# Flow starts a new Python process for every query, so a process-local cache
# would never be reused. A short-lived temp file is the practical equivalent.
CACHE_PATH = Path(gettempdir()) / "flow-spotifast-now-playing.json"


def read_now_playing(ttl_ms: int, now: float | None = None) -> NowPlaying | None:
    if ttl_ms <= 0 or not CACHE_PATH.is_file():
        return None
    try:
        payload = json.loads(CACHE_PATH.read_text(encoding="utf-8"))
        stored_at = float(payload["stored_at"])
    except (OSError, ValueError, KeyError, TypeError):
        return None

    current = time.time() if now is None else now
    if (current - stored_at) * 1000 > ttl_ms:
        return None
    return parse_now_playing(str(payload.get("raw") or ""))


def write_now_playing(raw: str) -> None:
    payload = {"stored_at": time.time(), "raw": raw}
    CACHE_PATH.write_text(json.dumps(payload), encoding="utf-8")


def invalidate() -> None:
    CACHE_PATH.unlink(missing_ok=True)
