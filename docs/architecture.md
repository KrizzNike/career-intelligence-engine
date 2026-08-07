# Architecture

The Career Intelligence Engine is a local-first decision-support platform. A
resume and a job description are parsed into evidence-tagged structured data,
then matching and readiness engines generate explainable scores. A grounded
guidance layer turns the structured evidence into next steps.

```mermaid
flowchart LR
    R[Resume] --> P[Resume parser]
    J[Job description] --> JP[JD parser]
    P --> DB[(MySQL)]
    JP --> DB
    DB --> M[Matching engine]
    DB --> S[Readiness scorer]
    S --> UI[Streamlit app]
    DB --> G[Gap + guidance agents]
    KB[Curated knowledge base] --> RAG[Hybrid retriever]
    RAG --> G
    G --> UI
    DB --> BI[Power BI views]
```

## Key decisions

- MySQL stores the normalized operational model and denormalized analytical
  views. The views allow Power BI to answer its core questions without joins.
- Scores are explainable by construction: all five readiness components and
  match gaps are stored and displayed separately.
- RAG is local-first. Its lexical retrieval works without a model service;
  Ollama improves prose when available but never becomes a source of facts.
- Docker Compose packages the database and app; the optional Ollama profile
  keeps the base deployment light.

See the detailed living specifications in [`specs/`](../specs/README.md).
