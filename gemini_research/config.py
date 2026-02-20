"""Configuration management for gemini-research."""

import json
import os
from pathlib import Path

CONFIG_DIR = Path.home() / ".config" / "gemini-research"
CONFIG_FILE = CONFIG_DIR / "config.json"

DEFAULTS = {
    "model": "gemini-2.5-flash",
    "cache_ttl_hours": 4,
    "daily_limit": 250,
}


def get_api_key() -> str:
    """Resolve API key: env var > config file > error."""
    key = os.environ.get("GEMINI_API_KEY")
    if key:
        return key

    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text())
            key = data.get("api_key")
            if key:
                return key
        except (json.JSONDecodeError, OSError):
            pass

    raise RuntimeError(
        "GEMINI_API_KEY not found. Set it via:\n"
        "  export GEMINI_API_KEY=your_key\n"
        "  or run: gemini-research --setup"
    )


def get_config() -> dict:
    """Load config with defaults."""
    config = dict(DEFAULTS)
    if CONFIG_FILE.exists():
        try:
            data = json.loads(CONFIG_FILE.read_text())
            for k in DEFAULTS:
                if k in data:
                    config[k] = data[k]
        except (json.JSONDecodeError, OSError):
            pass
    return config


def save_config(api_key: str | None = None, **kwargs) -> None:
    """Save config to disk."""
    CONFIG_DIR.mkdir(parents=True, exist_ok=True)

    config = {}
    if CONFIG_FILE.exists():
        try:
            config = json.loads(CONFIG_FILE.read_text())
        except (json.JSONDecodeError, OSError):
            pass

    if api_key is not None:
        config["api_key"] = api_key
    config.update(kwargs)

    CONFIG_FILE.write_text(json.dumps(config, indent=2) + "\n")
