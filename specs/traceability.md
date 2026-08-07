---
spec: traceability
status: draft
owns_req_ids: []
depends_on: [requirements]
updated: 2026-08-02
---

# Traceability Matrix — Career Intelligence Engine

> The Requirements Traceability Matrix: every `REQ-*` ID ↔ **home spec** ↔
> **status** ↔ **code/test path** ↔ **week**. Source of truth:
> [`requirements.md`](./requirements.md). Full design detail lives in each
> home spec.

**Status:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`.

## 1. Functional requirements

| REQ-ID | Requirement | Home spec | Status | Code / test path | Week |
|---|---|---|---|---|---|
| REQ-RES-001 | Resume multi-format ingestion | requirements | `[implemented]` | `src/data_ingestion/resume_loader.py` · `tests/unit/test_resume_parser.py` | 4 |
| REQ-RES-002 | Text cleaning pipeline | requirements | `[implemented]` | `src/preprocessing/clean_text.py` | 4 |
| REQ-RES-003 | Section segmentation | requirements | `[implemented]` | `src/preprocessing/section_segmenter.py` | 4 |
| REQ-RES-004 | Structured field extraction | requirements | `[implemented]` | `src/nlp/resume_parser.py` · `scripts/evaluate_parser.py` | 4 |
| REQ-RES-005 | Alias-aware skill matching + evidence | requirements | `[implemented]` | `src/nlp/skill_matcher.py` · `tests/unit/test_skill_matcher.py` | 4 |
| REQ-RES-006 | Idempotent resume persistence | requirements | `[implemented]` | `src/nlp/resume_persistence.py` · `tests/unit/test_load_resumes.py` | 3–4 |
| REQ-RES-007 | Resume parse F1 ≥ 0.80 | requirements | `[implemented]` F1 0.969 | `scripts/evaluate_parser.py` | 4 |
| REQ-JD-001 | JD ingestion (text) | requirements | `[implemented]` | `src/data_ingestion/jd_loader.py` | 5 |
| REQ-JD-002 | JD field extraction | requirements | `[implemented]` | `src/nlp/jd_parser.py` · `tests/unit/test_jd_parser.py` | 5 |
| REQ-JD-003 | Role classification | requirements | `[implemented]` | `src/nlp/jd_parser.py` | 5 |
| REQ-JD-004 | Required vs preferred skill split | requirements | `[partial]` | `src/nlp/jd_parser.py` (generator bug, roadmap §4.1) | 5 |
| REQ-JD-005 | Idempotent JD persistence | requirements | `[implemented]` | `src/nlp/jd_persistence.py` | 5 |
| REQ-JD-006 | JD parse F1 ≥ 0.80 | requirements | `[implemented]` F1 0.921 | `scripts/evaluate_jd_parser.py` | 5 |
| REQ-TAX-001 | Curated taxonomy | requirements | `[implemented]` | `data/taxonomy/skill_taxonomy.yaml` | 1 |
| REQ-TAX-002 | Taxonomy validation | requirements | `[implemented]` | `scripts/validate_taxonomy.py` · `tests/unit/test_taxonomy.py` | 1 |
| REQ-TAX-003 | Taxonomy → SQL seed | requirements | `[implemented]` | `scripts/taxonomy_to_sql.py` → `sql/dml/01_seed_taxonomy.sql` | 3 |
| REQ-TAX-004 | Taxonomy versioning | requirements | `[partial]` | docs; changelog not enforced | ongoing |
| REQ-DB-001 | 14-table 3NF schema | database | `[implemented]` | `sql/ddl/02_tables.sql` · `tests/unit/test_db_init.py` | 3 |
| REQ-DB-002 | Star-schema BI views | database | `[implemented]` | `sql/views/star_schema.sql` | 3 |
| REQ-DB-003 | Hot-path indexes | database | `[implemented]` | `sql/ddl/03_indexes.sql` | 3 |
| REQ-DB-004 | Validation SQL | database | `[implemented]` | `sql/validation/01`, `02` | 3 |
| REQ-DB-005 | Stored procs/triggers | database | `[deferred]` (v2) | — | — |
| REQ-DB-006 | Data dictionary | database | `[partial]` | `docs/data_model.md` + DDL header | 15 |
| REQ-DE-001 | Synthetic data generation | data_engineering | `[implemented]` | `src/data_ingestion/synthetic_*` | 2 |
| REQ-DE-002 | PII scrubbing | data_engineering | `[implemented]` | `src/preprocessing/scrub_pii.py` | 2 |
| REQ-DE-003 | Provenance manifest | data_engineering | `[implemented]` | `data/raw/_manifest.csv` | 2 |
| REQ-DE-004 | Idempotent ETL | data_engineering | `[implemented]` | `scripts/load_resumes.py` etc. | 3–5 |
| REQ-DE-005 | Data-quality gates | data_engineering | `[implemented]` | `sql/validation/01_data_validation.sql` | 3 |
| REQ-DE-006 | Pipeline scheduling | data_engineering | `[deferred]` (v2) | — | — |
| REQ-DE-007 | Schema migrations | data_engineering | `[deferred]` (v2) | — | — |
| REQ-ML-001 | 3-method matching | ml | `[partial]` | `src/ml/matching_engine.py` (match_method enum drift, roadmap §4.3) | 6 |
| REQ-ML-002 | 5-component readiness score | ml | `[implemented]` (W7, uncommitted) | `src/ml/scoring_engine.py` | 7 |
| REQ-ML-003 | Embedding similarity | ml | `[implemented]` | `matching_engine` (all-MiniLM-L6-v2) | 6 |
| REQ-ML-004 | Score versioning | ml | `[partial]` | `Career_Readiness.model_version` | 7+ |
| REQ-ML-005 | SHAP/LIME | ml | `[deferred]` (v2) | — | — |
| REQ-ML-006 | Model registry (MLflow) | ml | `[deferred]` (v2) | — | — |
| REQ-RAG-001 | Private knowledge base | rag | `[planned]` | (W10; sources in docs/research.md §4) | 10 |
| REQ-RAG-002 | Hybrid retrieval | rag | `[planned]` | (W9–10) | 9–10 |
| REQ-RAG-003 | Grounded answers + citations | rag | `[planned]` | (W10) | 10 |
| REQ-RAG-004 | Faithfulness ≥ 0.80 | rag | `[planned]` | (W10) | 10 |
| REQ-RAG-005 | Embeddings + Chroma | rag | `[planned]` | (deps pinned requirements-ml.txt) | 9 |
| REQ-LLM-001 | Local LLM (Ollama) | llm_gateway | `[planned]` | (`OLLAMA_*` env reserved) | 9–11 |
| REQ-LLM-002 | Provider abstraction | llm_gateway | `[deferred]` (v2) | — | — |
| REQ-LLM-003 | Routing/failover/circuit | llm_gateway | `[deferred]` (v2) | — | — |
| REQ-LLM-004 | Prompt registry + eval | llm_gateway | `[planned]` | (W11) | 11 |
| REQ-LLM-005 | Moderation + grounding | llm_gateway | `[planned]` | (W10–11) | 10–11 |
| REQ-LLM-006 | Token accounting | llm_gateway | `[deferred]` (v2) | — | — |
| REQ-AGT-001 | Career Advisor agent | agents | `[planned]` | (W11) | 11 |
| REQ-AGT-002 | Learning Planner agent | agents | `[planned]` | (W11) | 11 |
| REQ-AGT-003 | Interview Coach agent | agents | `[planned]` | (W11) | 11 |
| REQ-AGT-004 | Supporting agents | agents | `[planned]` | (engines exist) | 11 |
| REQ-AGT-005 | Deterministic orchestration | agents | `[planned]` | (W11) | 11 |
| REQ-API-001 | Batch/CLI contract | architecture | `[implemented]` | `scripts/*.py` (13 CLIs) | 3–7 |
| REQ-API-002 | REST/HTTP surface | architecture | `[planned]` | (W12) | 12 |
| REQ-SEC-001 | PII protection | security | `[implemented]` | `src/preprocessing/scrub_pii.py` | 2 |
| REQ-SEC-002 | Secrets via .env | security | `[implemented]` | `.env` gitignored + `.env.example` | 0 |
| REQ-SEC-003 | Prompt-injection defense | security | `[planned]` | (W10) | 10 |
| REQ-SEC-004 | SQLi/XSS/CSRF | security | `[deferred]` (v2) | — | — |
| REQ-SEC-005 | JWT/OAuth/RBAC | security | `[deferred]` (v2) | — | — |
| REQ-SEC-006 | GDPR/DPDP artifacts | security | `[deferred]` (v2) | — | — |
| REQ-MLO-001 | Unit test suite | mlops | `[implemented]` | `tests/unit/` (~62) | 4+ |
| REQ-MLO-002 | CI (GH Actions) | mlops | `[planned]` | (W13) | 13 |
| REQ-MLO-003 | Docker + compose | mlops | `[planned]` | (W16) | 16 |
| REQ-MLO-004 | ruff/mypy config | mlops | `[planned]` | (W13) | 13 |
| REQ-MLO-005 | Monitoring dashboards | mlops | `[planned]` | (W8 BI, W13 ops) | 8/13 |
| REQ-MLO-006 | Load/security/LLM tests | mlops | `[planned]` | (W13) | 13 |

## 2. Application + non-functional + portfolio

| REQ-ID | Requirement | Home spec | Status | Code / test path | Week |
|---|---|---|---|---|---|
| REQ-APP-001 | Streamlit candidate UI | requirements | `[planned]` | (streamlit+altair pinned) | 12 |
| REQ-APP-002 | Power BI dashboards | requirements | `[planned]` | (`dashboards/powerbi/` empty) | 8 |
| REQ-NFR-001 | Zero marginal cost | requirements | `[implemented]` | stack choice (MySQL+Ollama+GH) | 0 |
| REQ-NFR-002 | Parse latency SLO | requirements | `[partial]` | batch runs fine; no SLO | — |
| REQ-NFR-003 | Reproducibility (seeded) | requirements | `[implemented]` | `--seed` flags | 2 |
| REQ-NFR-004 | Privacy (no raw PII) | requirements | `[implemented]` | scrub + synthetic-first | 2 |
| REQ-NFR-005 | Observability | requirements | `[partial]` | loguru pinned, no central config | 13 |
| REQ-NFR-006 | Portability (3.11 wheels) | requirements | `[implemented]` | Phase-0 pivot | 0 |
| REQ-POR-001 | Interview-ready repo | portfolio | `[partial]` | README + reports + specs | 15–16 |
| REQ-POR-002 | Resume/LinkedIn/preso/walkthrough | portfolio | `[planned]` | (W16) | 16 |

## 3. Consistency rules (enforced by the Contract, §5 of `README.md`)

1. Every `REQ-*` cited anywhere in `specs/` appears **once** here.
2. Each ID has **one home** (the `Home spec` column) — never two.
3. `[implemented]`/`[partial]` rows link real paths (verified 2026-08-02).
4. When a status flips (e.g. W7 commit), update this row + the home spec +
   `roadmap.md` together.
