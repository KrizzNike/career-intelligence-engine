---
spec: data_engineering
status: draft
owns_req_ids: [REQ-DE-*]
depends_on: [database]
updated: 2026-08-02
---

# Data Engineering — Career Intelligence Engine

> ETL/ELT design, validation, data quality, pipeline scheduling, incremental
> loading, schema evolution, data lineage, data governance.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state (verified)

- **Synthetic data generation** — `src/data_ingestion/synthetic_resume.py`
  (600 PDF+DOCX+JSON), `synthetic_jd.py` (300 TXT+JSON); CLI wrappers under
  `scripts/generate_synthetic_*.py`.
- **ETL** — `scripts/load_resumes.py` → `src/data_ingestion/load_resumes_to_db.py`
  (idempotent), `scripts/parse_resumes.py`, `scripts/parse_jds.py` (content_hash dedup).
- **Provenance** — `data/raw/_manifest.csv` (source/license/count per batch).
- **PII** — `src/preprocessing/scrub_pii.py` (faker replacement; synthetic-first strategy).
- **Validation** — `sql/validation/01_data_validation.sql` (V1–V7), `02_analytical_queries.sql` (A1–A6).

## Domain coverage (to be authored one-by-one)

- ETL vs ELT decision and the current batch-ETL shape.
- Data-quality rules (PII, encoding, dedup, balance, provenance) — largely `[implemented]`.
- Scheduling — `[deferred]` (no Airflow/celery in v1; cron/local is the ceiling).
- Incremental loading & schema evolution — `[planned]` (Alembic/Flyway noted v2).
- Data lineage & governance — `[partial]` (manifest exists; lineage graph deferred).

## Authoring

Depends on [database](./database.md) + `docs/research.md` (data strategy).
Cross-refs to: [roadmap](./roadmap.md#w2), [ml](./ml.md), [security](./security.md).
Run the Consistency Contract before writing.
