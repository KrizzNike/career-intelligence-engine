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
> views, Power BI views, warehouse layer, star/snowflake schema, data dictionary.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state (verified)

- **14 tables** (3NF): `Skill_Taxonomy`, `Skills`, `Skill_Alias`, `Candidates`,
  `Resumes`, `Education`, `Experience`, `Projects`, `Certifications`,
  `Candidate_Skills`, `Job_Postings`, `Job_Skills`, `Match_Results`,
  `Career_Readiness`, `Recommendations` — `sql/ddl/02_tables.sql`.
- **5 star views** for Power BI: `v_dim_candidate`, `v_dim_role`, `v_dim_skill`,
  `v_dim_date`, `v_fact_candidate_match` — `sql/views/star_schema.sql`.
- **6 hot-path indexes** — `sql/ddl/03_indexes.sql`.
- **Validation SQL** (V1–V7 integrity, A1–A6 analytical templates) — `sql/validation/`.
- **No stored procedures / triggers / events** yet — `[deferred]` (v2).

## Domain coverage (to be authored one-by-one)

- ER diagram (Mermaid) — operational layer + analytics layer.
- Normalization rationale (3NF write integrity vs star read speed).
- Constraints, naming conventions, idempotency, utf8mb4/UTC conventions.
- Stored procs/triggers/audit/history/materialized views — `[planned]`/`[deferred]`.
- Full data dictionary (grain, purpose, sample queries per table).
- Warehouse-layer options and why the star-view layer was chosen instead.

## Authoring

Depends on [architecture](./architecture.md). Primary ground truth:
`docs/data_model.md` (rationale), `sql/ddl/*`, `sql/views/star_schema.sql`.
Cross-refs to: [data_engineering](./data_engineering.md), [ml](./ml.md),
[security](./security.md), [roadmap](./roadmap.md#w3). Run the Consistency
Contract before writing.
