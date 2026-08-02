---
spec: architecture
status: draft
owns_req_ids: [REQ-API-*]
depends_on: [requirements]
updated: 2026-08-02
---

# Architecture — Career Intelligence Engine

> System, component, deployment, and sequence views (Mermaid), service design,
> folder structure, API design, and engineering standards. This is the hub:
> [`database.md`](./database.md), [`ml.md`](./ml.md), [`rag.md`](./rag.md),
> [`llm_gateway.md`](./llm_gateway.md), [`agents.md`](./agents.md),
> [`security.md`](./security.md), [`mlops.md`](./mlops.md) all cite it.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-API-*`; others referenced by ID (registry: [`requirements.md`](./requirements.md)).

---

## 1. Context diagram (C1)

```mermaid
flowchart LR
    Cand["👤 Candidate\n(fresh grad / early-career)"] -->|"uploads resume (PDF/DOCX)"| UI["Candidate UI\n(Streamlit) — planned"]
    UI -->|"readiness + gaps + plan"| Cand
    Admin["👥 Analyst / Admin\n(v2)"] -->|"queries"| BI["Power BI\ndashboards"]
    BI -->|"reads star views"| DB[(MySQL 8)]

    subgraph CIE["Career Intelligence Engine"]
        direction TB
        ING["Data Ingestion\n(synthetic + ETL)"]
        PARSE["Parsing Engines\n(Resume + JD)"]
        ML["ML Engines\n(Matching + Scoring)"]
        RAG["RAG + LLM\n(planned)"]
    end

    Cand -.->|"v2 direct"| ING
    DATA["Data sources\n(resumes, JDs, taxonomy)"] --> ING
    ING --> PARSE --> ML --> DB
    ML --> UI
    RAG --> UI
    RAG -.->|"Ollama local"| LLM["Ollama\n(planned)"]
    BI <--> DB
```

**Why this shape:** the pipeline is **data → parse → score → present**, with
analytics views as the read side. The LLM/RAG layer is **additive** — the core
analytics works without it (a deliberate design: LLM adds guidance, never the
numbers).

---

## 2. Container diagram (C2)

```mermaid
flowchart TB
    subgraph CLI["CLI / Batch (implemented)"]
        SCR["scripts/*.py\n(13 CLIs)"]
        EVAL["evaluate_parser.py\nevaluate_jd_parser.py"]
    end
    subgraph SRC["Python src/ (implemented)"]
        DI["data_ingestion"]
        PRE["preprocessing"]
        NLP["nlp"]
        MLM["ml"]
        RAG["rag (stub)"]
        APP["app (stub)"]
    end
    subgraph DATASTORE["MySQL 8 (implemented)"]
        OPS["Operational 3NF\n(14 tables)"]
        VIEWS["Analytics views\n(5 star views)"]
    end
    SCR --> SRC
    SRC --> DATASTORE
    EVAL -->|"F1 metrics"| SRC
    NLP --> MLM
    DATA["data/\n(raw, processed, taxonomy)"] --> DI
```

**Containers today:** Python 3.11 packages (`src/*`), MySQL 8, `data/` filesystem,
CLI entry points. **Planned containers:** Streamlit app (W12), Ollama + Chroma
(W9–10), Docker images (W16). `src/rag`, `src/app` are empty stubs.

---

## 3. Component diagram (C3) — the implemented engine

```mermaid
flowchart TB
    subgraph RES["Resume Intelligence [implemented]"]
        RL["resume_loader\nPyMuPDF + python-docx"] --> CL["clean_text"]
        CL --> SS["section_segmenter"]
        SS --> RP["resume_parser\nNER + regex"]
        RP --> SM["skill_matcher\nSkillIndex + aliases"]
        SM --> RPER["resume_persistence"]
    end
    subgraph JD["JD Intelligence [implemented]"]
        JL["jd_loader"] --> CL2["clean_text (reused)"]
        CL2 --> JP["jd_parser\nheader + years + seniority + role"]
        JP --> SM2["skill_matcher (reused)"]
        SM2 --> JPER["jd_persistence"]
    end
    subgraph ML["ML Engines [implemented]"]
        ME["matching_engine\noverlap + embedding + hybrid"] --> MR["Match_Results"]
        SE["scoring_engine\n5-component readiness"] --> CR["Career_Readiness"]
    end
    RPER --> DB[(MySQL)]
    JPER --> DB
    ME --> DB
    SE --> DB
    SM --> DB
    SM2 --> DB
```

**Key reuse (a deliberate, testable property):** `clean_text`, `skill_matcher`,
and the persistence pattern are shared by the Resume and JD pipelines **unchanged**
(docs/week5_report.md §2). Zero duplication across the two parsers.

---

## 4. Deployment diagram (C4, v1 target)

```mermaid
flowchart TB
    subgraph DEV["Developer machine / single host"]
        subgraph COMPOSE["docker-compose (W16, planned)"]
            MYSQL["MySQL 8\ncontainer"]
            APP["Streamlit app\ncontainer (W12)"]
            OLLAMA["Ollama\ncontainer (W9, optional)"]
        end
        PY["Python 3.11 venv\nsrc/ + scripts/"]
        DATA["data/ volume"]
        BI["Power BI Desktop\n(import mode)"]
    end
    MYSQL -->|"3306"| PY
    PY --> DATA
    BI -->|"MySQL connector"| MYSQL
    APP --> MYSQL
    OLLAMA -->|"11434"| APP
```

**Current deployment is simpler:** bare-metal venv + local MySQL + Power BI
import mode. The compose file is the v1 ceiling (no cloud, no K8s — `[deferred]`
in [`mlops.md`](./mlops.md)). This single-host topology keeps cost at $0
(REQ-NFR-001).

---

## 5. Sequence diagram — candidate readiness (target, W12)

```mermaid
sequenceDiagram
    actor C as Candidate
    participant UI as Streamlit app
    participant RP as Resume pipeline
    participant ME as Matching engine
    participant SE as Scoring engine
    participant DB as MySQL
    participant RAG as RAG + Agent (planned)

    C->>UI: upload resume (PDF)
    UI->>RP: parse + persist
    RP-->>DB: Candidates/Resumes/Skills
    UI->>ME: score vs target roles
    ME-->>DB: Match_Results
    UI->>SE: compute readiness
    SE-->>DB: Career_Readiness
    UI->>RAG: "why is my readiness low?"
    RAG-->>DB: pull gaps + market skills
    RAG-->>UI: grounded, cited explanation
    UI-->>C: readiness + gaps + learning plan
```

---

## 6. Service design

| Service | Owner (src/) | Status | Req IDs |
|---|---|---|---|
| Resume Intelligence | `nlp/resume_parser.py` + `preprocessing/*` | `[implemented]` | REQ-RES-001…007 |
| JD Intelligence | `nlp/jd_parser.py` + `preprocessing/*` | `[implemented]` | REQ-JD-001…006 |
| Skill Taxonomy | `data/taxonomy/` + `scripts/validate_taxonomy.py` | `[implemented]` | REQ-TAX-001…004 |
| Matching Engine | `ml/matching_engine.py` | `[implemented]` | REQ-ML-001, 003 |
| Scoring Engine | `ml/scoring_engine.py` | `[implemented]` (W7, uncommitted) | REQ-ML-002 |
| RAG (planned) | `rag/` (stub) | `[planned]` W10 | REQ-RAG-* |
| LLM Gateway (planned) | `rag/` or `llm/` (new) | `[planned]` W9–11 | REQ-LLM-* |
| Agents (planned) | `agents/` (new) | `[planned]` W11 | REQ-AGT-* |
| App (planned) | `app/` (stub) | `[planned]` W12 | REQ-APP-001 |

---

## 7. Folder structure (actual repo, mapped)

```
career-intelligence-engine/
├── data/                    raw/{resumes,jobs}, processed/, taxonomy/, knowledge_base/
├── src/
│   ├── data_ingestion/      resume_loader, jd_loader, synthetic_*, load_resumes_to_db
│   ├── preprocessing/       clean_text, section_segmenter, scrub_pii
│   ├── nlp/                 resume_parser, jd_parser, skill_matcher, *_persistence
│   ├── ml/                  matching_engine, scoring_engine
│   ├── rag/                 __init__ (stub — W10)
│   ├── app/                 __init__ (stub — W12)
│   ├── utils/               __init__ (stub)
│   └── config.py            PROJECT_ROOT + get_env + path
├── sql/                     ddl/, dml/, views/, validation/
├── scripts/                 db_init, generate_synthetic_*, load_resumes, parse_*,
│                            evaluate_*, run_matching, run_scoring, smoke_test, taxonomy_*
├── tests/                   conftest.py, unit/ (7 files), data/, models/
├── docs/                    architecture (W15), data_model, parser_design, week*_report
├── specs/                   ← this tree
├── dashboards/powerbi/      (empty — W8)
├── config/                  (empty — .gitkeep)
├── assets/diagrams/         (empty — W15)
├── requirements.txt, requirements-ml.txt, .env.example, .gitignore, README.md
```

**Convention:** final logic lives in `src/`; `scripts/` are thin CLIs;
`notebooks/` (removed from active tree) were exploratory only. `config.py`
is the single path/env helper (`get_env`, `path`).

---

## 8. API design

### 8.1 Batch / CLI contract — `[implemented]` (REQ-API-001)

Today the "API" is the 13 CLIs under `scripts/`. They share a pattern:

```
python scripts/<op>.py [--flag value]...
```

| Script | Operation | Writes to |
|---|---|---|
| `db_init.py` | idempotent DDL → seed → views | MySQL |
| `generate_synthetic_resumes.py` | 600 PDF/DOCX/JSON | `data/raw/resumes/synthetic/` |
| `generate_synthetic_jds.py` | 300 TXT/JSON | `data/raw/jobs/synthetic/` |
| `load_resumes.py` | ETL labels → tables | Candidates/Resumes/Candidate_Skills |
| `parse_resumes.py` | pipeline over pending resumes | + Education/Experience/... |
| `parse_jds.py` | pipeline over JD text | Job_Postings/Job_Skills |
| `evaluate_parser.py` / `evaluate_jd_parser.py` | F1 vs ground truth | stdout |
| `run_matching.py` | 3-method matching | Match_Results |
| `run_scoring.py` | 5-component readiness | Career_Readiness |
| `smoke_test.py` | env/deps/DB check (`--check-db`) | stdout |
| `taxonomy_to_sql.py` | YAML → INSERT | stdout → `sql/dml/` |
| `validate_taxonomy.py` | hierarchy/alias rules | stdout |

**Convention:** every script locates root via `sys.path.insert` + `Path(__file__)`,
loads env via `src.config`, and prints a small summary. Exit codes: 0 success,
non-zero failure (smoke_test asserts 5 OK lines).

### 8.2 REST / HTTP surface — `[planned]` (REQ-API-002, W12)

Designed, not yet built (app is W12). When the Streamlit app lands it needs a
thin service boundary:

| Method | Path | Purpose | Auth (v2) |
|---|---|---|---|
| `POST` | `/resumes` | upload + parse | Bearer |
| `GET` | `/candidates/{id}/readiness` | readiness breakdown | Bearer |
| `GET` | `/candidates/{id}/matches` | top-fit roles | Bearer |
| `GET` | `/candidates/{id}/gaps` | skill gaps | Bearer |
| `GET` | `/jobs/{id}` | job profile | Bearer |

Frameworks `[planned]` (FastAPI preferred for pydantic+v2 concurrency; Flask
acceptable). Full contract documented here when built.

---

## 9. Engineering standards

### 9.1 Coding standards — `[partial]`
- **`[implemented]`** — SQL conventions documented (utf8mb4, BIGINT PK, UTC
  `DATETIME(3)`, `DECIMAL(5,2)` scores, snake_case, `is_*`/`has_*` booleans):
  `sql/ddl/02_tables.sql` header. Docstring-on-every-module convention honored
  across `src/`.
- **`[planned]`** — Python style enforcement. `ruff==0.7.4` + `mypy==1.13.0`
  are pinned in `requirements.txt` but **unconfigured** (no `ruff.toml`,
  `mypy.ini`, `pyproject.toml`, `.editorconfig`, pre-commit). Target (W13,
  REQ-MLO-004): `ruff check` + `ruff format` + `mypy src/` in CI.
- Adopt: type hints on all public signatures, dataclasses for records
  (`ReadinessScore` in `scoring_engine.py` is the model), no magic strings for
  statuses/enums where a constant reads better.

### 9.2 Error handling standards — `[implemented]` (localized)
- **Fail loudly at boundaries, degrade gracefully inside.**
- CLI scripts print a summary and exit non-zero on hard failure; parsers apply
  per-field fallbacks (name: NER → first-line heuristic; education: strict →
  loose regex; skills: unmatched silently skipped) rather than aborting a file.
- DB layer: `pytest.skip("MySQL not available...")` in `tests/conftest.py` —
  tests degrade when the DB is down instead of exploding.
- `[planned]` (W13): structured exception hierarchy in `src/errors.py`, a
  `retry` policy for I/O, and a global error-report contract (request ID →
  log line → user message).

### 9.3 Logging standards — `[partial]`
- `loguru==0.7.2` pinned; used in a few places. **`[planned]`**: central
  `src/logging_config.py`, per-module loggers, structured key=value lines,
  redaction of PII at the sink (ties to REQ-SEC-001), correlation via run ID.

### 9.4 Configuration management — `[implemented]`
- `.env` + `.env.example` contract (DB_*, APP_ENV, LOG_LEVEL, OLLAMA_*,
  path vars). `src/config.py` (`get_env`, `path`) is the only read point;
  callers `load_dotenv(PROJECT_ROOT / '.env')`. Pydantic-settings is pinned
  for a future typed settings model.

### 9.5 Secrets management — `[partial]` (REQ-SEC-002)
- `.env` gitignored; `.env.example` is the template. **`[deferred]` (v2):**
  secrets manager (env-injected in CI, K8s secrets or cloud vault in cloud
  deployment). No secrets ever committed — `.gitignore` enforces.

---

## 10. Cross-references

| Spec | Relation |
|---|---|
| [`requirements.md`](./requirements.md) | req registry this spec cites (REQ-API-*) |
| [`database.md`](./database.md) | schema behind §3, §6 |
| [`ml.md`](./ml.md) | matching/scoring engines behind §3, §6 |
| [`rag.md`](./rag.md) | additive layer behind §1, §5 |
| [`llm_gateway.md`](./llm_gateway.md) | provider layer behind §1 |
| [`agents.md`](./agents.md) | orchestration behind §5 |
| [`security.md`](./security.md) | auth/injection/standards interplay |
| [`mlops.md`](./mlops.md) | CI/Docker/deploy behind §4, §9 |
| [`roadmap.md`](./roadmap.md) | W12 app, W15 docs, W16 deploy |
