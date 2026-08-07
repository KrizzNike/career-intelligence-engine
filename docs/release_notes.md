# Portfolio release notes

## Delivered in this release

- Week 8: Power BI dashboard guide and DAX measures for readiness, gaps, and
  market coverage over the star-schema views.
- Weeks 9–10: local knowledge base, hybrid lexical retrieval, source-backed
  citations, and optional Ollama generation with a deterministic fallback.
- Week 11: deterministic Career Advisor and Learning Planner orchestration.
- Week 12: Streamlit candidate experience for score components, skills, gaps,
  learning plan, and evidence.
- Week 13: regression tests for matching, scoring, parsing preference logic,
  and RAG/agent behaviour; quality and CI configuration.
- Weeks 14–16: Docker deployment, user/contribution guides, architecture
  overview, Power BI assets, and portfolio release documentation.

## Known v1 boundaries

- The included corpus is synthetic and the app presents loaded candidates;
  authenticated multi-user uploads are a v2 feature.
- Semantic vector retrieval can be added behind the stable `HybridRetriever`
  interface after installing the optional embedding stack; lexical retrieval is
  retained for deterministic, offline operation.
- Ollama is optional. Guidance remains evidence-backed without it.
