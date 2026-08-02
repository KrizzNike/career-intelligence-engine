---
spec: readme
status: approved
owns_req_ids: []
depends_on: []
updated: 2026-08-02
---

# Career Intelligence Engine — Living Architecture Specs

> This directory is the **single source of truth** for the Career Intelligence
> Engine. Every coding agent and engineer **reads `specs/` before writing code**,
> and every spec change flows through the **Consistency Contract** below.

The platform: an **Explainable AI-powered Employability Intelligence Platform** —
skill assessment, career gap analysis, candidate↔job matching, and personalized
career guidance — "Google Maps for career development."

Target shape: production-grade enterprise documentation. Current state: a real,
working local-first build (Weeks 1–6 complete). The gap between those two is
deliberate and **explicitly marked** on every requirement.

---

## 1. Why a living spec instead of one big prompt

A single master prompt asks a model to "generate everything" — and drift is
inevitable: sections get compressed, requirements get skipped, and no two
sections agree. A **living architecture** fixes that with structure:

| Single prompt | Living `specs/` |
|---|---|
| One-shot output, frozen | Each spec authored one-by-one, then maintained |
| No cross-doc consistency | Consistency Contract runs before every write |
| Requirements repeated or lost | Each requirement has **one home**; others cite it by ID |
| No link to code | Every requirement carries a status badge + real code path |
| Dies after generation | Coding agents consume it throughout implementation |

---

## 2. The tree

| File | Owns | Status |
|---|---|---|
| [`README.md`](./README.md) | index · contract · conventions | ✅ approved |
| [`vision.md`](./vision.md) | product vision · business analysis | ✅ approved |
| [`roadmap.md`](./roadmap.md) | 16-week roadmap · phase gates · risks | ✅ approved |
| [`requirements.md`](./requirements.md) | req-ID registry (SRS) | ✅ 70 reqs |
| [`traceability.md`](./traceability.md) | REQ ↔ spec ↔ code ↔ test ↔ week | ✅ 70 rows |
| [`architecture.md`](./architecture.md) | C4 diagrams · services · API · standards | ✅ C1–C4 + CLI/API + standards |
| [`database.md`](./database.md) | ER · normalization · indexes · views · dictionary | ✅ 15 tables + 5 views |
| [`data_engineering.md`](./data_engineering.md) | ETL/ELT · quality · lineage · governance | ✅ ETL + quality + manifest |
| [`ml.md`](./ml.md) | features · training · explainability · registry | ✅ matching + readiness |
| [`rag.md`](./rag.md) | chunking · hybrid search · citations · eval | ✅ design (W9–10) |
| [`llm_gateway.md`](./llm_gateway.md) | providers · routing · prompts · safety · memory | ✅ design (Ollama v1) |
| [`agents.md`](./agents.md) | 10 agents · orchestration · monitoring | ✅ 10 agents, W11 |
| [`security.md`](./security.md) | auth · encryption · injection · compliance | ✅ PII + LLM-sec + posture |
| [`mlops.md`](./mlops.md) | Docker · CI/CD · registry · monitoring | ✅ tests + CI + dashboards |
| [`portfolio.md`](./portfolio.md) | README · bullets · LinkedIn · interview guide | ✅ full pack |

`⬜ stub` files carry frontmatter + outline only. Each is filled **one-by-one**
(dependency order in §7) and **reviewed** before the next is started.

---

## 3. Status badges — truth over aspiration

Every requirement carries one badge, **verified against the repo, never asserted**:

| Badge | Meaning |
|---|---|
| `[implemented]` | Works today; badge must link a real code path + test path |
| `[partial]` | Part of it exists; the rest is linked as `[planned]` |
| `[planned]` | In-scope for the 16-week plan; cite the target week |
| `[deferred]` | Design documented, build deferred (v2+); cite the reason |

**Rule:** no `[implemented]` badge without a file link you have actually read.
When the code moves, the badge moves with it — never the reverse.

---

## 4. Requirement IDs

`REQ-<DOMAIN>-<NNN>` — e.g. `REQ-RES-001`, `REQ-JD-004`, `REQ-SEC-001`.

Domain prefixes:

| Prefix | Domain |
|---|---|
| `RES` | Resume intelligence |
| `JD` | Job-description intelligence |
| `MAT` | Matching |
| `CRS` | Career readiness scoring |
| `TAX` | Skill taxonomy |
| `DB` | Database / SQL |
| `DE` | Data engineering / governance |
| `ML` | Machine learning / explainability |
| `RAG` | Retrieval-augmented generation |
| `LLM` | LLM gateway / prompts / memory |
| `AGT` | AI agents / orchestration |
| `API` | API design |
| `SEC` | Security / compliance |
| `MLO` | MLOps / CI / deploy / monitoring |
| `APP` | Application / UI |
| `POR` | Portfolio / docs / interview |
| `NFR` | Non-functional (performance, reliability, cost, observability) |

Rules:

1. **One home per requirement.** `REQ-*` is *defined* in exactly one spec
   (its owner, per §2) and *cited* (by ID only) anywhere else.
2. IDs are registered in [`traceability.md`](./traceability.md) as they are created.
3. Never reuse or renumber an ID; supersede with a status change instead.

---

## 5. The Consistency Contract

**Run before authoring or updating ANY spec file.** Stop on any failure; fix
the drift before writing.

1. **Read** `specs/README.md` + every existing spec file (fresh context).
2. **Req-ID integrity** — grep all `REQ-*` references across `specs/`:
   - every ID cited exists in `traceability.md`;
   - no ID is *defined* (home) in more than one spec.
3. **Cross-reference integrity** — grep all spec→spec links: every target file
   and section anchor resolves.
4. **Badge truth** — spot-check every `[implemented]` / `[partial]` badge: the
   linked code path and test path exist (`ls` / `grep`).
5. **Touch tracking** — bump `updated:` in frontmatter of every file touched;
   update `traceability.md` whenever req-IDs or statuses change.
6. **Commit** with a conventional message scoped to the file, e.g.
   `specs: requirements — register REQ registry`, on the weekly git cadence.

A future `scripts/specs_check.py` may automate steps 2–4; today they are
manual discipline.

---

## 6. Cross-references

- Relative links between specs: `[requirements.md](./requirements.md#req-id-registry)`.
- Mermaid diagrams where a diagram carries meaning (GitHub renders natively —
  also a portfolio asset).
- Root `README.md` links here as the living source of truth.

---

## 7. Authoring order (dependency-first)

| Step | Spec | Depends on |
|---|---|---|
| 1 | `requirements.md` — register the req-ID registry | vision, roadmap |
| 2 | `traceability.md` — matrix | requirements |
| 3 | `architecture.md` | requirements |
| 4 | `database.md` | architecture |
| 5 | `data_engineering.md` | database |
| 6 | `ml.md` | database, data_engineering |
| 7 | `rag.md` | ml, architecture |
| 8 | `llm_gateway.md` | rag, architecture |
| 9 | `agents.md` | llm_gateway, rag |
| 10 | `security.md` | architecture, llm_gateway, database |
| 11 | `mlops.md` | everything |
| 12 | `portfolio.md` | everything |

Each is **one session, one doc, then stop for review.** The Consistency
Contract runs at the top of each session.

---

## 8. Git strategy

- Specs live in the same repo as the code, on the same weekly cadence.
- One spec change = one conventional commit (`specs: <file> — <scope>`).
- The tree bootstraps as one commit; each full authoring lands as its own.
- `traceability.md` may be touched in any spec commit (it is the matrix).
- Never commit `.env`, `credentials/`, or PII (root `.gitignore` governs).
