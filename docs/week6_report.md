# Week 6 — Candidate-Job Matching Engine

> **Status: COMPLETE.** Engine built with 3 methods (Skill Overlap, Embedding, Hybrid).
> Processed candidates and jobs, persisting results to `Match_Results`.

## 1. Objective
Compare candidate profiles against job requirements to generate:
- Compatibility score (0-100)
- Skill overlap percentage
- Missing skill count
- Match method used

## 2. Architecture
The matching engine (`src/ml/matching_engine.py`) provides three methods:
1. **Skill Overlap (Baseline)**: Set-based Jaccard similarity. Heavily weights required skills (80%) vs preferred (20%).
2. **Embedding (Semantic)**: Uses `all-MiniLM-L6-v2` SentenceTransformer to compute cosine similarity between candidate text (education + experience + projects + skills) and JD text (description + required skills).
3. **Hybrid**: Weighted combination of both (default: 40% overlap, 60% embedding).

## 3. Results
Results are persisted to the `Match_Results` MySQL table.
The `run_matching.py` CLI orchestrates the batch scoring.

Files Delivered:
- `src/ml/matching_engine.py` — Core logic + MySQL persistence
- `scripts/run_matching.py` — CLI runner
- `docs/week6_report.md` — This report