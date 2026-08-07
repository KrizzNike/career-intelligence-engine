---
spec: llm_gateway
status: draft
owns_req_ids: [REQ-LLM-*]
depends_on: [rag, architecture]
updated: 2026-08-02
---

# LLM Gateway — Career Intelligence Engine

> Complete enterprise LLM layer: provider abstraction, unified API, model
> registry, routing, failover, circuit breaker, retry/backoff, rate limiting,
> quota management, key rotation, token accounting, cost dashboards, provider
> benchmarking, prompt lifecycle, response safety, memory, semantic caching,
> observability.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-LLM-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

**Build state — honest:** this is the most enterprise-shaped spec in the tree,
and almost all of it is **not built**. v1 (`[planned]`, W9–11) is a **single
local provider (Ollama)**. The multi-provider cloud surface (routing,
failover, circuit breaker, cost dashboards, key rotation) is **`[deferred]`
(v2)** — designed in full here so the architecture is interview-ready, but
flagged as such on every requirement.

Anchor: `.env.example` reserves `OLLAMA_HOST=http://localhost:11434`,
`OLLAMA_MODEL=llama3.1`. `requirements-ml.txt` pins `langchain-ollama`.

---

## 1. The gateway concept

```mermaid
flowchart TB
    APP["Agents / RAG / App"] -->|"unified call"| GW["LLM Gateway"]
    subgraph GW["LLM Gateway (core)"]
        API["Unified API\n+ model registry"]
        ROUTE["Router\n(latency/cost/token)"]
        CIRCUIT["Circuit breaker"]
        RETRY["Retry + backoff"]
        RATE["Rate limiter\n+ quota"]
        KEYS["Key manager\n(rotation)"]
        PROM["Prompt registry\n+ versioning"]
        SAFE["Safety layer\n(moderation, grounding)"]
        MEM["Memory\n+ context mgmt"]
    end
    GW --> P1["Anthropic"]
    GW --> P2["OpenAI"]
    GW --> P3["Gemini"]
    GW --> P4["Groq"]
    GW --> P5["Ollama (v1)"]
    GW --> P6["Azure OpenAI (v2)"]
```

**Why a gateway:** the app must never bind to one provider. A gateway turns
"which model answers this" into a routing decision, not a code change — it
absorbs provider churn, keeps keys out of the app, and gives a single place
for safety, accounting, and observability. The master prompt's full surface is
the v2 shape; v1 uses the same core with one provider.

## 2. Unified API + model registry — `[planned]` core / `[deferred]` multi-provider

### 2.1 Unified call contract (one interface, all providers)

```
POST /v1/complete
{
  "model": "data-career-advisor",       // logical name, not provider id
  "messages": [...],
  "tools": [...],                       // agent tool calls
  "response_format": { "json_schema": {...} },
  "memory": { "session_id": "...", "use_long_term": true },
  "grounding": { "sources": ["kb", "taxonomy"] },
  "max_tokens": 1024,
  "stream": true
}
```

The app calls **logical models** (`data-career-advisor`); the registry maps
logical → concrete provider+model per policy. This is what makes provider
swapping a config change, not a refactor (REQ-LLM-002).

### 2.2 Model registry

| Logical model | v1 (planned) | v2 (deferred) |
|---|---|---|
| `resume-embed` | sentence-transformers (local) | any embedder |
| `rag-generator` | Ollama `llama3.1` | routed provider |
| `advisor` | Ollama | routed |
| `interview-coach` | Ollama | routed |
| `classifier/checker` | Ollama | cheap routed model |

Registry entries carry: provider, model, context window, cost/token,
max_tokens, latency percentile, capability flags (tools? json? streaming?),
routing weight. The registry is the single source a router consults.

## 3. Routing — `[deferred]` (v2) (REQ-LLM-003)

| Policy | What it optimizes | Inputs |
|---|---|---|
| **Latency-aware** | p50/p95 per provider | live health + latency telemetry |
| **Cost-aware** | $/call | token price per provider |
| **Token-aware** | fit the prompt to a model's window | prompt token count |
| **Provider prioritization** | preferred order | config policy |
| **Load balancing** | spread across healthy endpoints | health state |

**v1 note:** with one local provider, routing collapses to "Ollama or fallback
to a deterministic answer." The router is still built (single-provider trivial
case) so v2 adds providers, not architecture.

## 4. Resilience — `[deferred]` (v2) (REQ-LLM-003)

- **Failover:** on provider error → next healthy provider per priority.
- **Circuit breaker:** after N consecutive failures → open (trip) for a
  cooldown, half-open probe, close on success. Prevents hammering a dead
  provider.
- **Retry + exponential backoff:** idempotent-safe retries (3–5 attempts,
  jittered backoff), only on retryable errors (429/5xx/network), never on 400s.
- **Rate limiting + quota:** per-tenant/user token + request budgets; a burst
  into one tenant never starves another.
- **Key manager + rotation:** keys stored encrypted (secrets manager, v2),
  rotated on schedule or on breach, zero-downtime rotation via registry swap.

> **Why deferred:** all of this solves *multi-provider production* problems.
> v1 (local Ollama, single user, $0) has no provider to fail over, no key to
> rotate, no cross-tenant quota. Building it now would be speculative —
> documented, not shipped (blueprint + status).

## 5. Token accounting & cost — `[deferred]` (v2) (REQ-LLM-006)

- **Accounting:** every call logs `{request_id, model, prompt_tokens,
  completion_tokens, total_tokens, latency, cost}` → the token ledger table.
- **Daily usage tracking** + **monthly cost dashboard** per logical model /
  provider / tenant.
- **Provider benchmarking:** periodic eval — same prompt set across providers,
  scoring quality + cost + latency → informs routing weights.
- **v1:** Ollama is free; accounting is a log line, not a bill. The schema
  above is designed so v1 logs slot straight into the v2 ledger.

## 6. Prompt lifecycle — `[planned]` W11 (REQ-LLM-004)

```mermaid
flowchart LR
    EDIT["Author prompt"] --> REG["Prompt registry\n(prompt_id + version)"]
    REG --> TMPL["Templates\n+ variables"]
    TMPL --> TEST["Prompt tests\n(unit cases)"]
    TEST --> EVAL["Prompt evaluation\n(LLM-as-judge on golden set)"]
    EVAL -->|"promote"| PROD["Versioned deployment"]
    PROD -->|"regression"| EVAL
```

| Concern | v1 (planned) | v2 (deferred) |
|---|---|---|
| **Prompt registry** | versioned `.md`/`.yaml` prompt files under `src/prompts/` | DB-backed registry + API |
| **Templates** | structured with variables (never string-built) | same + hydration service |
| **Prompt testing** | unit tests asserting key behaviors | full eval harness in CI |
| **Prompt evaluation** | LLM-as-judge on ~50 golden Qs | provider-benchmarked matrix |
| **Versioning** | `prompt_id` recorded on every generation | full lineage to answer |

**Why a registry:** prompts are code with drift risk. Versioning + tests means
a prompt change is a reviewable, revertible artifact — and every answer can be
traced to the exact prompt version that produced it (same philosophy as
`Career_Readiness.model_version`, [`database.md`](./database.md) §2.3).

## 7. Response safety — `[planned]` W10–11 (REQ-LLM-005)

| Layer | What it does |
|---|---|
| **Response validation** | structural: expected schema/fields present |
| **JSON-schema validation** | `response_format` enforced; retry once on schema failure |
| **Moderation / safety filtering** | block harmful content in/out (local classifier) |
| **Hallucination detection** | claim-level: is each claim grounded in retrieved context? |
| **Grounding verification** | every citation resolves to a real chunk (deterministic) |
| **Citation verification** | answer cites only retrieved sources, never invented ones |

Grounded-answer flow (from [`rag.md`](./rag.md) §9): generate → validate →
moderate → grounding-check → on failure re-retrieve, never "best effort."
This is the product's trust guarantee — an explainable career platform that
hallucinates loses its entire reason to exist.

## 8. Memory & context — `[planned]` W11

| Memory type | v1 (planned) | Mechanism |
|---|---|---|
| **Short-term** | session conversation context | in-memory session window |
| **Long-term** | candidate profile + prior recommendations | the operational DB (already there) |
| **Context compression** | summarize older turns to fit window | local LLM summarize step |
| **Context summarization** | rolling summary per session | stored with session |

**Why DB-backed long-term memory:** the candidate's *entire* profile is
already in MySQL (`Candidate_Skills`, `Career_Readiness`, `Recommendations`).
Long-term "memory" is a retrieval over that — grounded in real persisted
state, not an LLM's recollection. Short-term is the only truly ephemeral layer.

## 9. Semantic caching — `[planned]` W10

Cache `(query-embedding → answer)` for repeated questions (the app will see
the same "how do I become a Data Scientist?" constantly). Key: embedding
similarity above a threshold, with `kb_version` in the cache key so a
knowledge-base bump doesn't serve stale answers (§10 of [`rag.md`](./rag.md)).
Variant answers (per-candidate differences) cache only the shared grounding,
not the whole response.

## 10. Observability — `[planned]` (W11) / `[deferred]` (v2 depth)

| Signal | v1 (planned) | v2 (deferred) |
|---|---|---|
| **Logging** | request_id → structured log per call | + full trace |
| **Tracing** | per-call latency breakdown | distributed tracing |
| **Audit logs** | prompt_id + model + answer for compliance | + retention policy |
| **Request IDs** | every call gets one (correlate across layers) | same |
| **Dashboards** | latency, error rate, token usage | + cost, provider benchmarks |

The request_id contract starts now (it's what `security.md` audit + the token
ledger both key on) even though the dashboard breadth is v2.

## 11. Build steps

| Step | Deliverable | Status |
|---|---|---|
| W9 | Ollama connection + unified-call wrapper (single provider) | `[planned]` |
| W10 | prompt registry + templates + first eval set | `[planned]` |
| W10 | safety layer (moderation + grounding check) | `[planned]` |
| W11 | memory (short-term session + DB long-term) | `[planned]` |
| W11 | semantic cache | `[planned]` |
| v2 | multi-provider routing, failover, circuit breaker, key rotation, cost dashboards | `[deferred]` |

## 12. Cross-references

| Spec | Relation |
|---|---|
| [`rag.md`](./rag.md) | the generator + grounding this gateway powers |
| [`agents.md`](./agents.md) | agents call the gateway's unified API |
| [`security.md`](./security.md) | injection defense, moderation, audit |
| [`mlops.md`](./mlops.md) | monitoring dashboards, eval in CI |
| [`roadmap.md`](./roadmap.md) | W9–11 |
