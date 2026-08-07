"""Run the local bootstrap pipeline for the Career Intelligence Engine."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.utils.bootstrap import build_bootstrap_plan


def main() -> int:
    plan = build_bootstrap_plan()
    for step in plan:
        script = ROOT / step["script"]
        if not script.exists():
            print(f"[bootstrap] missing script: {script}")
            return 1
        cmd = [sys.executable, str(script), *step["args"]]
        print(f"[bootstrap] running: {' '.join(cmd)}")
        result = subprocess.run(cmd, cwd=ROOT)
        if result.returncode != 0:
            print(f"[bootstrap] failed at {step['name']}")
            return result.returncode
    print("[bootstrap] pipeline completed successfully")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
