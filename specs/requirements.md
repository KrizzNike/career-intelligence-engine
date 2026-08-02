---
spec: requirements
status: draft
owns_req_ids: [REQ-*, REQ-RES-*, REQ-JD-*, REQ-TAX-*, REQ-APP-*]
depends_on: [vision, roadmap]
updated: 2026-08-02
---

# Requirements — Career Intelligence Engine (SRS / req registry)

> **The req-ID registry.** This spec is the **home** for every functional and
> non-functional requirement. Other specs cite requirements by ID; none are
> defined twice. The matrix lives in [`traceability.md`](./traceability.md).

**ID scheme:** `REQ-<DOMAIN>-<NNN>` (prefix table in
[`README.md`](./README.md#4-requirement-ids)). **Status badges:**
`[implemented]` · `[partial]` · `[planned]` · `[deferred]` (legend:
[`README.md`](./README.md#3-status-badges)). **Priority:** MoSCoW
(Must / Should / Could / Won't-v1).

**Reading a row:** every requirement states its *why*, its *acceptance
criterion*, its *status* (with a real code path when implemented), and the
week it lands. Rows marked `[implemented]` are verified — the code paths exist
today.

---

## 1. Resume Intelligence (`REQ-RES-*`) — home: this spec

### REQ-RES-001 — Resume multi-format ingestion
- **Why:** candidates arrive as PDF or DOCX; the engine must accept both.
- **Acceptance:** a PDF and a DOCX resume of the same candidate parse to the
  same structured profile; extractable text is present for both.
- **Status:** `[implemented]` — `src/data_ingestion/resume_loader.py`
  (PyMuPDF for PDF reading-order blocks, python-docx for DOCX style metadata).
  **Priority:** Must · **Week:** 4
- **Test:** `tests/unit/test_resume_parser.py` (PDF/DOCX parity).

### REQ-RES-002 — Text cleaning pipeline
- **Why:** raw resume text is noisy; cleaning is format-agnostic and reusable
  by the JD pipeline.
- **Acceptance:** URLs, emails, phone numbers normalized; whitespace collapsed;
  unicode preserved (utf8mb4-safe).
- **Status:** `[implemented]` — `src/preprocessing/clean_text.py`.
  **Priority:** Must · **Week:** 4
- **Test:** `tests/unit/test_resume_parser.py`.

### REQ-RES-003 — Section segmentation
- **Why:** the parser must know *where* each fact lives (Skills vs Experience)
  to extract and to tag evidence.
- **Acceptance:** resume sections (contact, education, experience, projects,
  certifications, skills) are recognized on both DOCX (styles) and PDF
  (UPPERCASE-label heuristic) paths.
- **Status:** `[implemented]` — `src/preprocessing/section_segmenter.py`.
  **Priority:** Must · **Week:** 4

### REQ-RES-004 — Structured field extraction
- **Why:** a resume must become a typed profile: name, contact, education[],
  experience[], projects[], certifications[].
- **Acceptance:** structural coverage — name/education/experience/projects
  extracted on ≥ 95% of the 600-resume corpus.
- **Status:** `[implemented]` — `src/nlp/resume_parser.py` (NER + regex +
  first-line fallbacks). **Priority:** Must · **Week:** 4
- **Test:** `scripts/evaluate_parser.py` (F1 0.969, precision 0.941).

### REQ-RES-005 — Alias-aware skill matching with evidence tags
- **Why:** skills are written in a thousand ways ("Py" vs "Python"); the
  match must be canonical AND tell *why* a skill was assigned.
- **Acceptance:** `Skill_Alias` resolves to canonical skills at word
  boundaries; every hit carries `evidence ∈ {explicit, inferred}` from its
  source section.
- **Status:** `[implemented]` — `src/nlp/skill_matcher.py`.
  **Priority:** Must · **Week:** 4
- **Test:** `tests/unit/test_skill_matcher.py` (alias, word-boundary, evidence).

### REQ-RES-006 — Idempotent resume persistence
- **Why:** re-parsing a resume must not duplicate rows (development + pipeline
  re-runs are the norm).
- **Acceptance:** re-parse of the same resume deletes then re-inserts
  Education/Experience/Projects/Certifications; `Resumes.parsed_status` moves
  pending → parsed; content_hash keys the row.
- **Status:** `[implemented]` — `src/nlp/resume_persistence.py` +
  `src/data_ingestion/load_resumes_to_db.py`. **Priority:** Must · **Week:** 3–4
- **Test:** `tests/unit/test_load_resumes.py`.

### REQ-RES-007 — Resume parse quality ≥ 0.80 F1
- **Why:** the entire downstream (matching, scoring) inherits parser quality;
  0.80 is the floor, not the ceiling.
- **Acceptance:** micro-averaged skill-extraction F1 ≥ 0.80 on the 600-resume
  labeled corpus.
- **Status:** `[implemented]` — **F1 = 0.969** (`scripts/evaluate_parser.py`).
  **Priority:** Must · **Week:** 4
- **Open item (roadmap §4):** real (non-synthetic) corpora to stress-test.

---

## 2. JD Intelligence (`REQ-JD-*`) — home: this spec

### REQ-JD-001 — JD ingestion (text)
- **Why:** job descriptions are the market side of every comparison.
- **Acceptance:** a `.txt` JD loads to a raw structured object; the loader is
  extensible to PDF (reuse PyMuPDF).
- **Status:** `[implemented]` — `src/data_ingestion/jd_loader.py`.
  **Priority:** Must · **Week:** 5

### REQ-JD-002 — JD field extraction
- **Why:** the JD must become a typed job profile: title, company, location,
  industry, role_id, seniority_band, min_years, responsibilities.
- **Acceptance:** title/company/location extraction ≥ 95%; years extraction is
  range-aware ("3–5 years" → min 3); seniority inferred from title + years.
- **Status:** `[implemented]` — `src/nlp/jd_parser.py` (282 lines).
  **Priority:** Must · **Week:** 5
- **Test:** `tests/unit/test_jd_parser.py`; **known gap:** years coverage 80.3%
  (generator templates, not a parser defect).

### REQ-JD-003 — Role classification
- **Why:** the platform is role-centric; every JD must map to a taxonomy role.
- **Acceptance:** title-keyword classification matches ground truth on ≥ 95%
  of the corpus; skill-based fallback exists for ambiguous titles.
- **Status:** `[implemented]` — `src/nlp/jd_parser._classify_role`.
  **Priority:** Must · **Week:** 5

### REQ-JD-004 — Required vs preferred skill split
- **Why:** matching weights required skills (80%) far above preferred (20%);
  the split is the weight's foundation.
- **Acceptance:** skills in a Preferred/Requirements section map to
  `is_required ∈ {0,1}` correctly.
- **Status:** `[partial]` — split logic exists in `src/nlp/jd_parser.py`, but
  the synthetic generator emits one Requirements header so `is_required=0`
  never triggers (docs/week5_report.md §9.2). **Priority:** Must · **Week:** 5
- **Fix tracked:** roadmap §4.1.

### REQ-JD-005 — Idempotent JD persistence (content-hash dedup)
- **Why:** re-running the JD pipeline must not duplicate postings.
- **Acceptance:** same JD parsed twice → one `Job_Postings` row (keyed by
  `content_hash`), `Job_Skills` wiped/re-inserted.
- **Status:** `[implemented]` — `src/nlp/jd_persistence.py`.
  **Priority:** Must · **Week:** 5

### REQ-JD-006 — JD parse quality ≥ 0.80 F1
- **Acceptance:** micro-averaged skill-extraction F1 ≥ 0.80 on the 300-JD
  labeled corpus.
- **Status:** `[implemented]` — **F1 = 0.921** (`scripts/evaluate_jd_parser.py`).
  **Priority:** Must · **Week:** 5
- **Open item:** preferred-skill split fix (REQ-JD-004) would lift precision.

---

## 3. Skill Taxonomy (`REQ-TAX-*`) — home: this spec

### REQ-TAX-001 — Curated taxonomy from industry references
- **Why:** skills must come from O*NET / ESCO / Lightcast, not from a prompt —
  that is what makes the platform credible.
- **Acceptance:** `data/taxonomy/skill_taxonomy.yaml` is the single source of
  truth; 5 data-analytics roles deep; other industries stubbed.
- **Status:** `[implemented]` — hand-curated subset (docs/research.md §3).
  **Priority:** Must · **Week:** 1
- **Test:** `scripts/validate_taxonomy.py`.

### REQ-TAX-002 — Taxonomy validation rules
- **Acceptance:** validator enforces the 5-level hierarchy, unique IDs, no
  orphan refs, no alias conflicts.
- **Status:** `[implemented]` — `scripts/validate_taxonomy.py` (10.4 KB).
  **Priority:** Must · **Week:** 1
- **Test:** `tests/unit/test_taxonomy.py`.

### REQ-TAX-003 — Taxonomy → SQL seed
- **Acceptance:** YAML compiles to idempotent INSERTs for
  `Skill_Taxonomy`/`Skills`/`Skill_Alias`.
- **Status:** `[implemented]` — `scripts/taxonomy_to_sql.py` →
  `sql/dml/01_seed_taxonomy.sql`. **Priority:** Must · **Week:** 3

### REQ-TAX-004 — Taxonomy versioning
- **Why:** the market changes; the taxonomy must version without breaking
  historical scores.
- **Acceptance:** version header + changelog in the YAML; scores reference
  `model_version`/taxonomy version.
- **Status:** `[partial]` — version noted in docs; changelog convention
  documented, not yet enforced. **Priority:** Should · **Week:** ongoing

---

## 4. Database (`REQ-DB-*`) — home: `database.md`

> **Owner:** [`database.md`](./database.md). This registry records only the
> requirement stubs; the full design (ER, DDL, indexes, views, dictionary)
> lives there. **All `[implemented]`** — schema verified in
> `sql/ddl/02_tables.sql`, `sql/views/star_schema.sql`.

- **REQ-DB-001** — 14-table 3NF operational schema, FK-enforced, utf8mb4.
  **Status:** `[implemented]` · Must · W3
- **REQ-DB-002** — Star-schema analytics views for BI (5 views, zero-join for
  Power BI). **Status:** `[implemented]` · Must · W3
- **REQ-DB-003** — Hot-path indexes for matching/scoring/Power BI.
  **Status:** `[implemented]` · Must · W3
- **REQ-DB-004** — Data-integrity + analytical validation SQL (V1–V7, A1–A6).
  **Status:** `[implemented]` · Must · W3
- **REQ-DB-005** — Stored procedures / triggers for audit + scoring.
  **Status:** `[deferred]` (v2) · Should
- **REQ-DB-006** — Data dictionary + naming conventions documented.
  **Status:** `[partial]` — conventions in DDL header + `docs/data_model.md`;
  full dictionary pending database.md. · Must · W15

---

## 5. Data Engineering (`REQ-DE-*`) — home: `data_engineering.md`

- **REQ-DE-001** — Synthetic data generation (labeled, PII-free, balanced,
  multi-format). **Status:** `[implemented]` (`src/data_ingestion/synthetic_*`)
  · Must · W2
- **REQ-DE-002** — PII scrubbing on ingest. **Status:** `[implemented]`
  (`src/preprocessing/scrub_pii.py`) · Must · W2
- **REQ-DE-003** — Provenance manifest (source/license/count).
  **Status:** `[implemented]` (`data/raw/_manifest.csv`) · Must · W2
- **REQ-DE-004** — Idempotent ETL (load, parse, persist). **Status:**
  `[implemented]` (`scripts/load_resumes.py`, `parse_resumes.py`, `parse_jds.py`)
  · Must · W3–5
- **REQ-DE-005** — Data-quality validation gates. **Status:** `[implemented]`
  (`sql/validation/01_data_validation.sql`) · Must · W3
- **REQ-DE-006** — Pipeline scheduling (cron/dag). **Status:** `[deferred]`
  (v2; local batch is the v1 ceiling) · Could
- **REQ-DE-007** — Schema migrations (Alembic/Flyway). **Status:**
  `[deferred]` (v2; DDL is idempotent-drops for dev) · Could

---

## 6. Machine Learning (`REQ-ML-*`) — home: `ml.md`

- **REQ-ML-001** — 3-method candidate↔job matching. **Status:** `[partial]`
  (`src/ml/matching_engine.py`; `match_method` enum drift — roadmap §4.3) ·
  Must · W6
- **REQ-ML-002** — Explainable 5-component readiness score. **Status:**
  `[implemented]` — Week 7, **uncommitted** (`src/ml/scoring_engine.py`) ·
  Must · W7
- **REQ-ML-003** — Embedding-based semantic similarity (`all-MiniLM-L6-v2`).
  **Status:** `[implemented]` (used by REQ-ML-001) · Must · W6
- **REQ-ML-004** — Model/score versioning. **Status:** `[partial]`
  (`model_version` column in `Career_Readiness`; MLflow deferred) · Should · W7+
- **REQ-ML-005** — SHAP/LIME post-hoc explainability. **Status:** `[deferred]`
  (v2; current scores are inherently explainable) · Should
- **REQ-ML-006** — Experiment tracking + model registry. **Status:**
  `[deferred]` (v2, MLflow) · Could

---

## 7. RAG (`REQ-RAG-*`) — home: `rag.md`

- **REQ-RAG-001** — Private knowledge base (taxonomy + curated articles + JD
  corpus). **Status:** `[planned]` (W10; sources in docs/research.md §4) · Must
- **REQ-RAG-002** — Hybrid retrieval (BM25 + dense). **Status:** `[planned]`
  (W9–10) · Must
- **REQ-RAG-003** — Grounded answers with citations. **Status:** `[planned]`
  (W10) · Must
- **REQ-RAG-004** — Faithfulness evaluation ≥ 0.80. **Status:** `[planned]`
  (W10) · Must
- **REQ-RAG-005** — Embedding model + Chroma vector store. **Status:**
  `[planned]` (W9; deps pinned in requirements-ml.txt) · Must

---

## 8. LLM Gateway (`REQ-LLM-*`) — home: `llm_gateway.md`

- **REQ-LLM-001** — Local LLM via Ollama. **Status:** `[planned]` (W9–11;
  `OLLAMA_*` env vars reserved) · Must
- **REQ-LLM-002** — Multi-provider abstraction + unified API. **Status:**
  `[deferred]` (v2) · Should
- **REQ-LLM-003** — Routing (latency/cost/token), failover, circuit breaker,
  retry/backoff. **Status:** `[deferred]` (v2) · Should
- **REQ-LLM-004** — Prompt registry + versioning + evaluation. **Status:**
  `[planned]` (W11) · Should
- **REQ-LLM-005** — Output moderation + hallucination/grounding checks.
  **Status:** `[planned]` (W10–11) · Must
- **REQ-LLM-006** — Token accounting + cost/usage dashboards. **Status:**
  `[deferred]` (v2) · Could

---

## 9. AI Agents (`REQ-AGT-*`) — home: `agents.md`

- **REQ-AGT-001** — Career Advisor agent. **Status:** `[planned]` (W11) · Must
- **REQ-AGT-002** — Learning Planner agent. **Status:** `[planned]` (W11) · Must
- **REQ-AGT-003** — Interview Coach agent. **Status:** `[planned]` (W11) · Should
- **REQ-AGT-004** — Supporting agents (resume, job-analysis, matching,
  skill-gap, market-intel, analytics, report). **Status:** `[planned]` (W11);
  logic largely exists as non-agent engines · Should
- **REQ-AGT-005** — Deterministic orchestration over existing engines.
  **Status:** `[planned]` (W11) · Must

---

## 10. API (`REQ-API-*`) — home: `architecture.md`

- **REQ-API-001** — Batch/CLI contract for all engines. **Status:**
  `[implemented]` — 13 CLI scripts under `scripts/` · Must · W3–7
- **REQ-API-002** — REST/HTTP surface. **Status:** `[planned]` (W12 app
  layer) · Should

---

## 11. Security (`REQ-SEC-*`) — home: `security.md`

- **REQ-SEC-001** — PII protection (scrub on ingest, no raw PII stored).
  **Status:** `[implemented]` (`src/preprocessing/scrub_pii.py`) · Must · W2
- **REQ-SEC-002** — Secrets via gitignored `.env` + `.env.example`.
  **Status:** `[implemented]` · Must · W0
- **REQ-SEC-003** — Prompt-injection defense. **Status:** `[planned]` (W10) ·
  Must
- **REQ-SEC-004** — SQLi/XSS/CSRF hardening. **Status:** `[deferred]` (v2; no
  web attack surface until app) · Should
- **REQ-SEC-005** — JWT/OAuth/RBAC. **Status:** `[deferred]` (v2) · Should
- **REQ-SEC-006** — Compliance artifacts (GDPR, DPDP). **Status:**
  `[deferred]` (v2) · Should

---

## 12. MLOps (`REQ-MLO-*`) — home: `mlops.md`

- **REQ-MLO-001** — Unit test suite. **Status:** `[implemented]` (~62 tests,
  7 files under `tests/unit/`) · Must · W4+
- **REQ-MLO-002** — CI (GitHub Actions: lint → test → build). **Status:**
  `[planned]` (W13) · Must
- **REQ-MLO-003** — Docker + docker-compose. **Status:** `[planned]`
  (W16) · Should
- **REQ-MLO-004** — ruff/mypy configured (pinned but unconfigured).
  **Status:** `[planned]` (W13) · Should
- **REQ-MLO-005** — Monitoring dashboards (API/DB/LLM/RAG/ML/KPIs/cost).
  **Status:** `[planned]` (W8 BI; W13 ops) · Should
- **REQ-MLO-006** — Load/security/LLM test suites. **Status:** `[planned]`
  (W13) · Should

---

## 13. Application (`REQ-APP-*`) — home: this spec

### REQ-APP-001 — Candidate-facing Streamlit UI
- **Why:** the four answerable questions (vision §1.4) must be *usable*, not
  just answerable by scripts.
- **Acceptance:** upload a resume → see readiness score (decomposed), top-fit
  roles, skill gaps, and a learning plan.
- **Status:** `[planned]` (W12). **Priority:** Must
- **Cross-ref:** streamlit + altair pinned in `requirements-ml.txt`.

### REQ-APP-002 — Power BI executive dashboards
- **Acceptance:** every dashboard question answered from the star views alone
  (zero joins); readiness-by-role + skill-gap heatmap story.
- **Status:** `[planned]` (W8; `dashboards/powerbi/` empty today).
  **Priority:** Should

---

## 14. Non-functional (`REQ-NFR-*`) — home: this spec

- **REQ-NFR-001** — Local-first, **zero marginal cost** (MySQL + Ollama +
  sentence-transformers + GitHub Actions, all $0). **Status:** `[implemented]`
  by stack choice · Must · W0
- **REQ-NFR-002** — Parse latency: full 600-resume batch under a few minutes
  (local, CPU). **Status:** `[partial]` — batches ran fine; no formal SLO.
  · Should
- **REQ-NFR-003** — Reproducibility: seeded synthetic data → deterministic
  generators, labeled ground truth. **Status:** `[implemented]` (`--seed`) ·
  Must · W2
- **REQ-NFR-004** — Privacy: no raw PII stored, scrub on ingest, local LLM.
  **Status:** `[implemented]` · Must · W2
- **REQ-NFR-005** — Observability: logging + validation SQL + (later) BI
  dashboards. **Status:** `[partial]` (loguru in deps, no central logging
  config) · Should · W13
- **REQ-NFR-006** — Portability: Python 3.11 + prebuilt wheels (no compiler).
  **Status:** `[implemented]` (Phase-0 pivot) · Must · W0

---

## 15. Portfolio (`REQ-POR-*`) — home: `portfolio.md`

- **REQ-POR-001** — Interview-ready repo (README + reports + specs + metrics).
  **Status:** `[partial]` — README, weekly reports, specs exist; polish at
  W15–16. · Must
- **REQ-POR-002** — Resume bullets, LinkedIn post, presentation, walkthrough.
  **Status:** `[planned]` (W16) · Should

---

## 16. Requirement-count ledger

> Counts computed from this file's rows (verified 2026-08-02). "Implemented"
> = `[implemented]`; "Partial" = `[partial]`; "Planned" = `[planned]`;
> "Deferred" = `[deferred]`.

| Domain | Count | Impl. | Part. | Planned | Deferred |
|---|---|---|---|---|---|
| RES | 7 | 7 | 0 | 0 | 0 |
| JD | 6 | 5 | 1 | 0 | 0 |
| TAX | 4 | 3 | 1 | 0 | 0 |
| DB | 6 | 4 | 1 | 0 | 1 |
| DE | 7 | 5 | 0 | 0 | 2 |
| ML | 6 | 2 | 2 | 0 | 2 |
| RAG | 5 | 0 | 0 | 5 | 0 |
| LLM | 6 | 0 | 0 | 3 | 3 |
| AGT | 5 | 0 | 0 | 5 | 0 |
| API | 2 | 1 | 0 | 1 | 0 |
| SEC | 6 | 2 | 0 | 1 | 3 |
| MLO | 6 | 1 | 0 | 5 | 0 |
| APP | 2 | 0 | 0 | 2 | 0 |
| NFR | 6 | 4 | 2 | 0 | 0 |
| POR | 2 | 0 | 1 | 1 | 0 |
| **Total** | **76** | **34** | **8** | **23** | **11** |

> Ledger truth-checked against the repo inventory: parsing/matching/scoring/
> schema implemented; RAG/agents/app/BI/CI planned; LLM gateway/procs/training
> ops deferred.

---

*Next:* [`traceability.md`](./traceability.md) is built from this registry.
Run the Consistency Contract before any edit.
