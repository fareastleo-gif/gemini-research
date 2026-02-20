"""Daily rate limiter — tracks usage against the free tier 250 req/day."""

import json
import time
from datetime import date
from pathlib import Path

CACHE_DIR = Path.home() / ".cache" / "gemini-research"
RATE_FILE = CACHE_DIR / "rate_limit.json"


def _load() -> dict:
    """Load rate data, reset if new day."""
    CACHE_DIR.mkdir(parents=True, exist_ok=True)
    today = date.today().isoformat()

    if RATE_FILE.exists():
        try:
            data = json.loads(RATE_FILE.read_text())
            if data.get("date") == today:
                return data
        except (json.JSONDecodeError, OSError):
            pass

    # New day or corrupt file
    data = {"date": today, "count": 0}
    RATE_FILE.write_text(json.dumps(data) + "\n")
    return data


def check(daily_limit: int = 250) -> tuple[bool, int, int]:
    """Check if we can make a request. Returns (allowed, used, limit)."""
    data = _load()
    return data["count"] < daily_limit, data["count"], daily_limit


def increment() -> int:
    """Record a request. Returns new count."""
    data = _load()
    data["count"] += 1
    RATE_FILE.write_text(json.dumps(data) + "\n")
    return data["count"]


def status(daily_limit: int = 250) -> dict:
    """Full status report."""
    data = _load()
    count = data["count"]
    return {
        "date": data["date"],
        "used": count,
        "limit": daily_limit,
        "remaining": max(0, daily_limit - count),
        "percent": round(count / daily_limit * 100, 1),
        "warning": count >= int(daily_limit * 0.8),
    }
