---
spec: mlops
status: draft
owns_req_ids: [REQ-MLO-*]
depends_on: [everything]
updated: 2026-08-02
---

# MLOps — Career Intelligence Engine

> Docker, Docker Compose, GitHub Actions, CI/CD, MLflow, DVC, test pyramid,
> deployment, monitoring, rollback. Also the **monitoring dashboards** spec
> (API, DB, LLM, RAG, ML, business KPIs, user analytics, cost, latency,
> failures).

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-MLO-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

Ground truth: `tests/unit/` (7 files), `tests/conftest.py`,
`requirements.txt` (ruff/mypy pinned), `.gitignore`. Verified 2026-08-02.

---

## 1. Test pyramid — `[implemented]` core, `[planned]` depth (REQ-MLO-001)

```mermaid
flowchart TB
    subgraph PYRAMID["Test pyramid (v1 → v2)"]
        UNIT["Unit — 7 files, ~62 tests [implemented]"]
        INT["Integration — DB + pipeline [partial]"]
        API["API/CLI contract [planned]"]
        LLM["LLM/prompt eval [planned] W13"]
        LOAD["Load/perf [planned] W13"]
        SEC["Security tests [planned] W13"]
    end
    UNIT --> INT --> API
    INT --> LLM
    INT --> LOAD
    INT --> SEC
```

### 1.1 Current suites (verified)

| Suite | Covers | Mode |
|---|---|---|
| `test_taxonomy.py` | `skill_taxonomy.yaml` + `validate_taxonomy.py` rules | fixture (no DB) |
| `test_synthetic_resume.py` | generator determinism, role balance, skill validity, PII | fixture |
| `test_resume_parser.py` | PDF/DOCX parity + extraction | fixture; module-skips if synthetic data absent |
| `test_skill_matcher.py` | alias, word-boundary, evidence | DB (skips if MySQL down) |
| `test_jd_parser.py` | JD generator + parser | DB |
| `test_db_init.py` | 14 tables + 5 views + taxonomy seed + FK integrity | DB |
| `test_load_resumes.py` | ETL idempotency + referential consistency | DB |

**DB degradation is deliberate:** `tests/conftest.py` skips DB suites when
MySQL is unreachable — tests degrade gracefully instead of exploding
([`architecture.md`](./architecture.md) §9.2).

### 1.2 Gaps (tracked in [`roadmap.md`](./roadmap.md) §4)

| Gap | Week |
|---|---|
| **No `test_matching_engine.py`** (W6 engine untested) | 13 |
| **No `test_scoring_engine.py`** (W7 engine untested) | 13 |
| **No LLM/prompt/load/security suites** | 13 |
| **No pytest.ini** (markers, DB-skip config centralized) | 13 |
| **ruff/mypy pinned but unconfigured** — no `ruff.toml`/`mypy.ini`/`pyproject.toml`/`.editorconfig`/pre-commit | 13 |

## 2. CI/CD — GitHub Actions — `[planned]` (REQ-MLO-002) W13

```yaml
name: ci
on: [push, pull_request]
jobs:
  lint:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r requirements.txt
      - run: ruff check src/ tests/        # REQ-MLO-004
      - run: ruff format --check src/ tests/
      - run: mypy src/                      # REQ-MLO-004
  test:
    needs: lint
    services:
      mysql:
        image: mysql:8
        env: { MYSQL_ROOT_PASSWORD: test, MYSQL_DATABASE: career_intelligence }
        ports: ["3306:3306"]
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-python@v5
        with: { python-version: "3.11" }
      - run: pip install -r requirements.txt -r requirements-ml.txt
      - run: python -m spacy download en_core_web_md
      - run: python scripts/db_init.py        # schema + seed + views
      - run: pytest -v --cov=src --cov-report=term-missing
```

**Why this shape:** the CI *mirrors the local contract* (`db_init` → tests) so
a green CI means the exact local recipe works — and the MySQL service container
exercises the real DB tests (they skip locally when MySQL is down). ML deps are
split (`requirements-ml.txt`) so lint is fast and only the test job pulls torch.

## 3. Docker — `[planned]` (REQ-MLO-003) W16

| Container | Image | Role |
|---|---|---|
| `db` | `mysql:8` | the operational + analytics DB |
| `app` | python:3.11-slim + src | Streamlit app (W12) |
| `ollama` | `ollama/ollama` | local LLM (optional, W9) |

**docker-compose** (v1 ceiling — single host, no cloud/K8s):

```yaml
services:
  db:
    image: mysql:8
    environment: { MYSQL_ROOT_PASSWORD: "${DB_PASSWORD}", MYSQL_DATABASE: career_intelligence }
    volumes: [mysql_data:/var/lib/mysql]
  app:
    build: .
    depends_on: [db]
    ports: ["8501:8501"]
    env_file: .env
  ollama:
    image: ollama/ollama
    ports: ["11434:11434"]
```

**Why compose and not K8s:** the deployment is one user on one host. Kubernetes
solves multi-node orchestration that does not exist here; compose captures the
portable single-host story at ~zero cost (REQ-NFR-001). Cloud/K8s is
`[deferred]` v2 — the compose file is the honest ceiling.

## 4. Model registry & data versioning — `[deferred]` (REQ-ML-006)

- **MLflow:** v2. v1 versions via `Career_Readiness.model_version` +
  `scored_at` ([`ml.md`](./ml.md) §6) — no registry needed until a trained
  model exists.
- **DVC:** v2, for real corpora once they land. The `_manifest.csv` +
  taxonomy versioning is the lightweight v1 equivalent
  ([`data_engineering.md`](./data_engineering.md) §4).

## 5. Deployment & rollback

| Environment | Deploy | Rollback |
|---|---|---|
| **Local (v1)** | `db_init` → load → parse → match → score → app | idempotent re-runs; `DROP + CREATE` DDL |
| **Docker (W16)** | compose up | image tag pin + `compose down` |
| **Cloud (v2)** | CI build → artifact → deploy | blue-green / image rollback |

**Why rollback is safe today:** every pipeline stage is idempotent
([`data_engineering.md`](./data_engineering.md) §3), so "rollback" is
re-running the prior stage — no migration machinery needed at v1 scale.
Schema migrations (Alembic/Flyway) are `[deferred]` (REQ-DE-007).

## 6. Monitoring dashboards — `[planned]` (REQ-MLO-005)

### 6.1 The dashboard family

| Dashboard | Signals | Source | Status |
|---|---|---|---|
| **BI / Business KPIs** | readiness by role, skill-gap heatmap, candidate distribution, role demand | star views (REQ-DB-002) | `[planned]` W8 (Power BI) |
| **ML** | match-score distribution, method mix, readiness trend, model_version | Match_Results/Career_Readiness | `[planned]` |
| **Database** | row counts, index health, query latency | `sql/validation/` | `[partial]` |
| **LLM** | latency p50/p95, error rate, token usage, hallucination flags | gateway telemetry (W11) | `[planned]` |
| **RAG** | retrieval recall, faithfulness, cache hit rate | eval harness (W10) | `[planned]` |
| **API** | request rate, latency, error rate, request_id correlation | CLI/API logs | `[planned]` |
| **Cost / User analytics** | token cost, session completion | ledger + app telemetry | `[deferred]` |

### 6.2 The one dashboard that exists today

Power BI over the star views is the **first real dashboard** (REQ-APP-002),
and it doubles as the business-KPI layer — the fact grain
*(candidate, skill, role, date)* answers readiness-by-role and skill-gap
questions in one table ([`database.md`](./database.md) §6). The ops dashboards
(LLM/RAG/API) land with the gateway telemetry (W11) and are `[planned]`.

### 6.3 Latency & failure SLIs

| Signal | Target | Where |
|---|---|---|
| Parse batch (600 resumes) | minutes, not hours | `scripts/evaluate_parser.py` |
| RAG grounded answer p95 | < 2s ([`rag.md`](./rag.md) §10) | eval harness |
| DB validation | V1–V7 pass | `sql/validation/` |
| Unit suite runtime | < 5 min | CI |

## 7. Security tests — `[planned]` (REQ-MLO-006, W13)

- **Prompt-injection corpus** — hostile resume/JD chunks must not change agent
  behavior (REQ-SEC-003).
- **PII leak regression** — scrubber test asserts no raw PII survives.
- **Auth tests (v2)** — JWT/RBAC matrix.
- Wired into CI as a separate job (injection tests can be slow).

## 8. Build steps

| Step | Deliverable | Gate |
|---|---|---|
| W13 | `test_matching_engine.py` + `test_scoring_engine.py` | both green |
| W13 | pytest.ini + ruff/mypy config + pre-commit | CI lint passes |
| W13 | GitHub Actions (lint → test with MySQL service) | CI green on push |
| W13 | LLM/prompt/security test suites | eval-set green |
| W16 | Dockerfile + docker-compose | compose up serves app + DB |
| W8→W16 | dashboard family rollout | each answers its questions |

## 9. Cross-references

| Spec | Relation |
|---|---|
| [`ml.md`](./ml.md) | engines needing tests (gaps) + versioning |
| [`rag.md`](./rag.md) | eval harness + RAG monitoring |
| [`llm_gateway.md`](./llm_gateway.md) | LLM telemetry + token ledger |
| [`security.md`](./security.md) | security test suite |
| [`data_engineering.md`](./data_engineering.md) | idempotency enabling rollback |
| [`database.md`](./database.md) | star views powering the BI dashboard |
| [`portfolio.md`](./portfolio.md) | the deploy story for interviews |
| [`roadmap.md`](./roadmap.md) | W13 testing, W16 deploy |
