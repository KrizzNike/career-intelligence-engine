---
spec: database
status: draft
owns_req_ids: [REQ-DB-*]
depends_on: [architecture]
updated: 2026-08-02
---

# Database Architecture — Career Intelligence Engine

> Production SQL design: ER, normalization, indexes, views, stored procedures,
> triggers, constraints, audit/history tables, analytics tables, materialized
> views, Power BI views, warehouse layer, star/snowflake schema, data
> dictionary. **This spec is the most `[implemented]`-heavy of the tree.**

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-DB-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

Ground truth: `sql/ddl/01_create_database.sql` · `02_tables.sql` ·
`03_indexes.sql`, `sql/views/star_schema.sql`, `sql/validation/*`,
`docs/data_model.md`. All verified 2026-08-02.

---

## 1. Two-layer architecture

```mermaid
flowchart TB
    subgraph OPS["OPERATIONAL LAYER — 3NF, write path (implemented)"]
        C["Candidates"] --> R["Resumes"]
        C --> E["Education"] & X["Experience"] & P["Projects"] & Crt["Certifications"]
        C --> CS["Candidate_Skills"] --> SK["Skills"] --> ST["Skill_Taxonomy"]
        JP["Job_Postings"] --> JS["Job_Skills"] --> SK
        C --> MR["Match_Results"]
        C --> CR["Career_Readiness"]
        C --> RC["Recommendations"]
    end
    subgraph ANAL["ANALYTICS LAYER — star schema, read path (implemented)"]
        DC["v_dim_candidate"] --> FC["v_fact_candidate_match"]
        DR["v_dim_role"] --> FC
        DS["v_dim_skill"] --> FC
        DD["v_dim_date"] --> FC
    end
    OPS --> ANAL
    BI["Power BI (W8)"] --> ANAL
```

**Why two layers?** Operational 3NF guarantees *write integrity* (no orphan
skills, no duplicated candidates) via FKs during ingestion/scoring — what the
Python engines write to. Analytics denormalizes for *read speed*: Power BI
renders a chart from one fact row without joining 6 tables (REQ-DB-002). This
is the pattern of Snowflake+dbt, BigQuery+Looker — and it means Week-8 BI is
"point at the views" (REQ-APP-002).

---

## 2. Operational layer — 14 tables, 3NF `[implemented]` (REQ-DB-001)

### 2.1 Table registry (verified in `sql/ddl/02_tables.sql`)

| # | Table | Grain (one row =) | Purpose |
|---|---|---|---|
| 1 | `Skill_Taxonomy` | one taxonomy node | 5-level hierarchy: industry→role→category→skill |
| 2 | `Skills` | one canonical skill | skill master list |
| 3 | `Skill_Alias` | one alias | alias→canonical resolution (REQ-RES-005) |
| 4 | `Candidates` | one person | platform entity |
| 5 | `Resumes` | one resume version | content_hash-keyed (REQ-RES-006) |
| 6 | `Education` | one degree per candidate | degree/field/institution/year |
| 7 | `Experience` | one job per candidate | work history |
| 8 | `Projects` | one project per candidate | portfolio |
| 9 | `Certifications` | one cert per candidate | certs (added as 14th for clean normalization) |
| 10 | `Candidate_Skills` | one candidate×skill (M:N bridge) | heart of matching + evidence |
| 11 | `Job_Postings` | one analyzed job | content_hash dedup |
| 12 | `Job_Skills` | one job×skill (M:N bridge) | required/preferred split |
| 13 | `Match_Results` | one candidate×job match | scored pair, UNIQUE |
| 14 | `Career_Readiness` | one candidate per scoring run | time-versioned readiness |
| 15 | `Recommendations` | one recommendation | generated actions, FK to readiness run |

> `docs/data_model.md` notes the guide named 13; `Certifications` is the 14th
> — extracting a cert into a TEXT column would block analytics.

### 2.2 Key relationships

- `Candidates (1) ──< (M) Resumes` — multiple resume versions.
- `Candidates (1) ──< (M) Candidate_Skills >── (1) Skills` — the matching bridge.
- `Skills (1) ──< (M) Skill_Taxonomy` — every skill references its node.
- `Job_Postings (1) ──< (M) Job_Skills >── (1) Skills` — market mirror.
- `Match_Results (candidate_id, job_id)` — UNIQUE scored pair.
- `Career_Readiness (candidate_id, scored_at)` — time-versioned (tracks score improving over time).
- `Recommendations.readiness_id` — FK to the scoring run that produced it
  (`ON DELETE SET NULL`); `readiness_id` is nullable (a recommendation may
  outlive a re-score).

### 2.3 The readiness table — explainability by schema

```mermaid
erDiagram
    CANDIDATES ||--o{ CAREER_READINESS : "scored"
    CAREER_READINESS {
        bigint id PK
        bigint candidate_id FK
        varchar target_role_id
        decimal readiness_score "composite 0-100"
        decimal tech_score "35%"
        decimal projects_score "25%"
        decimal experience_score "20%"
        decimal education_score "10%"
        decimal market_score "10%"
        varchar model_version "default v0.1"
        datetime scored_at
    }
```

Every sub-score is a column — **the explanation is stored, not derived at query
time.** Matches the ProjectGuide weights exactly (REQ-ML-002).

### 2.4 `Match_Results` — the scored pair

| Column | Type | Notes |
|---|---|---|
| `candidate_id` | BIGINT | FK |
| `job_id` | BIGINT | FK |
| `compatibility_score` | DECIMAL(5,2) | composite 0–100 |
| `skill_overlap_pct` | DECIMAL(5,2) | % of required skills present |
| `missing_skill_count` | INT | gap signal |
| `match_method` | ENUM('tfidf','embedding','hybrid') | method used |
| `scored_at` | DATETIME(3) | UTC |

> **Known drift (flagged):** the DDL enum is `'tfidf','embedding','hybrid'`
> but `matching_engine.py` writes `method="skill_overlap"` (line 189) — the
> stored enum does not include the value being written, so the `skill_overlap`
> run **would fail on INSERT** under strict mode. Fix in [`roadmap.md`](./roadmap.md) §4.

---

## 3. Normalization

- **Operational layer: 3NF** — every non-key column depends on the key, the
  whole key, nothing but the key. Skills, education, experience, projects are
  separate tables so a skill is never duplicated and a project can belong to
  one candidate with its own attributes.
- **Analytics layer: star schema** (below) — deliberately denormalized for reads.
- **`[deferred]` (v2):** a true data-warehouse layer (snowflake schema for
  `Skill_Taxonomy` deep hierarchy) would add nothing at v1 scale; the star
  *views* cover BI. REQ-DB-005 (stored procs) also deferred.

## 4. Constraints & conventions `[implemented]`

- **PKs** `BIGINT AUTO_INCREMENT`; FKs `ON DELETE CASCADE` (children of
  candidate) or `RESTRICT`/`SET NULL` (referenced masters) — deliberate per-edge.
- **Charset** `utf8mb4 / utf8mb4_unicode_ci` everywhere (accents, emoji, CJK
  — validated by V7).
- **Timestamps** UTC `DATETIME(3)`, `created_at`/`updated_at`.
- **Booleans** `is_*`/`has_*` as `TINYINT(1)`.
- **Enums** stored as `ENUM(...)` (never magic ints) — with the noted
  exception risk on `match_method` (§2.4).
- **Scores** `DECIMAL(5,2)` (0.00–100.00).
- **Naming** snake_case; tables plural; FK column `<table>_id`.

## 5. Indexes `[implemented]` (REQ-DB-003, `sql/ddl/03_indexes.sql`)

| Index | Table | Why |
|---|---|---|
| `idx_js_skill_job` | Job_Skills(skill_id, job_id) | skill→job lookups (matching) |
| `idx_cs_skill_cand` | Candidate_Skills(skill_id, candidate_id) | skill→candidate (market) |
| `idx_js_skill_importance` | Job_Skills(skill_id, importance) | required vs preferred filtering |
| `idx_alias_skill_lead` | Skill_Alias(skill_id) | alias resolution (REQ-RES-005) |
| `idx_ready_role_score` | Career_Readiness(candidate_id, scored_at DESC) | readiness trend (W7) |
| `idx_rec_skill_type` | Recommendations(candidate_id, rec_type) | per-candidate recommendation filtering |

InnoDB auto-indexes FKs, so `Candidate_Skills`/`Job_Skills` bridges are
covered for join order. `Skills(canonical_name)` UNIQUE + `Skill_Alias`
covered by `idx_alias_skill_lead`.

## 6. Analytics layer — 5 star views `[implemented]` (REQ-DB-002)

`sql/views/star_schema.sql`:

```mermaid
erDiagram
    v_dim_candidate ||--o{ v_fact_candidate_match : ""
    v_dim_role ||--o{ v_fact_candidate_match : ""
    v_dim_skill ||--o{ v_fact_candidate_match : ""
    v_dim_date ||--o{ v_fact_candidate_match : ""
    v_fact_candidate_match {
        bigint candidate_id FK
        bigint skill_id FK
        bigint role_id FK
        date date_id FK
        decimal match_score
        bool has_skill
        bool is_required_by_market
        bool gap_flag
    }
```

- **Grain:** one row per *(candidate, skill, role, date)* — a single fact table
  answers every dashboard question (skill counts, role match averages, biggest
  gaps, month-over-month readiness) by filtering + grouping.
- **Dims:** `v_dim_candidate` (target role, seniority band, skill/edu/exp/proj/
  cert counts), `v_dim_role` (industry, taxonomy node, market supply/demand
  counts), `v_dim_skill` (candidate + job counts), `v_dim_date`.
- **`gap_flag`** = candidate lacks a market-required skill → the skill-gap
  heatmap (REQ-APP-002).
- **Known limitation:** `v_dim_role`/fact hardcode `industry_id = 'data_analytics'`
  — a v2 generalization (add industry to the grain).

## 7. Power BI views (REQ-APP-002, W8)

The star views are pre-joined for Power BI *import mode*: the report connects
to the 5 views and renders with zero joins. Dashboard story target: readiness
by role, skill-gap heatmap, supply-vs-demand per skill, candidate distribution
by seniority band. `dashboards/powerbi/` is empty today — `.pbix` + DAX land
W8.

## 8. Stored procedures / triggers / events — `[deferred]` (REQ-DB-005)

None exist (`grep CREATE PROCEDURE|TRIGGER|EVENT` → zero). v1 relies on
application-side idempotency + validation SQL. **v2 design:** a `fn_compute_readiness`
procedure to centralize the score, a `trg_candidate_audit` trigger writing to
`Candidate_Audit`, and a nightly `EVENT` for analytics-view refresh. Not v1 —
scheduling is `[deferred]` (REQ-DE-006).

## 9. Audit / history / materialized views

- **`[deferred]` (v2):** `*_Audit` tables (trigger-written), `Resume_History`
  snapshots per parse, and materialized views for the analytics layer
  (refreshed by the nightly event). v1 keeps history implicitly via
  `Career_Readiness.scored_at` time-versioning and idempotent re-parse.

## 10. Validation SQL `[implemented]` (REQ-DB-004)

`sql/validation/01_data_validation.sql` — **V1–V7** integrity checks (14-table
completeness, row counts `Candidates==600`, orphan FKs, resume-cardinality,
skill coverage, `@synthetic.local` provenance, utf8mb4 charset).
`sql/validation/02_analytical_queries.sql` — **A1–A6** analytical templates
(skill popularity, role demand, role balance, top-skilled candidates,
skill-gap candidates, fact-view preview), each stating its business question.

## 11. Data dictionary & naming `[partial]` (REQ-DB-006)

Conventions are documented (DDL header + `docs/data_model.md`); a full
column-level dictionary is pending this spec's completion — see the stub →
full authoring of a `sql/data_dictionary.md` target (W15).

## 12. Data warehouse layer

v1 has **no DW product** — the star *views* over the 3NF core are the
analytics layer. **Why:** at 600/300-row corpus scale a warehouse is pure
overhead; the view layer already answers every business question (REQ-APP-002)
and costs $0 (REQ-NFR-001). **v2 (design noted):** `datamart_candidate_match`
materialized, plus Snowflake schema for the taxonomy depth.

## 13. Cross-references

| Spec | Relation |
|---|---|
| [`architecture.md`](./architecture.md) | the engines that write these tables (§3, §6) |
| [`ml.md`](./ml.md) | matching/scoring read/write these tables |
| [`data_engineering.md`](./data_engineering.md) | ETL fills them (idempotent) |
| [`security.md`](./security.md) | PII columns + audit |
| [`roadmap.md`](./roadmap.md) | W3 (schema), W7 (scoring), W8 (BI) |
