---
spec: agents
status: draft
owns_req_ids: [REQ-AGT-*]
depends_on: [llm_gateway, rag]
updated: 2026-08-02
---

# AI Agents — Career Intelligence Engine

> Enterprise multi-agent system. Ten agents. Each defines: responsibilities,
> inputs, outputs, prompt, memory, tools, failure handling, evaluation
> metrics, monitoring, communication protocol.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-AGT-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

**Build state:** **`[planned]` W11.** The intelligence these agents need is
**already implemented as non-agent engines** (parsers, matching, scoring —
[`ml.md`](./ml.md) §2–3) and the grounding layer is designed ([`rag.md`](./rag.md),
[`llm_gateway.md`](./llm_gateway.md)). v1's agents are **deterministic
orchestrators** over those engines + RAG + a local LLM — not free-wheeling
autonomous loops. Autonomous orchestration frameworks are `[deferred]`.

---

## 1. Orchestration philosophy — deterministic first

```mermaid
flowchart TB
    U["User / App"] -->|"goal"| ORCH["Orchestrator\n(deterministic plan)"]
    ORCH --> AG1["Resume Agent"]
    ORCH --> AG2["Job Analysis Agent"]
    ORCH --> AG3["Matching Agent"]
    ORCH --> AG4["Skill Gap Agent"]
    AG1 & AG2 & AG3 & AG4 --> ENG["Existing engines\n(parse / match / score)"]
    ENG --> AG5["Career Advisor"]
    AG5 --> AG6["Learning Planner"]
    AG5 --> AG7["Interview Coach"]
    ENG --> AG8["Market Intelligence Agent"]
    ENG --> AG9["Analytics Agent"]
    AG5 & AG6 & AG7 & AG9 --> AG10["Report Generator"]
```

**Why deterministic over autonomous:** the platform's promise is *explainable,
auditable* guidance. A deterministic orchestration (the tool says what it did,
in what order) is auditable and testable; an autonomous agent that "decides
its own path" breaks the evidence chain. Autonomous exploration is a v2
surface on top of the same tools.

**Grounding rule:** agents **never invent facts** — every number comes from an
engine (deterministic) or a cited RAG source (REQ-RAG-003); the LLM composes
and phrases, it does not generate data. This is enforced by the gateway's
grounding check ([`llm_gateway.md`](./llm_gateway.md) §7).

---

## 2. The ten agents

Each agent spec follows one template: **responsibilities · inputs · outputs ·
prompt · memory · tools · failure handling · evaluation · monitoring ·
communication.**

### AGT-01 Resume Agent `[planned]`
| Field | |
|---|---|
| **Responsibilities** | convert a resume upload into a structured, evidence-tagged candidate profile |
| **Inputs** | PDF/DOCX bytes |
| **Outputs** | structured profile → Candidates/Resumes/Education/Experience/Projects/Certifications/Candidate_Skills |
| **Prompt** | extraction instructions (structural, format-agnostic) |
| **Memory** | reads prior parse history (idempotent re-parse) |
| **Tools** | `parse_resume` (wraps [`src/nlp/*`](./ml.md) REQ-RES-*) |
| **Failure** | unparseable file → structured error, `parsed_status='failed'`, no partial rows |
| **Evaluation** | parse F1 ≥ 0.80 (current 0.969) |
| **Monitoring** | parse latency, failure rate, evidence-tag distribution |
| **Communication** | writes profile → shared DB state → downstream agents |

### AGT-02 Job Analysis Agent `[planned]`
| Field | |
|---|---|
| **Responsibilities** | convert a JD into a structured job profile (skills, seniority, role) |
| **Inputs** | JD text/URL (v2) |
| **Outputs** | Job_Postings + Job_Skills (required/preferred) |
| **Prompt** | extraction + section-parse instructions |
| **Memory** | dedup by content_hash |
| **Tools** | `analyze_job` (wraps [`src/nlp/jd_parser.py`](./ml.md) REQ-JD-*) |
| **Failure** | partial parse → retain title, flag gaps |
| **Evaluation** | JD parse F1 ≥ 0.80 (current 0.921) |
| **Monitoring** | JD volume, dedup rate |
| **Communication** | writes profile → matching + market agents |

### AGT-03 Matching Agent `[planned]` (REQ-AGT-004)
| Field | |
|---|---|
| **Responsibilities** | score candidate↔role compatibility |
| **Inputs** | candidate profile, target roles |
| **Outputs** | ranked matches with explainable sub-scores |
| **Prompt** | method selection (overlap/embedding/hybrid) |
| **Memory** | prior match history |
| **Tools** | `match` (wraps [`src/ml/matching_engine.py`](./ml.md) REQ-ML-001) |
| **Failure** | missing skill data → degrade to available signal, flag |
| **Evaluation** | monotonicity with skill overlap; no test file yet (roadmap §4.2) |
| **Monitoring** | score distribution, method mix |
| **Communication** | Match_Results → advisor + analytics |

### AGT-04 Skill Gap Agent `[planned]` (REQ-AGT-004)
| Field | |
|---|---|
| **Responsibilities** | compute the candidate's gap vs role requirements + market |
| **Inputs** | candidate skills, role requirements, market demand |
| **Outputs** | prioritized gap list with evidence + market frequency |
| **Prompt** | gap-prioritization rubric (required > market-demand > preferred) |
| **Memory** | read-only over match/scoring data |
| **Tools** | `compute_gap` (derives from Match_Results + role_market) |
| **Failure** | empty role market → fall back to taxonomy requirements |
| **Evaluation** | gap accuracy vs held-out labels |
| **Monitoring** | gap-closure rate over time |
| **Communication** | gaps → advisor, learning planner |

### AGT-05 Career Advisor `[planned]` (REQ-AGT-001) — the flagship
| Field | |
|---|---|
| **Responsibilities** | answer "where do I stand, why, what next?" in natural language, grounded |
| **Inputs** | readiness breakdown, gaps, top-fit roles |
| **Outputs** | cited explanation + prioritized recommendations |
| **Prompt** | advisor persona; grounding rule (never invent numbers); citations required |
| **Memory** | short-term session + long-term candidate profile (DB) |
| **Tools** | `explain_readiness`, `retrieve` (RAG), `recommend` |
| **Failure** | grounding check fails → re-retrieve, never "best effort" answer |
| **Evaluation** | faithfulness ≥ 0.80, answer relevance ≥ 0.80 |
| **Monitoring** | hallucination flags, recommendation acceptance |
| **Communication** | consumes gap/match agents; feeds planner + report |

### AGT-06 Learning Planner `[planned]` (REQ-AGT-002)
| Field | |
|---|---|
| **Responsibilities** | turn gaps into a sequenced learning roadmap |
| **Inputs** | prioritized gaps, candidate context |
| **Outputs** | ordered plan (skills → resources → projects → milestones) |
| **Prompt** | pedagogy + dependency ordering (prerequisite-first) |
| **Memory** | reads plan history to avoid repetition |
| **Tools** | `plan_learning`, `retrieve` (RAG for resources) |
| **Failure** | unknown gap → skip with reason |
| **Evaluation** | plan feasibility (human review), coverage of gaps |
| **Monitoring** | plan completion rate |
| **Communication** | consumes skill-gap; feeds report generator |

### AGT-07 Interview Coach `[planned]` (REQ-AGT-003)
| Field | |
|---|---|
| **Responsibilities** | simulate role-specific interviews + feedback |
| **Inputs** | target role, candidate skills, readiness |
| **Outputs** | question set, session, scored feedback |
| **Prompt** | interviewer persona + rubric grounded in role requirements |
| **Memory** | session history (short-term) |
| **Tools** | `generate_questions`, `score_response` |
| **Failure** | off-topic response → redirect prompt |
| **Evaluation** | feedback quality (human eval) |
| **Monitoring** | session count, avg score improvement |
| **Communication** | reads role requirements; feeds report |

### AGT-08 Market Intelligence Agent `[planned]` (REQ-AGT-004)
| Field | |
|---|---|
| **Responsibilities** | summarize skill demand/supply from the JD corpus |
| **Inputs** | Job_Postings + Job_Skills + taxonomy |
| **Outputs** | demand heatmaps, trend snapshots, role-market summaries |
| **Prompt** | analyst persona; numbers from data only |
| **Memory** | market snapshot versioning |
| **Tools** | `market_summary` (SQL over Job_Skills) |
| **Failure** | stale corpus → flag freshness |
| **Evaluation** | derived stats match direct SQL (correctness) |
| **Monitoring** | market drift signals |
| **Communication** | feeds advisor + analytics |

### AGT-09 Analytics Agent `[planned]` (REQ-AGT-004)
| Field | |
|---|---|
| **Responsibilities** | answer analytical questions with SQL over the star views |
| **Inputs** | natural-language analytics question |
| **Outputs** | answer + chart-ready data (or the SQL used) |
| **Prompt** | SQL-generation persona constrained to read-only views |
| **Memory** | query history (avoid repeats) |
| **Tools** | `query_views` (read-only over `v_fact_*`, REQ-DB-002) |
| **Failure** | invalid SQL → regenerate, bounded retries |
| **Evaluation** | SQL correctness vs golden queries |
| **Monitoring** | query latency, error rate |
| **Communication** | feeds report generator + BI |

### AGT-10 Report Generator `[planned]` (REQ-AGT-004)
| Field | |
|---|---|
| **Responsibilities** | compose the candidate-facing readiness report |
| **Inputs** | readiness + gaps + matches + plan + interview feedback |
| **Outputs** | structured, cited, shareable report (Markdown/PDF v2) |
| **Prompt** | report-writer persona; every section cites its source agent |
| **Memory** | reads all downstream agent outputs |
| **Tools** | `compose_report` |
| **Failure** | missing section → emit with explicit gap, never fabricate |
| **Evaluation** | completeness, citation accuracy |
| **Monitoring** | report generation time, export rate |
| **Communication** | terminal agent → app/export |

---

## 3. Communication protocol

```mermaid
flowchart LR
    A["Agent"] -->|"structured message"| B["Shared DB state\n(operational tables)"]
    A -->|"tool call"| T["Engine / RAG / Gateway"]
    B --> C["Downstream agent"]
```

| Channel | Mechanism | Why |
|---|---|---|
| **Shared DB state** | agents write/read the operational tables | durable, auditable, queryable — the evidence chain |
| **Tool calls** | deterministic engines + RAG + gateway | correctness over free-form |
| **Structured handoffs** | typed message between agents (JSON) | testable contracts |

**No agent talks to another by free text.** All handoffs are typed records —
the same reason the DB schema is strict 3NF ([`database.md`](./database.md) §2).

## 4. Failure handling & evaluation (per-agent)

Failure handling is per-agent in the table above; the cross-cutting rules:

1. **Never fabricate.** A missing input → degrade + flag, or refuse, never invent.
2. **Bounded retries.** Tool failures retry (idempotent-safe) then surface.
3. **Eval is per-agent and wired to the traceability matrix** (REQ-AGT-*).
4. **Monitoring per agent** — latency, error rate, and agent-specific KPI
   (faithfulness, completion, acceptance) via the [`mlops.md`](./mlops.md) dashboard.

## 5. Build steps (W11)

| Step | Deliverable | Gate |
|---|---|---|
| 1 | orchestrator skeleton (deterministic plan executor) | agent contract tests |
| 2 | AGT-05 Career Advisor + AGT-06 Learning Planner | faithfulness ≥ 0.80 |
| 3 | AGT-07 Interview Coach | human-eval feedback quality |
| 4 | supporting agents (01–04, 08–10) over existing engines | correctness vs engine |
| 5 | report generator + app integration (W12) | report completeness |

## 6. Cross-references

| Spec | Relation |
|---|---|
| [`llm_gateway.md`](./llm_gateway.md) | unified API, prompts, grounding, memory |
| [`rag.md`](./rag.md) | retrieval the advisor/planner use |
| [`ml.md`](./ml.md) | the engines agents orchestrate |
| [`database.md`](./database.md) | shared-state comms layer |
| [`security.md`](./security.md) | tool-call authorization, injection |
| [`mlops.md`](./mlops.md) | per-agent monitoring |
| [`roadmap.md`](./roadmap.md) | W11 |
