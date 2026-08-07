"""
CLI: run Career Readiness Scoring.

Usage:
    python scripts/run_scoring.py
"""
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from src.ml.scoring_engine import run_scoring

def main():
    print("[init] Running Career Readiness Scoring...")
    res = run_scoring()
    print("\n=== Career Readiness Scoring ===")
    for k, v in res.items():
        print(f"  {k:20s} {v}")

if __name__ == "__main__":
    main()