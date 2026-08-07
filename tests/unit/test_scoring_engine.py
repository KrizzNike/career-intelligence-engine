"""Unit tests for the Week 7 explainable readiness-scoring rules.

The scoring functions are deliberately tested without MySQL so the component
weights and boundary behaviour remain reliable in every environment.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.ml import scoring_engine
from src.ml.scoring_engine import _score_candidate  # noqa: E402


class _QueryAwareCursor:
    """Tiny cursor stub that fails on the old Projects.title query."""

    def __init__(self) -> None:
        self._queries: list[str] = []

    def execute(self, query: str, params: object | None = None) -> None:
        self._queries.append(query)
        if query == "SELECT candidate_id, title FROM Projects":
            raise AssertionError("Projects should be loaded via the name column")

    def fetchall(self) -> list[dict]:
        last_query = self._queries[-1]
        if last_query == "SELECT id, target_role_id FROM Candidates":
            return [{"id": 1, "target_role_id": "data_analyst"}]
        if last_query == "SELECT candidate_id, degree FROM Education":
            return []
        if last_query == "SELECT candidate_id, title FROM Experience":
            return []
        if last_query == "SELECT candidate_id, skill_id, evidence FROM Candidate_Skills":
            return []
        if "FROM Job_Postings" in last_query:
            return []
        raise AssertionError(f"Unexpected query: {last_query}")

    def close(self) -> None:
        return None


class _DummyConnection:
    def __init__(self) -> None:
        self.cursor_obj = _QueryAwareCursor()

    def cursor(self, dictionary: bool = False):
        return self.cursor_obj

    def commit(self) -> None:
        return None

    def close(self) -> None:
        return None


def _features(**overrides: object) -> dict:
    """Return a complete, minimal candidate feature record."""
    features = {
        "target_role_id": "data_analyst",
        "edu_count": 0,
        "has_bachelors": False,
        "has_masters": False,
        "exp_count": 0,
        "proj_count": 0,
        "skills": set(),
        "inferred_skills": set(),
    }
    features.update(overrides)
    return features


ROLE_MARKET = {
    "data_analyst": {"sql": 10, "python": 9, "power_bi": 8, "excel": 7}
}


def test_score_uses_documented_component_weights():
    score = _score_candidate(
        7,
        _features(
            has_bachelors=True,
            edu_count=1,
            exp_count=2,
            proj_count=2,
            skills={"sql", "python"},
            inferred_skills={"sql"},
        ),
        ROLE_MARKET,
    )

    assert score.tech_score == 60.0
    assert score.projects_score == 60.0
    assert score.experience_score == 70.0
    assert score.education_score == 85.0
    assert score.market_score == pytest.approx(83.2)
    assert score.readiness_score == pytest.approx(66.82)


def test_scores_are_capped_at_100():
    market = {"data_analyst": {f"skill_{i}": 100 - i for i in range(20)}}
    score = _score_candidate(
        1,
        _features(
            has_masters=True,
            edu_count=1,
            exp_count=10,
            proj_count=10,
            skills=set(market["data_analyst"]),
            inferred_skills={"skill_0", "skill_1", "skill_2"},
        ),
        market,
    )

    assert score.tech_score == 100.0
    assert score.projects_score == 100.0
    assert score.experience_score == 100.0
    assert score.education_score == 100.0
    assert score.market_score == pytest.approx(99.8)
    assert score.readiness_score == pytest.approx(99.98)


def test_missing_market_data_uses_safe_technical_fallback():
    score = _score_candidate(1, _features(), {})

    assert score.tech_score == 70.0
    assert score.market_score == 50.0
    assert score.readiness_score == 33.5


@pytest.mark.parametrize(
    ("education", "expected"),
    [
        ({"has_masters": True, "has_bachelors": True, "edu_count": 1}, 100.0),
        ({"has_bachelors": True, "edu_count": 1}, 85.0),
        ({"edu_count": 1}, 60.0),
        ({}, 40.0),
    ],
)
def test_education_ladder(education: dict, expected: float):
    assert _score_candidate(1, _features(**education), {}).education_score == expected


def test_model_version_is_explicit_and_current():
    assert _score_candidate(1, _features(), {}).model_version == "v1.0"
