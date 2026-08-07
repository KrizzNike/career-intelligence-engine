"""Deterministic career-advisor and learning-plan orchestration."""
from __future__ import annotations

from dataclasses import dataclass

from src.rag.gateway import generate
from src.rag.knowledge_base import Chunk, HybridRetriever


@dataclass(frozen=True)
class Guidance:
    summary: str
    next_steps: list[str]
    citations: list[Chunk]
    provider: str


def prioritized_gaps(candidate_skills: set[str], market_skills: list[str], limit: int = 3) -> list[str]:
    """Return high-demand skills the candidate does not yet demonstrate."""
    known = {skill.lower() for skill in candidate_skills}
    return [skill for skill in market_skills if skill.lower() not in known][:limit]


def build_learning_plan(gaps: list[str], role: str) -> list[str]:
    if not gaps:
        return ["Strengthen your portfolio with one end-to-end project aligned to your target role."]
    plan: list[str] = []
    for index, skill in enumerate(gaps, start=1):
        plan.append(f"Week {index}: learn and practise {skill} with one focused exercise.")
    plan.append(f"Week {len(gaps) + 1}: publish a {role} project that uses {', '.join(gaps)}.")
    return plan


def advise(
    readiness: float,
    role: str,
    candidate_skills: set[str],
    market_skills: list[str],
    retriever: HybridRetriever | None = None,
) -> Guidance:
    retriever = retriever or HybridRetriever()
    gaps = prioritized_gaps(candidate_skills, market_skills)
    citations = retriever.search(
        f"{role} {' '.join(gaps)} career roadmap portfolio evidence learning plan"
    )
    steps = build_learning_plan(gaps, role)
    gap_text = ", ".join(gaps) if gaps else "portfolio depth and interview practice"
    fallback = (
        f"Your readiness score for {role} is {readiness:.0f}/100. "
        f"Prioritise {gap_text}; these are the highest-demand skills not yet evidenced in your profile."
    )
    context = "\n".join(f"[{i}] {chunk.text}" for i, chunk in enumerate(citations, start=1))
    result = generate(
        "You are a career advisor. Use only the supplied score, gaps, and context. "
        "Do not invent facts. Keep the answer concise and cite sources as [n].\n"
        f"Score: {readiness:.0f}/100\nRole: {role}\nGaps: {gap_text}\nContext:\n{context}",
        fallback,
    )
    return Guidance(result.text, steps, citations, result.provider)
