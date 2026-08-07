# Helper module so every script can locate project root + load env consistently
import os
from pathlib import Path

from dotenv import load_dotenv

# Project root = parent of src/
PROJECT_ROOT = Path(__file__).resolve().parents[1]

load_dotenv(PROJECT_ROOT / ".env")


def get_env(key: str, default=None) -> str:
    """Return env var, preferring the process environment and falling back to .env."""
    val = os.environ.get(key)
    if val is None:
        return default
    return val


def path(*parts: str) -> Path:
    """Resolve a path relative to project root."""
    return PROJECT_ROOT.joinpath(*parts)
