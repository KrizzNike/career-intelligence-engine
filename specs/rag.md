---
spec: rag
status: draft
owns_req_ids: [REQ-RAG-*]
depends_on: [ml, architecture]
updated: 2026-08-02
---

# RAG Architecture — Career Intelligence Engine

> Enterprise RAG: chunking, embedding models, vector database, metadata schema,
> hybrid search (BM25 + dense), reranking, query rewriting, context filtering,
> citation generation, grounded answers, faithfulness / context-precision /
> context-recall evaluation, latency optimization, caching, incremental
> indexing, knowledge versioning.

**Status badges:** `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)). **Req IDs:** owned here
are `REQ-RAG-*`; others cited by ID (registry: [`requirements.md`](./requirements.md)).

**Build state:** this layer is **`[planned]` (Weeks 9–10)** — `src/rag/` is an
empty stub today. The full enterprise design is documented here so the plan is
interview-ready; the v1 build is **local-first and private** (Ollama + Chroma,
$0 — REQ-NFR-001). Cloud scaling is `[deferred]`.

Anchors in the repo: `requirements-ml.txt` pins `chromadb==0.5.15`,
`langchain==0.3.4`, `langchain-community`, `langchain-ollama==0.2.0`,
`sentence-transformers==3.1.1`; `.env.example` reserves `OLLAMA_HOST` /
`OLLAMA_MODEL`. Knowledge sources: `docs/research.md` §4.

---

## 1. What RAG is for here

The analytics engines (matching, scoring) answer *"how well do I fit and why?"*
with numbers. RAG answers the **generative, open-ended questions** the numbers
can't: *"What should I do to become a Data Scientist?"*, *"Explain my gap in
SQL window functions"*, *"Draft my next project."*

```mermaid
flowchart LR
    KB["Knowledge base\n(taxonomy + curated articles + JD corpus)"] -->|"chunk + embed (W9)"| VS[(Chroma)]
    Q["Candidate question"] --> RR["Query rewriting\n(hybrid: BM25 + dense)"]
    VS --> RR
    RR --> RER["Reranker"]
    RER --> CTX["Context filtering"]
    CTX --> LLM["Ollama LLM"]
    LLM --> OUT["Grounded answer\n+ citations"]
    OUT --> GC["Grounding check"]
    GC -->|"pass"| FIN["Answer"]
    GC -->|"fail"| RER["re-retrieve"]
```

## 2. Knowledge base (REQ-RAG-001) — `[planned]` W10

Three sources, each with a distinct retrieval role:

| Source | Content | Role in retrieval |
|---|---|---|
| **Skill taxonomy** | `data/taxonomy/skill_taxonomy.yaml` | canonical role→skill paths; the ground truth for "what a role needs" |
| **Curated articles** | ~50 CC-licensed career-roadmap articles (archived locally, never redistributed) | narrative "how to get from X to Y" |
| **JD corpus** | 300 synthetic JDs (+ planned real Glassdoor) | the live market's wording of skill requirements |

**Why these three:** the taxonomy grounds *facts* (a role requires these
skills), the articles ground *guidance* (how careers progress), and the JDs
ground *market reality* (how employers phrase it). A question like "how do I
become a Data Scientist" is answered by composing all three.

## 3. Chunking strategy — `[planned]` W9

| Source | Chunker | Chunk size | Overlap | Rationale |
|---|---|---|---|---|
| Taxonomy | structure-aware (per node) | ~200–400 tok | 0 | each node is self-contained |
| Articles | section-aware (headings) | ~400–600 tok | 50–100 | section = coherent idea |
| JDs | section-aware (responsibilities/requirements) | ~300–500 tok | 50 | preserve skill clusters |

**Design principles:** chunk at *semantic boundaries* (headings, taxonomy
nodes), never mid-sentence; sizes tuned to the embedding model's ~256-token
context window (all-MiniLM-L6-v2); overlap on narrative text only. Metadata
carries provenance (source, section, license) so citations and governance hold.

## 4. Embedding models (REQ-RAG-005) — `[planned]` W9

| Model | Use | Why |
|---|---|---|
| `all-MiniLM-L6-v2` (primary) | chunk + query embeddings | already used by matching (REQ-ML-003) — one model, one embedding space; small (~80MB), fast, $0 |
| `bge-small-en-v1.5` (candidate) | rerank/second-pass | higher retrieval quality at similar cost — benchmark in W9 |
| Ollama local LLM | generation | private, no API cost, prompts under local control |

**Decision rule (W9 gate):** pick the primary embedder by retrieval-recall on
a golden set of 50 representative questions; do not add a second embedder
without measured benefit (embedding-space mismatch costs more than it saves).

## 5. Vector database — Chroma — `[planned]` W9

- **Why Chroma:** persistent, local, no server (fits the $0 / single-host
  constraint, REQ-NFR-001); pinned in `requirements-ml.txt`; Python-native.
- **Alternative considered:** FAISS (faster ANN, but no built-in persistence/
  metadata filtering), Qdrant/Weaviate (server-based, overkill at this scale),
  pgvector (would couple to MySQL 8 — a viable v2 migration path).
- **Migration path (v2):** `pgvector` — the operational DB already exists, and
  it merges relational + vector in one system; Chroma's metadata schema is
  designed to port 1:1.

### 5.1 Chroma metadata schema

```mermaid
erDiagram
    COLLECTION kb_articles {
        string id "chunk_id"
        string document "chunk text"
        vector embedding
        string source "taxonomy|article|jd"
        string section
        string license
        string version "kb_v1"
        string title
    }
```

Every chunk carries `source`, `license`, `version` — the governance triple
that powers filtering, citations, and knowledge versioning (§10).

## 6. Hybrid retrieval — BM25 + dense — `[planned]` (REQ-RAG-002) W9–10

| Method | Strengths | Where |
|---|---|---|
| **BM25** (lexical) | exact skill names, acronyms, jargon ("SQL", "PyTorch") | `langchain` retrievers / custom |
| **Dense** (semantic) | paraphrase, concept match | Chroma similarity search |

**Hybrid strategy:** run both, merge with weighted scores (Reciprocal Rank
Fusion — the standard, no tuning), cap the candidate set, then rerank.
**Why hybrid over dense-only:** skill names are precision-critical — BM25
catches exact tokens dense can blur, dense catches rephrasing BM25 misses.
For a skill-gap question this dual-recall is non-negotiable.

## 7. Reranking & query rewriting — `[planned]` W10

- **Reranker:** a cross-encoder (e.g. `bge-reranker-base`) over the top ~20
  hybrid candidates → top 3–5 context passages. Single-stage dense recall is
  not enough for grounded answers.
- **Query rewriting:** decompose multi-part questions into single-focus
  sub-queries ("gaps + next steps" → "what SQL skills do Data Scientists
  need" + "how to practice SQL window functions"); add role/industry filter
  from context. Rewriting is cheap (local LLM) and measurably lifts recall.

## 8. Context filtering & citation generation — `[planned]` (REQ-RAG-003)

- **Filtering:** drop chunks that fail a relevance threshold, violate source
  constraints (e.g. taxonomy-only for skill facts), or would exceed the
  context window; enforce a strict max context budget.
- **Citations:** every claim in the answer is tagged to its source chunk
  (`[1]`, `[2]`), and the answer JSON carries `citations: [{chunk_id, source,
  license}]`. Citations are **metadata-backed**, not LLM-hallucinated — the
  same structure as the analytics engines' evidence tags (REQ-RES-005).

## 9. Grounding & faithfulness evaluation — `[planned]` (REQ-RAG-004) W10

| Metric | What it measures | Target |
|---|---|---|
| **Faithfulness** | % of answer claims supported by context | ≥ 0.80 |
| **Context precision** | did the retrieved context contain only relevant info | ≥ 0.70 |
| **Context recall** | did retrieval surface all needed info | ≥ 0.75 |
| **Answer relevance** | did the answer address the question | ≥ 0.80 |

**Method:** an LLM-as-judge harness over a golden eval set (~50
questions × 3 answer variants), plus **grounding verification** — a
deterministic check that every citation resolves to a real chunk. The gate for
W10 is the metrics above, not "it looks right."

## 10. Latency, caching & indexing — `[planned]` W9–10

- **Latency budget:** < 2s p95 for a grounded answer on local CPU. Components:
  embed query (fast, cached) → hybrid retrieve (fast) → rerank (dominant cost)
  → generate (Ollama, variable). Mitigations: cap rerank candidates, cache
  query embeddings, stream generation.
- **Semantic caching:** cache (query-embedding → answer) for repeated
  questions (the app will see the same "how do I become X?" over and over).
- **Incremental indexing:** index by chunk hash; only re-embed changed chunks
  on knowledge-base update — a full re-embed is O(n) and wasteful.
- **Knowledge versioning:** each KB snapshot is tagged (`kb_v1`, `kb_v2`).
  Answers record the `kb_version` they were grounded in, so a version bump
  doesn't invalidate historical answers silently — same contract as
  `Career_Readiness.model_version` ([`database.md`](./database.md) §2.3).

## 11. Safety & injection — `[planned]` W10–11

- Retrieval is the **only** untrusted input path into the LLM. Every chunk
  passes moderation; the system prompt treats retrieved text as data, never
  instructions (prompt-injection defense — REQ-SEC-003).
- Output moderation + grounding check before an answer is returned
  (REQ-LLM-005). Full detail in [`security.md`](./security.md).

## 12. Build steps (W9–10)

| Step | Deliverable | Gate |
|---|---|---|
| W9 | embedder benchmark → pick primary | retrieval-recall ≥ 0.75 |
| W9 | Chroma collection + chunk pipeline + metadata | governance triple on every chunk |
| W10 | hybrid retriever + reranker + query rewriting | context recall ≥ 0.75 |
| W10 | generator + citations + grounding check | faithfulness ≥ 0.80 |
| W10 | eval harness + semantic cache | eval set green + p95 < 2s |

## 13. Cross-references

| Spec | Relation |
|---|---|
| [`ml.md`](./ml.md) | shared embeddings (REQ-ML-003) |
| [`llm_gateway.md`](./llm_gateway.md) | the Ollama/provider layer underneath |
| [`agents.md`](./agents.md) | agents call retrieval for guidance |
| [`security.md`](./security.md) | injection defense + moderation |
| [`mlops.md`](./mlops.md) | eval harness in CI, monitoring |
| [`roadmap.md`](./roadmap.md) | W9–10 |
