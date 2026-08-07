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

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-DE-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

Ground truth: `src/data_ingestion/*`, `scripts/load_resumes.py` /
`parse_resumes.py` / `parse_jds.py`, `data/raw/_manifest.csv`,
`docs/research.md`. Verified 2026-08-02.

---

## 1. Data strategy — synthetic-first, then real

`docs/research.md` (Week 1) made the foundational call: **synthetic data is
the labeled backbone, real corpora add realism.** Why synthetic first:

1. **Labeled** — every generated resume/JD carries a target role + canonical
   skill ids → built-in ground truth for evaluation (REQ-DE-001).
2. **PII-free** — names/emails are faker-generated; `@synthetic.local` emails
   make provenance visually obvious (REQ-DE-002, REQ-NFR-004).
3. **Balanced** — 60/role across 5 data roles, controlled by seed
   (REQ-NFR-003).
4. **Multi-format** — PDF + DOCX + JSON sidecar for resumes; TXT + JSON for
   JDs → exercises both parser paths.

| Corpus | Volume | Format | Source | License |
|---|---|---|---|---|
| `synthetic_resumes_v1` | 600 | .json+.pdf+.docx | `synthetic_generator` | CC0-1.0 (synthetic, no real PII) |
| `synthetic_jds_v1` | 300 | .json+.txt | `synthetic_jd_generator` | CC0-1.0 (synthetic, no real PII) |
| (planned) Kaggle resumes | ~2.5k | .pdf | Kaggle resume dataset | CC0/research |
| (planned) Glassdoor JDs | ~5–8k | .txt | Kaggle Glassdoor | CC0 |

> **Open item (roadmap §4):** the real corpora download + PII scrub is still
> pending. Synthetic is complete and sufficient for the v1 evaluation story.

## 2. ETL vs ELT — the decision

**v1 chooses ETL (transform-in-Python) over ELT (transform-in-SQL).** The data
is small (600/300 rows), the transformations are *Python-shaped* (NER, regex,
skill-alias matching), and the operational layer is 3NF — exactly where
application-side transforms are natural.

| Concern | ETL (v1) | ELT (deferred) |
|---|---|---|
| Transform location | Python (`src/`) | SQL views/procs |
| Fit to NLP/NER | ✅ natural | ❌ SQL can't do NER |
| Scale | ✅ fine at 10³ rows | better at 10⁶+ |
| Recomputation | rerun pipeline | rebuild view |

**v2** would add ELT where it wins (analytics-view recompute, SQL-side
aggregations) — see [`database.md`](./database.md) §8 (deferred procs).

## 3. The pipeline (end-to-end, `[implemented]`)

```mermaid
flowchart LR
    GEN["generate_synthetic_resumes.py\n(600 PDF/DOCX/JSON)"] -->|"label JSON"| LDR["load_resumes.py\n(Week-3 ETL)"]
    LDR -->|"Candidates/Resumes/\nCandidate_Skills (pending)"| DB[(MySQL)]
    GEN -->|".pdf/.docx content"| PARSER["parse_resumes.py\n(Week-4 pipeline)"]
    PARSER -->|"Education/Experience/\nProjects/Certifications"| DB
    JGEN["generate_synthetic_jds.py\n(300 TXT/JSON)"] --> JPARSE["parse_jds.py\n(Week-5 pipeline)"]
    JPARSE -->|"Job_Postings/Job_Skills"| DB
    DB --> EVAL["evaluate_parser.py\nF1 vs ground truth"]
```

### 3.1 The loader (`load_resumes_to_db.py`) — idempotent by design

This is the best-engineered file in the repo; its idempotency contract is the
template for every ETL step:

| Table | Idempotency key | Mechanism |
|---|---|---|
| `Candidates` | `email` UNIQUE | `ON DUPLICATE KEY UPDATE` |
| `Resumes` | `content_hash` UNIQUE | `INSERT IGNORE` |
| `Candidate_Skills` | `(candidate_id, skill_id)` UNIQUE | `INSERT IGNORE` |

**Key decisions:**

- **`content_hash` hashes the `resume_id`, not file bytes** — re-generating a
  PDF with a different font/seed doesn't churn the row; only a renamed
  resume_id does. Stable identity over content (REQ-RES-006, REQ-JD-005).
- **Deterministic synthetic email** `{resume_id}@synthetic.local` — idempotent
  on re-run AND visibly not a real address (REQ-DE-002).
- **PII stays out of the metadata layer** — labels are loaded, rendered
  text/emails are not (that's the Week-4 parser's job). `parsed_status='pending'`
  marks exactly what the parser must do next.
- **Unknown skills log-and-continue** — one unseen skill doesn't fail the
  whole load; `skills.unknown` is surfaced in the run summary.
- **Cache the skill-id map once** (`load_skill_id_map`) — one `SELECT` per load,
  not per resume.

### 3.2 The parse pipelines (`parse_resumes.py`, `parse_jds.py`)

Both are **idempotent re-runs**: Education/Experience/Projects/Certifications
are deleted then re-inserted per candidate on re-parse; JDs are content-hash
deduped. `Resumes.parsed_status` drives the queue (pending → parsed).
REQ-RES-006, REQ-JD-005.

### 3.3 ETL as a batch contract

| Stage | Script | Input → Output |
|---|---|---|
| Generate | `generate_synthetic_resumes.py` | seed → 600 PDF/DOCX/JSON |
| Generate | `generate_synthetic_jds.py` | seed → 300 TXT/JSON |
| Load | `load_resumes.py` | JSON labels → Candidates/Resumes/Candidate_Skills |
| Parse | `parse_resumes.py` | pending resumes → parsed tables |
| Parse | `parse_jds.py` | JD text → Job_Postings/Job_Skills |
| Validate | `sql/validation/01_data_validation.sql` | V1–V7 integrity |
| Score | `run_matching.py`, `run_scoring.py` | → Match_Results/Career_Readiness |

Each stage is independently re-runnable (idempotent) — the batch contract
REQ-API-001.

## 4. Data quality rules `[implemented]` (REQ-DE-005)

From `docs/research.md` §5, enforced in practice:

| Rule | Mechanism |
|---|---|
| **PII never stored** | scrub on ingest (`src/preprocessing/scrub_pii.py`) + synthetic-first |
| **UTF-8 only** | utf8mb4 schema + clean_text; V7 charset check |
| **Dedup** | content_hash (JDs), UNIQUE keys (skills, candidate×skill) |
| **Balance** | per-role generation (`--per-role`), validation queries |
| **Provenance** | `data/raw/_manifest.csv` records batch/source/license/count/generated_at/path |

### 4.1 The manifest (`data/raw/_manifest.csv`) — `[implemented]` (REQ-DE-003)

```
batch,source,license,count,generated_at,path
synthetic_resumes_v1,synthetic_generator,CC0-1.0 (synthetic; no real PII),600,2026-07-17T17:03:24Z,data\raw\resumes\synthetic
synthetic_jds_v1,synthetic_jd_generator,CC0-1.0 (synthetic; no real PII),300,2026-07-20T16:51:36Z,data\raw\jobs\synthetic
```

Every dataset row the platform uses is traceable to source + license — the
foundation of data governance (REQ-DE-003) and license-compliant portfolio use.

### 4.2 Validation gates

`sql/validation/01_data_validation.sql` asserts: 14-table completeness, row
counts (`Candidates==600`), orphan-FK integrity, resume↔candidate cardinality,
skill-taxonomy coverage, `@synthetic.local` email provenance, utf8mb4 charset.
A failing check is a pipeline regression, not a warning.

## 5. Incremental loading `[partial]` (REQ-DE-007)

- **`[implemented]`** — status-driven processing: `parsed_status='pending'` is
  the incremental queue; re-parses are idempotent.
- **`[deferred]` (v2)** — true watermarked incremental loads (last-updated
  timestamps, CDC-style). At corpus scale a full idempotent re-run is cheap
  and correct; watermarking adds nothing today.

## 6. Schema evolution `[deferred]` (REQ-DE-007)

- **Today:** DDL is idempotent (`DROP TABLE IF EXISTS` in reverse-FK order +
  `SET FOREIGN_KEY_CHECKS=0`) for dev — safe to re-run, but destructive.
- **v2:** Alembic/Flyway migrations so schema changes don't wipe data. The
  `Career_Readiness.model_version` + `scored_at` pattern means scoring history
  survives future schema changes (REQ-ML-004).

## 7. Data lineage & governance `[partial]` (REQ-DE-003)

- **`[implemented]`** — provenance manifest; source tags on candidates
  (`source='synthetic'`); deterministic provenance emails; versioned taxonomy.
- **`[deferred]` (v2)** — full lineage graph (file → parse → table → score →
  dashboard). At v1 scale lineage is a traceable path, not a graph; documented
  here so the v2 graph has a shape.

## 8. Pipeline scheduling `[deferred]` (REQ-DE-006)

No scheduler in v1 (no Airflow/celery/APScheduler — verified grep). The batch
CLIs are run manually or via the smoke-test path. **v2 design:** cron/CI
scheduled `db_init → load → parse → match → score`, then a nightly analytics
refresh; Airflow only if multi-step DAGs and retries justify it.

## 9. Data governance framework

| Pillar | v1 state | v2 target |
|---|---|---|
| Provenance | manifest + source tags | lineage graph |
| Quality | validation SQL V1–V7 | dbt-style tests in CI |
| Privacy | scrub + synthetic-first | DPDP/GDPR artifacts ([`security.md`](./security.md)) |
| Versioning | taxonomy YAML version + model_version | DVC for raw/corpora |
| Access | single-user local | RBAC (deferred) |

## 10. Cross-references

| Spec | Relation |
|---|---|
| [`database.md`](./database.md) | the 3NF schema this ETL fills |
| [`ml.md`](./ml.md) | the engines that read these tables |
| [`security.md`](./security.md) | PII handling (REQ-SEC-001) |
| [`roadmap.md`](./roadmap.md) | W2 data, W3 ETL, W4–5 parse |
| [`mlops.md`](./mlops.md) | scheduling + lineage tooling (deferred) |
