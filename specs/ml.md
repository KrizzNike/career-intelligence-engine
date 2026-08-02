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

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-ML-*` (plus the functional `REQ-CRS-*` / `REQ-MAT-*` it implements);
others cited by ID (registry: [`requirements.md`](./requirements.md)).

Ground truth: `src/ml/matching_engine.py`, `src/ml/scoring_engine.py`,
`docs/week6_report.md`. Verified 2026-08-02.

---

## 1. ML philosophy — *explainable by construction*, not post-hoc

The platform's differentiator (vision §5.2) is that every number decomposes to
evidence. v1 achieves this by **construction**: the "models" are transparent
compositions of interpretable features — skill overlap, cosine similarity over
embedding vectors, weighted sub-scores — stored as columns so the explanation
*is the data* ([`database.md`](./database.md) §2.3). Post-hoc tools (SHAP/LIME)
are `[deferred]` (REQ-ML-005) because there is no opaque model to explain yet.

```mermaid
flowchart LR
    CS["Candidate_Skills\n(evidence-tagged)"] --> OV["Skill Overlap\nJaccard, 80/20"]
    JS["Job_Skills\n(required/preferred)"] --> OV
    TXT["Candidate text\n(edu+exp+proj+skills)"] --> EM["Embedding\nall-MiniLM-L6-v2"]
    JD["JD text\n(title+desc+skills)"] --> EM
    OV --> HY["Hybrid\n0.4·ov + 0.6·emb"]
    EM --> HY
    OV --> MATCH["Match_Results\ncompatibility_score"]
    EM --> MATCH
    HY --> MATCH
```

## 2. Matching engine — `[partial]` (REQ-ML-001, 003)

### 2.1 Three methods

| Method | Signal | Formula | Why |
|---|---|---|---|
| **Skill overlap** | required/preferred skills | required score 80% + preferred 20%, capped at 100 | transparent, recruiter-language |
| **Embedding** | semantic similarity | cosine(all-MiniLM-L6-v2(candidate_text), JD_text) × 100 | catches same-skill-different-words |
| **Hybrid** | both | 0.4·overlap + 0.6·embedding | robust when one signal is weak |

**Skill overlap** (`_overlap`, `matching_engine.py:63`): the JD's required
skills dominate (`rs = req_overlap/req_count × 80`), preferred contribute
20%. If a JD has no required skills, defaults protect the score. The
`MatchResult.details.missing` list is the human-readable gap — the seed of
the skill-gap story.

**Embedding** (`_embed`, `:119`): candidate text (education + experience +
projects + skills via a `GROUP_CONCAT` text assembly) vs JD text (title +
description + required skills), cosine similarity scaled to 0–100. Model
loaded **lazily once** (`_MODEL` singleton, `:83`) — the ~80MB model loads on
first use, not at import.

**Hybrid** (`_hybrid`, `:138`): weighted blend; default 40/60. Both sub-scores
are preserved in `details` for explainability.

### 2.2 Persistence

`Match_Results` rows upsert via `ON DUPLICATE KEY UPDATE` on
`(candidate_id, job_id)` — idempotent re-runs (REQ-API-001). `match_method`
records which method produced the score.

> **Known defect (from [`database.md`](./database.md) §2.4, tracked in
> [`roadmap.md`](./roadmap.md) §4.3):** the DDL enum `match_method` is
> `('tfidf','embedding','hybrid')` but `_overlap` writes `"skill_overlap"` —
> the overlap run would fail on INSERT under strict mode. REQ-ML-001 is
> `[partial]` until fixed.

### 2.3 Eval & CLI

`run_matching.py --method {skill_overlap|embedding|hybrid} --sample N` runs a
subset and prints `summarize()` stats (mean/median/min/max compat, mean
overlap, mean missing, elapsed). **No test file yet** (roadmap §4.2) — a
`tests/unit/test_matching_engine.py` is the W13 gap.

## 3. Scoring engine — `[implemented]` (REQ-ML-002), Week 7

### 3.1 The 5 explainable components

`scoring_engine.py` computes a composite readiness from five sub-scores, each
a column in `Career_Readiness` (weights match ProjectGuide exactly):

| Sub-score | Weight | Feature → Score |
|---|---|---|
| **Tech** | 35% | overlap of candidate skills with top-20 market skills for the role |
| **Projects** | 25% | project count + skills *inferred from* projects |
| **Experience** | 20% | experience-entry count (tenure proxy) |
| **Education** | 10% | masters/bachelors/any/none ladder |
| **Market** | 10% | has the top-3 most-demanded skills for the role |

```mermaid
flowchart TB
    FM["Feature model\n(cand_map: skills, inferred, counts)"] --> TECH["Tech 35%\nmarket overlap"]
    FM --> PROJ["Projects 25%\ncount + inferred skills"]
    FM --> EXP["Experience 20%\nentry count"]
    FM --> EDU["Education 10%\ndegree ladder"]
    FM --> MKT["Market 10%\ntop-3 demand"]
    TECH & PROJ & EXP & EDU & MKT --> OVR["readiness_score\nΣ weight·sub"]
    OVR --> CR["Career_Readiness\n(persisted, versioned)"]
```

### 3.2 Why this is explainable

Every sub-score traces to data: `tech` → which of the top-20 market skills you
have; `projects` → how many projects + inferred skills; `market` → whether you
have the #1/#2/#3 demanded skills. An interviewer or candidate can drill from
the composite to the exact missing skill. The explanation is **stored**, not
recomputed.

### 3.3 Feature model & persistence

`_load_data_for_scoring` builds the feature map from `Candidates`,
`Education`, `Experience`, `Projects`, `Candidate_Skills`, and a
**market model** (`role_market`: skill → frequency across `Job_Skills` per
role). Scores persist to `Career_Readiness` with `model_version` (default
`v1.0` in the dataclass; DDL default `v0.1` — a minor drift to reconcile) and
`scored_at`. `run_scoring.py` prints run stats.

> **Week-7 state:** `src/ml/scoring_engine.py` + `scripts/run_scoring.py` are
> **uncommitted** (roadmap §4.3/§5). No `test_scoring_engine.py` yet.

## 4. Feature engineering

| Feature | Source | Used by |
|---|---|---|
| Candidate skill set + evidence (explicit/inferred) | `Candidate_Skills` | matching, scoring |
| Role market demand (skill frequency per role) | `Job_Skills` | scoring (tech/market) |
| Text assembly (edu+exp+proj+skills) | `GROUP_CONCAT` view | embedding |
| Experience/project/education counts | tables | scoring proxies |
| Required vs preferred split | `Job_Skills.is_required` | matching weights |

**Proxies, flagged:** experience score uses entry *count* (no date parsing in
the DB layer) and education uses a degree-ladder heuristic — defensible v1
features, not industry-grade. Noted for refinement (REQ-ML-004).

## 5. Training, validation & cross-validation — `[deferred]` (v2)

v1 has no trained model: matching is a scoring rule, readiness is a weighted
composition, parsing is rule+NER extraction. **No training loop exists.**
When a supervised ranker or readiness regressor lands (v2), the plan is:
labeled corpus (synthetic ground truth) → train/val/test split →
cross-validation → metric gate (F1/NDCG) → MLflow registry → batch inference.
Until then the "evaluation" is parser F1 (0.969/0.921) and sanity checks on
scores (mean/median distribution).

## 6. Model registry & experiment tracking — `[deferred]` (REQ-ML-006)

No MLflow in v1. **Versioning today** is lightweight: `Career_Readiness.model_version`
column + `scored_at` time-versioning, so historical scores survive re-scoring.
v2: MLflow for runs/params/metrics/artifacts, DVC for data. Cost of deferral:
experiment history is git-hash + report-based, not queryable.

## 7. Online vs batch inference

| Mode | v1 | v2 |
|---|---|---|
| **Batch** | `run_matching.py` / `run_scoring.py` over the corpus → tables | nightly scheduled (REQ-DE-006) |
| **Online** | `[planned]` W12 — Streamlit app calls engines per candidate | REST API (REQ-API-002) |

The engines are pure functions over DB state, so online inference is a
wrapping concern (call with one candidate), not a redesign. Embedding model is
already a lazy singleton — ready for a warm server process.

## 8. Explainability roadmap

| Layer | v1 (now) | v2 |
|---|---|---|
| Matching | method + missing-skill list in `details` | NDCG-grounded ranking |
| Readiness | 5 stored sub-scores | SHAP on a trained regressor |
| Parsing | evidence tags (explicit/inferred) | span-level attribution |
| RAG | grounded citations (planned) | token-level grounding |

## 9. Cross-references

| Spec | Relation |
|---|---|
| [`database.md`](./database.md) | the tables these engines read/write |
| [`data_engineering.md`](./data_engineering.md) | the features/ETL feeding them |
| [`architecture.md`](./architecture.md) | service map + CLI contract |
| [`rag.md`](./rag.md) | embeddings shared with retrieval |
| [`mlops.md`](./mlops.md) | test gaps, CI, monitoring |
| [`roadmap.md`](./roadmap.md) | W6 matching, W7 scoring, W9+ training |
