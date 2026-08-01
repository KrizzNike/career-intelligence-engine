---
spec: architecture
status: draft
owns_req_ids: [REQ-API-*]
depends_on: [requirements]
updated: 2026-08-02
---

# Architecture — Career Intelligence Engine

> System, component, deployment, and sequence views (Mermaid), service design,
> folder structure, API design, and engineering standards (coding, error
> handling, logging, config, secrets).

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Domain coverage (to be authored one-by-one)

- **C4 diagrams** — Context → Container → Component → Deployment (+ Sequence).
- **Pipeline architecture** — the real current shape: synthetic data →
  parsers → matching → scoring → analytics views → BI (code paths exist).
- **LLM/agent layer** — additive `[planned]` (Weeks 9–12): RAG, agents, app.
- **Folder structure** — mapped to the actual repo (`src/`, `sql/`, `scripts/`,
  `tests/`, `docs/`, `specs/`).
- **API design** — both the batch/CLI contract in use today and the future
  REST/HTTP surface (`REQ-API-*`).
- **Standards** — coding, error handling, logging, config, secrets
  (ruff/mypy currently pinned but unconfigured — `[partial]`).

## Authoring

Depends on [requirements](./requirements.md) (API reqs) + the real repo layout.
Cross-refs to: [database](./database.md), [ml](./ml.md), [rag](./rag.md),
[llm_gateway](./llm_gateway.md), [agents](./agents.md), [security](./security.md).
Run the Consistency Contract before writing.
