"""Fast regression tests for the deterministic matching rules."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.ml.matching_engine import _hybrid, _overlap


def test_overlap_weights_required_skills_more_heavily():
    candidate = {1: {"sql", "python", "tableau"}}
    jobs = {10: {"sql": True, "python": True, "tableau": False}}
    names = {"sql": "SQL", "python": "Python", "tableau": "Tableau"}

    result = _overlap(1, 10, candidate, jobs, names)

    assert result.compatibility_score == 100.0
    assert result.skill_overlap_pct == 100.0
    assert result.missing_skill_count == 0
    assert result.match_method == "skill_overlap"


def test_overlap_exposes_missing_required_skills():
    result = _overlap(
        1,
        10,
        {1: {"sql"}},
        {10: {"sql": True, "python": True}},
        {"sql": "SQL", "python": "Python"},
    )

    assert result.compatibility_score == 60.0
    assert result.details["missing"] == ["Python"]
    assert result.missing_skill_count == 1


def test_hybrid_preserves_explainable_component_scores():
    overlap = _overlap(1, 10, {1: {"sql"}}, {10: {"sql": True}}, {"sql": "SQL"})
    embedding = type(overlap)(1, 10, 50.0, 100.0, 0, "embedding")

    result = _hybrid(overlap, embedding)

    assert result.compatibility_score == 70.0
    assert result.details == {"overlap_score": 100.0, "embedding_score": 50.0, "weight": 0.4}
