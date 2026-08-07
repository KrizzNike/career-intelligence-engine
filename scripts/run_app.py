"""Launch the Streamlit candidate experience from the repository root."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
subprocess.run([sys.executable, "-m", "streamlit", "run", str(ROOT / "src/app/streamlit_app.py")], check=True)
