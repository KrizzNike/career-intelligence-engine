"""Run the lightweight HTTP app that serves frontend-ready JSON endpoints."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.app.simple_app import run


if __name__ == "__main__":
    run()
