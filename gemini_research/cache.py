"""File-based JSON cache with TTL."""

import hashlib
import json
import time
from pathlib import Path

CACHE_DIR = Path.home() / ".cache" / "gemini-research"


def _cache_key(mode: str, query: str) -> str:
    """SHA256 of mode:query, truncated to 16 chars."""
    raw = f"{mode}:{query}"
    return hashlib.sha256(raw.encode()).hexdigest()[:16]


def get(mode: str, query: str, ttl_hours: float = 4.0) -> dict | None:
    """Return cached result or None if expired/missing."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{_cache_key(mode, query)}.json"

    if not path.exists():
        return None

    try:
        data = json.loads(path.read_text())
        age_hours = (time.time() - data.get("timestamp", 0)) / 3600
        if age_hours > ttl_hours:
            path.unlink(missing_ok=True)
            return None
        return data
    except (json.JSONDecodeError, OSError):
        path.unlink(missing_ok=True)
        return None


def put(mode: str, query: str, result: str, model: str) -> None:
    """Store result in cache."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    path = CACHE_DIR / f"{_cache_key(mode, query)}.json"

    data = {
        "query": query,
        "mode": mode,
        "result": result,
        "model": model,
        "timestamp": time.time(),
    }
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n")
