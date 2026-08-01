---
spec: llm_gateway
status: draft
owns_req_ids: [REQ-LLM-*]
depends_on: [rag, architecture]
updated: 2026-08-02
---

# LLM Gateway — Career Intelligence Engine

> Complete enterprise LLM layer: provider abstraction (Gemini, Groq, OpenAI,
> Anthropic, Ollama, Azure OpenAI), unified API, model registry, automatic /
> latency-aware / cost-aware / token-aware routing, load balancing, provider
> prioritization, failover, circuit breaker, retry + exponential backoff, rate
> limiting, quota management, API key rotation, health monitoring, token
> accounting, daily/monthly cost dashboards, provider benchmarking, prompt
> versioning/registry/templates/testing/evaluation, response validation,
> moderation, safety filtering, hallucination detection, grounding + citation
> verification, structured output + JSON-schema validation, conversation
> memory (long/short-term), context compression/summarization, semantic
> caching, observability, audit logs, request IDs.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state

- **`[planned]`** — Week 9–11 local path: **Ollama** only (private, $0).
- **`[deferred]`** — multi-provider routing, failover, circuit breaker, key
  rotation, cost dashboards, provider benchmarking (the enterprise surface;
  designed here, built v2).
- Local reality today: no LLM code; `OLLAMA_*` env vars reserved.

## Domain coverage (to be authored one-by-one)

- Provider abstraction + unified API + model registry.
- Routing (latency/cost/token aware), load balancing, prioritization, failover,
  circuit breaker, retry/backoff, rate limits, quotas, key rotation.
- Token accounting + usage/cost dashboards + benchmarking.
- Prompt lifecycle (versioning, registry, templates, testing, evaluation).
- Response safety (validation, moderation, hallucination detection, grounding,
  JSON-schema validation).
- Memory (short/long-term, compression, summarization) + semantic caching.
- Observability (logging, tracing, audit, request IDs, dashboards).

## Authoring

Depends on [rag](./rag.md) + [architecture](./architecture.md). Cross-refs to:
[agents](./agents.md), [security](./security.md) (injection, moderation),
[mlops](./mlops.md) (monitoring). Run the Consistency Contract before writing.
