---
spec: mlops
status: draft
owns_req_ids: [REQ-MLO-*]
depends_on: [everything]
updated: 2026-08-02
---

# MLOps — Career Intelligence Engine

> Docker, Docker Compose, GitHub Actions, CI/CD, MLflow, DVC, test pyramid,
> deployment, monitoring, rollback. Also the **monitoring dashboards** spec:
> API, DB, LLM, RAG, ML, business KPIs, user analytics, cost, latency, failures.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state (verified)

- **Testing `[implemented]`** — ~62 unit tests across 7 files (`tests/unit/`);
  DB tests skip when MySQL is down; parser test module-skips when synthetic
  data absent. **No pytest.ini, no ruff/mypy config, no pre-commit.**
- **CI/CD `[planned]`** — none yet (W13–16).
- **Docker `[planned]`** — none yet (W16).
- **MLflow/DVC `[deferred]`** — v2; `model_version` column exists in
  `Career_Readiness` for lightweight versioning today.
- **Monitoring `[planned]`** — Power BI dashboards (W8) + app observability (W12+).

## Domain coverage (to be authored one-by-one)

- Containerization: Dockerfile(s) + docker-compose (MySQL + app + optional Ollama).
- CI/CD: GitHub Actions (lint → test → build), branch strategy, rollback.
- Experiment tracking / model registry (MLflow) + data versioning (DVC) — v2.
- Test pyramid audit + missing suites (`test_matching_engine.py`,
  `test_scoring_engine.py`, LLM/prompt/security/load tests).
- Monitoring dashboards: API, DB, LLM, RAG, ML, business KPIs, user analytics,
  cost, latency, failures.

## Authoring

Depends on every other spec (it consumes them). Cross-refs to:
[roadmap](./roadmap.md#phase-4), [portfolio](./portfolio.md), [security](./security.md).
Run the Consistency Contract before writing.
