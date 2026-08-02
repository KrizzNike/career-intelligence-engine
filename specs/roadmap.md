---
spec: roadmap
status: approved
owns_req_ids: []
depends_on: [vision]
updated: 2026-08-02
---

# Roadmap — Career Intelligence Engine

> **Status anchor.** This spec is the source of truth for *what is done vs
> planned*. Other specs cite statuses by week; this is where weeks are defined.

Legend: ✅ complete · 🔄 in progress · ⬜ planned · ⛔ not in v1 (deferred)

---

## 1. The 16-week plan at a glance

| Month | Weeks | Theme | Status |
|---|---|---|---|
| **1 — Foundation** | W1 Setup · W2 Data & taxonomy · W3 SQL + ETL · W4 Resume parsing | ✅ W1–W4 |
| **2 — Analytics** | W5 JD analyzer · W6 Matching · W7 Readiness scoring · W8 Power BI | ✅ W5–W6 · 🔄 W7 · ⬜ W8 |
| **3 — AI Layer** | W9 Embeddings · W10 RAG · W11 AI agents · W12 Streamlit | ⬜ |
| **4 — Productization** | W13 Testing · W14 Optimization · W15 Docs · W16 Deploy + portfolio | ⬜ |

Phase gates guard the boundaries (see §3).

---

## 2. Week-by-week (verified against git history + reports)

### Phase 1 — Foundation (DONE)

**W1 — Setup & research** ✅
- Git init, GitHub remote, venv, Python 3.14→**3.11** (torch had no 3.14 wheel — the pivot that unblocked the whole ML stack).
- Smoke test: 5 OK lines. Data strategy written (`docs/research.md`).
- Taxonomy source chosen: O*NET + ESCO + Lightcast.
- Git: `a5a99ae`, `4884527`, `a0a9061`, `553e16a`, `b90da76`.

**W2 — Data & taxonomy** ✅
- `scripts/generate_synthetic_resumes.py` — 600 labeled resumes (PDF+DOCX+JSON sidecar).
- PII scrubber (`src/preprocessing/scrub_pii.py`), `_manifest.csv` provenance.
- Taxonomy v0 + validator (`scripts/validate_taxonomy.py`).
- Git: `07ae060`.

**W3 — SQL design + ETL** ✅
- 14-table 3NF schema (`sql/ddl/02_tables.sql`) + hot-path indexes (`03_indexes.sql`).
- Star-schema analytics views (`sql/views/star_schema.sql`).
- Taxonomy seed (`sql/dml/01_seed_taxonomy.sql`), idempotent loader (`scripts/load_resumes.py`).
- 600 candidates loaded. Validation SQL (`sql/validation/`).
- Git: `c206360`.

**W4 — Resume parsing** ✅
- Loader→clean→segment→parse→match→persist pipeline (`src/nlp/resume_parser.py`, 468 lines).
- Evidence-tagged skill matching (`src/nlp/skill_matcher.py`).
- **F1 = 96.9%** on 600 resumes; 54 tests pass.
- Git: `e166da9`, `4663508`. Report: `docs/week4_report.md`.

### Phase 2 — Analytics (PARTIAL)

**W5 — JD analyzer** ✅
- JD generator + parser + idempotent persistence (`src/nlp/jd_parser.py`, 282 lines).
- **F1 = 92.1%** on 300 JDs (Job_Postings 300, Job_Skills 2,911).
- Known bug (open): preferred-skills `is_required=0` never triggers — generator uses one Requirements header.
- Git: `5d95e2f`, `97c9a0b`. Report: `docs/week5_report.md`.

**W6 — Matching** ✅
- 3 methods: skill overlap (Jaccard, 80/20 required/preferred), embedding (`all-MiniLM-L6-v2` cosine), hybrid (40/60).
- Persists to `Match_Results` (`src/ml/matching_engine.py`, 219 lines).
- No dedicated test file yet (gap, see §4).
- Git: `1d33a19`. Report: `docs/week6_report.md`.

**W7 — Readiness scoring** 🔄 (in progress, uncommitted)
- `src/ml/scoring_engine.py` (255 lines) + `scripts/run_scoring.py` — 5-component explainable score persisted to `Career_Readiness`.
- **Gate:** commit W7, add `tests/unit/test_scoring_engine.py`, write `docs/week7_report.md`.

**W8 — Power BI** ⬜
- Point Power BI at `v_fact_candidate_match` + dims (zero joins — pre-joined).
- Deliver: `.pbix` + DAX exports + a "readiness by role / skill-gap heatmap" story.
- **Gate:** every dashboard question must be answerable from the fact view alone.

### Phase 3 — AI Layer (PLANNED)

**W9 — Embeddings** ⬜
- Standardize `sentence-transformers` usage; embed resume text + JD text + KB chunks; decide storage (Chroma).
- **Gate:** embedding quality check (retrieval recall on a golden set).

**W10 — RAG** ⬜
- Chunking strategy, hybrid search (BM25 + dense), rerank, citations, faithfulness eval.
- Local stack: Ollama + Chroma (private, $0). See [`rag.md`](./rag.md).
- **Gate:** faithfulness ≥ 0.80 on the eval set.

**W11 — AI agents** ⬜
- Advisor, Learning Planner, Interview Coach (+ supporting agents per [`agents.md`](./agents.md)).
- Each agent: responsibilities, prompt, tools, memory, failure handling, eval.

**W12 — Streamlit app** ⬜
- Candidate-facing UI: upload resume → readiness + gaps + roadmap.
- **Gate:** score→plan session completion ≥ 70%.

### Phase 4 — Productization (PLANNED)

**W13 — Testing hardening** ⬜
- Test pyramid audit; add missing `test_matching_engine.py`, `test_scoring_engine.py`; LLM/prompt tests.

**W14 — Optimization** ⬜
- Latency (embedding caching, DB index check), prompt/retrieval tuning, cost check (still $0).

**W15 — Docs** ⬜
- `docs/architecture.md`, `CONTRIBUTING.md`, user guide; **complete the specs tree** (§5).

**W16 — Deploy + portfolio** ⬜
- Docker-compose (MySQL + app + optional Ollama), CI green, portfolio pack per [`portfolio.md`](./portfolio.md).

---

## 3. Phase gates

| Gate | Entry criteria | Exit criteria |
|---|---|---|
| **P1 → P2** | Schema + 600 resumes + parser F1 ≥ 0.80 | ✅ met (F1 0.969) |
| **P2 → P3** | Matching + scoring working, BI views fed | 🔄 W7 scoring commit + tests |
| **P3 → P4** | RAG faithful, agents functional, app usable | ⬜ |
| **P4 → done** | CI green, Docker up, docs complete | ⬜ |

## 4. Known gaps / open items (tracked, not hidden)

1. **W5 bug:** preferred skills never split → `is_required=0` dead path (`docs/week5_report.md` §9.2).
2. **No test file** for matching engine (W6).
3. **`match_method` enum drift (W6):** `sql/ddl/02_tables.sql` defines
   `ENUM('tfidf','embedding','hybrid')` but `src/ml/matching_engine.py:189`
   writes `method="skill_overlap"` — an INSERT for the overlap method would
   fail under strict mode. Fix the enum (add `'skill_overlap'`) or align the
   code; add a regression test. Flagged from `specs/database.md` §2.4.
4. **`model_version` drift (W7):** `scoring_engine.py` dataclass defaults
   `model_version="v1.0"` while `sql/ddl/02_tables.sql` defaults `'v0.1'` —
   reconcile to one value before Week-7 scores persist. Flagged from
   `specs/ml.md` §3.3.
3. **Week 7 scoring** untracked in git — commit it.
4. **Real corpora** open: Kaggle resume + Glassdoor JD download + PII scrub (`docs/research.md` §7 items 2–3).
5. **No stored procs/triggers** anywhere — defer to v2 (documented in [`database.md`](./database.md) once authored).
6. **ruff/mypy pinned but unconfigured** — add config in W13.

## 5. Spec tree completion (aligned to Phase 4)

The `specs/` tree authoring order (see [`README.md`](./README.md#7-authoring-order-dependency-first))
finishes by **W15**, so implementation weeks can cite specs as they land. When
`[planned]` items flip to `[implemented]`, update **this** file (status anchor),
the owning spec, and `traceability.md`.

## 6. Top risks & mitigations (full context in [`vision.md`](./vision.md#55-risks))

| Risk | Severity | Mitigation | Owner week |
|---|---|---|---|
| Synthetic-only eval → parser overfit | Med | Real corpora + scrubber (open item) | W2, W14 |
| Taxonomy drift | Med | Versioned YAML + changelog | ongoing |
| Local-only ≠ scale in interviews | Med | Enterprise specs + diagrams tell the design story | W15 |
| LLM dependency lands late | Low | Core analytics independent of LLM | W9–11 |
| W5 preferred-skill bug silently ships | Low | Fix + regression test | W14 |
