---
spec: agents
status: draft
owns_req_ids: [REQ-AGT-*]
depends_on: [llm_gateway, rag]
updated: 2026-08-02
---

# AI Agents — Career Intelligence Engine

> Enterprise multi-agent system. Ten agents: **Resume**, **Job Analysis**,
> **Matching**, **Skill Gap**, **Career Advisor**, **Learning Planner**,
> **Interview Coach**, **Market Intelligence**, **Analytics**, **Report
> Generator**. Each defines: responsibilities, inputs, outputs, prompt, memory,
> tools, failure handling, evaluation metrics, monitoring, communication
> protocol.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state

- **`[planned]`** — Week 11. Core *logic* already exists as non-agent services
  (parsers, matching, scoring); agents will orchestrate them + RAG + LLM.
- **`[deferred]`** — autonomous multi-agent orchestration framework; v1 is
  deterministic orchestration over the existing engines.

## Domain coverage (to be authored one-by-one)

- Agent registry: responsibilities/inputs/outputs/prompt/memory/tools/failure/
  eval/monitoring/comms — per agent (10 rows).
- Orchestration protocol (how agents call the existing engines + each other).
- Communication: shared DB state, tool calls, structured handoffs.
- Evaluation: per-agent metrics wired to `traceability.md` + `mlops.md`.

## Authoring

Depends on [llm_gateway](./llm_gateway.md) + [rag](./rag.md). Cross-refs to:
[architecture](./architecture.md), [ml](./ml.md) (existing engines the agents
drive), [security](./security.md). Run the Consistency Contract before writing.
