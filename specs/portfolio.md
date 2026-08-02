---
spec: portfolio
status: draft
owns_req_ids: [REQ-POR-*]
depends_on: [everything]
updated: 2026-08-02
---

# Portfolio — Career Intelligence Engine

> The interview-ready, portfolio-ready pack: README, architecture narrative,
> resume bullet points, LinkedIn post, presentation outline, interview guide,
> system walkthrough. This spec packages everything else in the tree.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-POR-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

**What already exists (verified):** root `README.md` (product narrative, setup,
16-week roadmap), weekly reports `docs/week{4,5,6}_report.md` (F1 metrics with
honest limitations), and this 14-file `specs/` tree. **What's `[planned]`**:
the polished bullets, LinkedIn post, presentation, interview guide (W15–16).

---

## 1. The story to tell

**The one-sentence pitch:**

> **Career Intelligence Engine** — an explainable AI-powered employability
> platform that tells a candidate *where they stand, why, which roles fit, and
> what to do next*, with every score decomposable to evidence.

**The arc for interviews:** a resume comes in → parsed to a structured profile
with evidence-tagged skills (F1 0.969) → matched against role requirements
(3 methods) → readiness decomposed into 5 explainable components → grounded
guidance via RAG + local LLM → analytics views that answer business questions
in one table. **Explainability is the through-line** — it's the design
decision that separates this from a black-box screener, and it's visible at
every layer (stored sub-scores, evidence tags, citations, source provenance).

## 2. Root README strategy — `[partial]` (REQ-POR-001)

The current `README.md` is a solid Phase-0 snapshot. W15 rewrite adds:

1. **The problem + the four questions** (from [`vision.md`](./vision.md) §1.4)
   — hook first, before any setup.
2. **The pipeline diagram** — one Mermaid flow: resume → parse → match → score
   → RAG → guidance → BI.
3. **Verified metrics badge row** — F1 0.969/0.921, 600 resumes, 300 JDs,
   14 tables, 5 star views, ~62 tests, 76 requirements.
4. **`specs/` callout** — the living architecture is the differentiator;
   link the Consistency Contract.
5. **A quick "see it work"** — the exact commands (`db_init` → `load_resumes`
   → `parse_resumes` → `run_matching` → `run_scoring`) so a reviewer lands a
   running system fast.

## 3. Resume bullet points — `[planned]` (REQ-POR-002)

Metrics-driven, interview-safe (each bullet maps to a spec + evidence):

| Bullet (active voice, metric-first) | Evidence |
|---|---|
| **Built an explainable AI employability platform**: resume + JD parsing, 3-method matching, and 5-component readiness scoring | [`ml.md`](./ml.md), [`requirements.md`](./requirements.md) |
| **Resume parser F1 96.9%** across 600 labeled PDFs/DOCX (hybrid NER + regex + taxonomy-alias matching, evidence-tagged skills) | `docs/week4_report.md`, REQ-RES-007 |
| **JD parser F1 92.1%** across 300 JDs (range-aware experience extraction, role classification, idempotent content-hash dedup) | `docs/week5_report.md`, REQ-JD-006 |
| **Designed a 14-table 3NF schema + star-schema analytics views**; Power BI answers business questions from one fact view | [`database.md`](./database.md), REQ-DB-001/002 |
| **Matching via skill-overlap, embedding cosine (sentence-transformers), and hybrid** with explainable sub-scores | [`ml.md`](./ml.md) §2 |
| **Readiness score decomposed into 5 explainable components** stored as columns — the explanation is the data | [`ml.md`](./ml.md) §3 |
| **~62 unit/integration tests** across 7 suites; DB tests degrade gracefully | [`mlops.md`](./mlops.md) §1 |
| **Synthetic-first data engineering**: 900 labeled docs, PII-scrubbed, provenance-manifested, idempotent ETL | [`data_engineering.md`](./data_engineering.md) |
| **Authored a 14-file living architecture spec** (C4 diagrams, req traceability matrix, consistency contract) | this `specs/` tree |

**Framing rules:** lead with outcome + metric; say "synthetic data" honestly
(it's a feature — labeled, PII-free, deterministic — not a weakness); name the
deferred enterprise surfaces (LLM gateway, cloud) as *designed, next* rather
than hiding them.

## 4. LinkedIn post — `[planned]` (REQ-POR-002)

**Draft (W15):** 3–6 short paragraphs + the pipeline diagram + 3–4 bullet
highlights + a "read the spec" link. Voice: builder, not braggart.

> I've spent 6 weeks building **Career Intelligence Engine** — an explainable
> AI platform that tells a fresh graduate exactly where they stand, why, and
> what to do next...
>
> • Resume parser at 96.9% F1 over 600 labeled resumes (PDF + DOCX)
> • JD analyzer at 92.1% F1 over 300 job descriptions
> • 5-component readiness score where every number decomposes to evidence
> • A 14-table schema + star views so dashboards answer questions in one query
>
> The differentiator? **Every score is explainable** — the platform's whole
> point is that a candidate should understand the answer, not just receive it.
> The living architecture spec (14 docs, 76 requirements, full traceability)
> is in the repo — feedback very welcome.

## 5. Presentation outline (15–20 min) — `[planned]` (REQ-POR-002)

| Min | Section | Source |
|---|---|---|
| 0–2 | **Problem** — rejection with no feedback; black-box screening | [`vision.md`](./vision.md) §1 |
| 2–4 | **The four questions** + product vision | [`vision.md`](./vision.md) §2 |
| 4–8 | **Architecture** — the pipeline, C4 context/component | [`architecture.md`](./architecture.md) §1–3 |
| 8–12 | **The engines** — parsing F1, matching 3 methods, readiness 5 components | [`ml.md`](./ml.md) |
| 12–14 | **Data** — synthetic-first, PII-free, provenance | [`data_engineering.md`](./data_engineering.md) |
| 14–16 | **Explainability** — the through-line (evidence tags → stored scores → citations) | cross-spec |
| 16–18 | **Live demo** — the runnable commands | [`mlops.md`](./mlops.md) §5 |
| 18–20 | **Roadmap + deferred enterprise surface** — gateway, agents, cloud | [`roadmap.md`](./roadmap.md) |

**Rule:** every slide has a number + a source; the demo is the recorded
command sequence, not a video of a prototype UI that doesn't exist yet.

## 6. Interview guide — `[planned]` (REQ-POR-002)

**Questions the project answers (with the spec to cite):**

| Question | Answer → Spec |
|---|---|
| "Walk me through your resume parser." | REQ-RES-* → [`ml.md`](./ml.md) + [`database.md`](./database.md) |
| "Why synthetic data?" | REQ-DE-001 → labeled, PII-free, balanced, deterministic |
| "How do you make scoring explainable?" | stored sub-scores + evidence tags → [`ml.md`](./ml.md) §3 |
| "What's your DB design?" | 3NF + star views + the one-fact-grain rationale → [`database.md`](./database.md) |
| "How would you scale this?" | idempotent pipeline → compose → cloud; the deferred gateway → [`mlops.md`](./mlops.md) |
| "How do you test an LLM system?" | prompt eval + grounding + injection corpus → [`mlops.md`](./mlops.md) §7 |
| "What's the hardest problem you solved?" | honest: the `match_method` enum drift caught by the specs — shows process, not just code |

**Honesty playbook:** the weekly reports already document limitations
(synthetic-only eval, preferred-skill split bug, count-proxy experience
scoring). Leading with these + the fix plan reads as senior, not weak.

## 7. System walkthrough — `[planned]` (REQ-POR-002)

The 10-minute recorded walkthrough (W16):

1. `smoke_test.py` — the stack boots, 5 OK.
2. `db_init.py` → 14 tables + 5 views + taxonomy seeded.
3. `load_resumes.py` → 600 candidates land, idempotently.
4. `parse_resumes.py` → 600 resumes parsed; `evaluate_parser.py` prints F1.
5. `run_matching.py` → matches persist with method + missing-skill lists.
6. `run_scoring.py` → readiness with 5 stored sub-scores.
7. Power BI (W8) → readiness-by-role + skill-gap from the fact view.
8. The `specs/` tree — show the traceability matrix + a req → code link.

**Why this walkthrough lands:** it demonstrates the *whole pipeline running
end-to-end with the metrics to prove it* — more credible for a data role than
a UI demo of a not-yet-built product.

## 8. Cross-references

| Spec | Relation |
|---|---|
| [`vision.md`](./vision.md) | the story + business analysis to tell |
| [`ml.md`](./ml.md) | the metrics behind every bullet |
| [`database.md`](./database.md) | schema + views for the walkthrough |
| [`mlops.md`](./mlops.md) | the runnable commands + test count |
| [`roadmap.md`](./roadmap.md) | W15 docs polish, W16 pack |
| [`traceability.md`](./traceability.md) | the req→code→test matrix to showcase |
