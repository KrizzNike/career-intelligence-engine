"""Offline tests for grounded retrieval and deterministic career guidance."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from src.agents.career_advisor import advise, build_learning_plan, prioritized_gaps
from src.rag.knowledge_base import Chunk, HybridRetriever


def test_hybrid_retriever_returns_relevant_source_with_metadata():
    retriever = HybridRetriever([
        Chunk("sql", "SQL window functions help analyse ranked events.", "article", "SQL guide", "practice"),
        Chunk("python", "Python supports data analysis automation.", "article", "Python guide", "practice"),
    ])

    results = retriever.search("How can I practise SQL window functions?")

    assert results[0].id == "sql"
    assert results[0].source == "article"
    assert results[0].version == "kb_v1"


def test_gap_prioritization_keeps_market_order():
    assert prioritized_gaps({"SQL"}, ["SQL", "Python", "Power BI"]) == ["Python", "Power BI"]


def test_advisor_is_grounded_and_produces_a_sequenced_plan():
    retriever = HybridRetriever([Chunk("1", "Build portfolio evidence for skill gaps.", "article", "Guide", "evidence")])

    guidance = advise(52, "Data Analyst", {"SQL"}, ["SQL", "Python", "Power BI"], retriever)

    assert guidance.provider in {"deterministic", "ollama"}
    assert guidance.citations[0].id == "1"
    assert "Python" in guidance.summary
    assert guidance.next_steps == build_learning_plan(["Python", "Power BI"], "Data Analyst")
