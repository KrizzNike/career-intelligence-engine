"""Minimal production-ready API for the Career Intelligence Engine."""
from __future__ import annotations

from typing import Any

from fastapi import FastAPI, HTTPException

from src.app.services import candidate_guidance, candidate_snapshot, list_candidates

app = FastAPI(title="Career Intelligence Engine API", version="1.0.0")


@app.get("/health")
def health() -> dict[str, Any]:
    return {"status": "ok"}


@app.get("/candidates")
def candidates() -> list[dict[str, Any]]:
    rows = list_candidates()
    return [
        {"id": candidate_id, "name": name, "role": role}
        for candidate_id, name, role in rows
    ]


@app.get("/candidates/{candidate_id}")
def candidate_detail(candidate_id: int) -> dict[str, Any]:
    try:
        snapshot = candidate_snapshot(candidate_id)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc

    guidance = candidate_guidance(snapshot)
    return {
        "id": snapshot.candidate_id,
        "name": snapshot.name,
        "role": snapshot.role,
        "readiness": snapshot.readiness,
        "components": snapshot.components,
        "skills": sorted(snapshot.skills),
        "market_skills": snapshot.market_skills,
        "guidance": {
            "summary": guidance.summary,
            "next_steps": guidance.next_steps,
            "provider": guidance.provider,
            "citations": [
                {"title": c.title, "section": c.section, "text": c.text}
                for c in guidance.citations
            ],
        },
    }
