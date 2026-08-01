---
spec: rag
status: draft
owns_req_ids: [REQ-RAG-*]
depends_on: [ml, architecture]
updated: 2026-08-02
---

# RAG Architecture — Career Intelligence Engine

> Enterprise RAG: chunking strategy, embedding models, vector database,
> metadata schema, hybrid search (BM25 + dense), reranking, query rewriting,
> context filtering, citation generation, grounded answers, faithfulness /
> context-precision / context-recall evaluation, latency optimization, caching,
> incremental indexing, knowledge versioning.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state

- **`[planned]`** — Weeks 9–10. Local-first: Ollama + Chroma + `sentence-transformers`
  (pinned in `requirements-ml.txt`). No RAG code yet (`src/rag/` is an empty stub).
- Knowledge-base sources (from `docs/research.md` §4): the taxonomy, ~50 curated
  career-roadmap articles, and the JD corpus (chunked + embedded).
- `OLLAMA_HOST` / `OLLAMA_MODEL` already in `.env.example` (marked inactive).

## Domain coverage (to be authored one-by-one)

- Chunking strategy (sizes, overlap, structure-aware).
- Embedding model choice + storage (Chroma) + metadata schema.
- Hybrid search (BM25 + dense), reranking, query rewriting, context filtering.
- Citation generation + grounding + faithfulness/context metrics (target ≥ 0.80).
- Latency/caching, incremental indexing, knowledge versioning.

## Authoring

Depends on [ml](./ml.md) (embeddings) + [architecture](./architecture.md).
Cross-refs to: [llm_gateway](./llm_gateway.md), [agents](./agents.md),
[security](./security.md) (prompt injection), [roadmap](./roadmap.md#w9-w10).
Run the Consistency Contract before writing.
