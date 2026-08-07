"""Run the production-ready FastAPI service."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

import uvicorn

from src.app.api import app


if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
