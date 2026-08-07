from __future__ import annotations

from typing import Any


def build_bootstrap_plan() -> list[dict[str, Any]]:
    """Return the local-first bootstrap sequence used by the project."""
    return [
        {"name": "database_init", "script": "scripts/db_init.py", "args": []},
        {"name": "load_resumes", "script": "scripts/load_resumes.py", "args": []},
        {"name": "parse_jobs", "script": "scripts/parse_jds.py", "args": []},
        {"name": "parse_resumes", "script": "scripts/parse_resumes.py", "args": []},
        {"name": "run_matching", "script": "scripts/run_matching.py", "args": ["--method", "skill_overlap", "--sample"]},
        {"name": "run_scoring", "script": "scripts/run_scoring.py", "args": []},
    ]
