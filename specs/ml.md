---
spec: ml
status: draft
owns_req_ids: [REQ-ML-*, REQ-CRS-*, REQ-MAT-*]
depends_on: [database, data_engineering]
updated: 2026-08-02
---

# Machine Learning — Career Intelligence Engine

> Feature engineering, training pipeline, validation, cross-validation,
> explainability (SHAP/LIME), model registry, experiment tracking, model
> versioning, online/batch inference.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state (verified)

- **Matching** — `src/ml/matching_engine.py`: Jaccard skill-overlap (80/20
  required/preferred) · embedding cosine (`all-MiniLM-L6-v2`) · hybrid (40/60).
  Persists to `Match_Results`; CLI `scripts/run_matching.py`.
- **Scoring** — `src/ml/scoring_engine.py`: 5 explainable components (tech 35%,
  projects 25%, experience 20%, education 10%, market 10%) → `Career_Readiness`.
  Week 7, **uncommitted**; CLI `scripts/run_scoring.py`.
- **Parsers** (learned extraction, not deep ML) — `src/nlp/*`, F1 0.969 / 0.921.

## Domain coverage (to be authored one-by-one)

- Feature engineering for matching/scoring (evidence-tagged skills, role market).
- Explainability — the current scores ARE the explainable output; SHAP/LIME
  `[planned]` for any trained model (W9+).
- Model registry / experiment tracking (MLflow) — `[deferred]` (v2; versioned
  `model_version` column exists in `Career_Readiness` today).
- Online vs batch inference — current: batch scripts + DB persistence;
  online/API `[planned]` (W12 app layer).

## Authoring

Depends on [database](./database.md) (feature sources) +
[data_engineering](./data_engineering.md) (feature data). Cross-refs to:
[rag](./rag.md) (embeddings), [mlops](./mlops.md) (registry/CI),
[roadmap](./roadmap.md#w6-w7). Run the Consistency Contract before writing.
