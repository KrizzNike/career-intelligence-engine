---
spec: requirements
status: draft
owns_req_ids: [REQ-*, REQ-RES-*, REQ-JD-*, REQ-TAX-*, REQ-APP-*]
depends_on: [vision, roadmap]
updated: 2026-08-02
---

# Requirements — Career Intelligence Engine (SRS / req registry)

> **The req-ID registry.** This spec *owns* every functional and non-functional
> requirement. All other specs cite requirements by ID; none are defined twice.
> IDs are registered in [`traceability.md`](./traceability.md) as created.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Domain coverage (to be authored one-by-one)

- **Functional** — resume intelligence (`REQ-RES-*`), JD intelligence
  (`REQ-JD-*`), matching (`REQ-MAT-*`), readiness scoring (`REQ-CRS-*`),
  taxonomy (`REQ-TAX-*`), database (`REQ-DB-*`), data engineering (`REQ-DE-*`),
  ML (`REQ-ML-*`), RAG (`REQ-RAG-*`), LLM gateway (`REQ-LLM-*`), agents
  (`REQ-AGT-*`), API (`REQ-API-*`), security (`REQ-SEC-*`), MLOps (`REQ-MLO-*`),
  application (`REQ-APP-*`), portfolio (`REQ-POR-*`).
- **Non-functional** — performance, reliability, security, privacy, cost,
  maintainability, observability, compliance.

## Seed — requirements already in force (from completed weeks)

Each will be expanded into full SRS rows (ID, statement, acceptance criteria,
MoSCoW priority, status, code/test link) during authoring:

- Resume parsing pipeline, F1 ≥ 0.80 — **achieved 0.969**
  (`src/nlp/resume_parser.py`, `scripts/evaluate_parser.py`).
- JD parsing pipeline, F1 ≥ 0.80 — **achieved 0.921**
  (`src/nlp/jd_parser.py`, `scripts/evaluate_jd_parser.py`).
- 14-table 3NF schema + 5 star views, FK integrity
  (`sql/ddl/02_tables.sql`, `sql/views/star_schema.sql`, `tests/unit/test_db_init.py`).
- 3-method matching persisted to `Match_Results`
  (`src/ml/matching_engine.py`, `scripts/run_matching.py`).
- Explainable readiness scoring persisted to `Career_Readiness`
  (`src/ml/scoring_engine.py`, `scripts/run_scoring.py`) — Week 7, uncommitted.

## Authoring

Depends on: [vision](./vision.md) (targets/metrics) and
[roadmap](./roadmap.md) (status per week). When requirements.md lands,
`traceability.md` is built from it (next step). Run the Consistency Contract
(§5 of [`README.md`](./README.md)) before writing.
