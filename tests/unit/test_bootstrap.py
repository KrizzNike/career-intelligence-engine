from __future__ import annotations

from src.utils.bootstrap import build_bootstrap_plan


def test_bootstrap_plan_contains_expected_pipeline_steps() -> None:
    steps = build_bootstrap_plan()

    assert [step["name"] for step in steps] == [
        "database_init",
        "load_resumes",
        "parse_jobs",
        "parse_resumes",
        "run_matching",
        "run_scoring",
    ]
    assert steps[0]["script"] == "scripts/db_init.py"
    assert steps[4]["args"] == ["--method", "skill_overlap", "--sample"]
