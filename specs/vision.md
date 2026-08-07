---
spec: vision
status: approved
owns_req_ids: []
depends_on: []
updated: 2026-08-02
---

# Vision — Career Intelligence Engine

> **One line:** an Explainable AI-powered Employability Intelligence Platform —
> skill assessment, career gap analysis, candidate↔job matching, and personalized
> career guidance — "Google Maps for career development."

**Document style:** this spec is written to Fortune-500 engineering standard,
then marked honestly against the actual repo. Status badges (§3 of
[`README.md`](./README.md)) distinguish the target from the current build.

---

## 1. The problem

### 1.1 The candidate-side problem

Fresh graduates and early-career professionals (0–2 yrs experience) apply for
jobs blindly. The symptoms:

1. **No feedback on rejection.** "We regret to inform you…" — nothing usable.
2. **No quantified self-assessment.** A candidate cannot answer *"which roles
   fit me, and how well?"* with data.
3. **No gap visibility.** They don't know which skills the market actually
   demands for a target role, nor their own deficit against it.
4. **No roadmap.** Even with a diagnosis, there is no sequenced plan to close
   the gap.
5. **Black-box screening.** AI screening systems score candidates without
   explanation, so candidates cannot act on the output.

### 1.2 The recruiter/analyst-side problem (v2 surface)

Organizations hiring junior data talent lack a defensible, explainable signal
for readiness, and lack labor-market intelligence on skill demand and supply.

### 1.3 Why now

- Screening AI has commoditized *scoring*; explainability is the differentiator.
- Labor-market skill data (O*NET, ESCO, Lightcast) is public and machine-readable.
- Local LLMs + RAG make a private, auditable, low-cost intelligence layer feasible.

### 1.4 What we are **not**

- **Not** a recruiter replacement.
- **Not** a black-box scoring engine.
- **Not** an ATS.
- **Not** a web-scraping operation (ToU/legal risk; synthetic-first data).

We are an **explainable decision-support system**: a candidate (and later an
analyst) can see *where they stand, why, which roles fit, and what to do next* —
every number traceable to evidence.

---

## 2. Product vision

```
Resume (PDF/DOCX) ──► Resume Intelligence Engine ──┐
                                                  ├─► Matching Engine ──► Compatibility Score
Job Descriptions ──► JD Intelligence Engine ───────┘         │
                                                          ├──► Career Readiness Score (explainable)
Skill Taxonomy ──► Skill Gap Analysis ──────────────┘        │
                                                          ├──► Career Recommendation Engine
RAG Knowledge Base + LLM Gateway ──► AI Agents ────────► Advisor + Learning Planner
                                                          │
Analytics views ──► Power BI (executive dashboards) ──────┘
Streamlit app ──► candidate-facing UI
```

**The four answerable questions** (from §1.1):

| # | Question | Deliverable | Engine |
|---|---|---|---|
| 1 | *Where do I stand?* | Career Readiness Score (0–100), decomposed | `scoring_engine` |
| 2 | *Why do I fall short?* | Explainable skill-gap analysis vs role requirements | `matching_engine` + taxonomy |
| 3 | *Which roles fit?* | Candidate↔job compatibility ranking | `matching_engine` |
| 4 | *What do I do next?* | Personalized improvement roadmap | agents + RAG + LLM |

---

## 3. Primary users & personas

### 3.1 Primary — early-career data professionals (0–2 yrs)

| Persona | Goal | Pain | What the platform returns |
|---|---|---|---|
| **Priya**, fresh grad, BSc Data Science | First data-analyst job | Rejections with no signal | Readiness score, top-fit roles, skill-gap list, learning plan |
| **Arjun**, 1.5 yrs BI developer | Move to data-scientist | Unsure which skills to add | Role-transition gap report + prioritized roadmap |
| **Neha**, career changer (finance → analytics) | Enter the field | No portfolio signal | Score + project recommendations to close the gap |

All three need **evidence**, not vibes: *"Your readiness is 62 — you are missing
SQL window functions and A/B testing, both required in 8 of 10 Data Scientist
JDs this quarter."*

### 3.2 Secondary — analysts / decision-makers (v2, deferred)

Programs placing graduates, and hiring managers, get labor-market intelligence:
skill-demand heatmaps, supply-vs-demand by role, readiness distributions.

### 3.3 Explicit non-goals

- Producing a "should you hire this person" verdict (recruiter side stays v2).
- Multi-language support (English v1; taxonomy is ESCO-aligned for future i18n).
- Non-data-industry depth (other industries are taxonomy-stubbed only).

---

## 4. Scope

### 4.1 In scope (v1 — the 16-week plan)

| Domain | v1 commitment | Status |
|---|---|---|
| Skill taxonomy | 5 deep data-analytics roles, hand-curated from O*NET/ESCO/Lightcast | `[implemented]` — `data/taxonomy/skill_taxonomy.yaml`, validated by `scripts/validate_taxonomy.py` |
| Resume intelligence | Parse PDF+DOCX → structured profile, F1 ≥ 80% | `[implemented]` — Week 4, F1 96.9% (`src/nlp/resume_parser.py`) |
| JD intelligence | Parse JD text → structured job profile, F1 ≥ 80% | `[implemented]` — Week 5, F1 92.1% (`src/nlp/jd_parser.py`) |
| Relational core | 14-table 3NF schema + star-schema analytics views | `[implemented]` — `sql/ddl/02_tables.sql`, `sql/views/star_schema.sql` |
| Matching | Skill-overlap + embedding + hybrid compatibility | `[implemented]` — Week 6 (`src/ml/matching_engine.py`) |
| Readiness scoring | 5-component explainable score, persisted | `[in progress]` — Week 7 (`src/ml/scoring_engine.py`, uncommitted) |
| RAG | Private knowledge base, grounded answers with citations | `[planned]` — Weeks 9–10 (local Ollama + Chroma) |
| Agents | Advisor / Learning Planner / Interview Coach | `[planned]` — Week 11 |
| App | Candidate-facing Streamlit UI | `[planned]` — Week 12 |
| BI | Power BI dashboards over star views | `[planned]` — Week 8 |
| Ops | Docker, CI, monitoring, portfolio polish | `[planned]` — Weeks 13–16 |

### 4.2 Out of scope (v1) — designed but deferred

| Domain | Why deferred | Ref |
|---|---|---|
| Cloud LLM gateway (Gemini/Groq/OpenAI/Anthropic/Azure) | v1 is local-first (Ollama) for privacy + zero cost; gateway is the enterprise shape | [`llm_gateway.md`](./llm_gateway.md) |
| Multi-provider routing / failover / circuit breaker | Same as above | [`llm_gateway.md`](./llm_gateway.md) |
| Full RBAC / OAuth / multi-tenant | v1 is a single-user portfolio + local BI | [`security.md`](./security.md) |
| Real (non-synthetic) resume/JD corpora | License-clean sources pending; synthetic is the backbone (labeled, PII-free) | [`data_engineering.md`](./data_engineering.md) |
| Production orchestration (Airflow/K8s) | Overkill for a local portfolio; Docker-compose is the ceiling | [`mlops.md`](./mlops.md) |

> The master prompt's enterprise surface (provider failover, K8s, DPDP, etc.)
> is **documented, not deferred silently** — each deferred item carries a pointer
> to the spec that designs it, so an interviewer or a future v2 can read the
> full design.

---

## 5. Business analysis

### 5.1 Business model (why this is more than a portfolio)

| Model | Shape | Status |
|---|---|---|
| Candidate product | Freemium readiness report; paid deep skill-gap + roadmap | v2 |
| B2B analytics | Labor-market intelligence for programs/employers | v2 |
| Portfolio asset | Interview-credible demonstration of the full data-AI stack | now |

### 5.2 Market & differentiation

| Player | What they do | Our wedge |
|---|---|---|
| LinkedIn Skill Assessments | Scored quizzes, no career plan | Explainable, evidence-tagged gap analysis + roadmap |
| Pymetrics / screening AI | Black-box fit scores | Every number decomposes to evidence |
| Coursera/Udemy skill maps | Course-driven, no personal data | Personal readiness driven by *their* resume + the live market |
| Career coaches | Expensive, 1:1, not scalable | Automated, data-backed, reproducible |

**Differentiators:** (1) explainability at every layer, (2) local-first privacy,
(3) taxonomy grounded in O*NET/ESCO/Lightcast, (4) a full, coherent data→ML→AI
→analytics pipeline in one repo.

### 5.3 Cost model (v1)

| Item | Cost | Notes |
|---|---|---|
| MySQL 8 (local) | $0 | developer machine |
| Ollama (local LLM) | $0 | private, no API cost |
| sentence-transformers (`all-MiniLM-L6-v2`) | $0 | local embeddings |
| Power BI | $0 | free tier / import mode over views |
| GitHub Actions CI | $0 | public repo minutes |

v1 marginal cost ≈ **$0**. The LLM gateway spec designs the paid path.

### 5.4 Success metrics

**Product (targets, to be measured once the app/BI land):**

| Metric | Target | Source |
|---|---|---|
| Resume parse F1 | ≥ 0.80 (current 0.969) | `scripts/evaluate_parser.py` |
| JD parse F1 | ≥ 0.80 (current 0.921) | `scripts/evaluate_jd_parser.py` |
| Matching plausibility | monotonic with skill overlap (sanity) | Week 6 evals |
| Readiness score stability | re-score ≈ same result (low variance) | Week 7 |
| RAG answer faithfulness | ≥ 0.80 (faithfulness eval, Week 10) | `rag.md` |
| UI: score→plan completion | ≥ 70% of sessions | Week 12 |

**Engineering (already real):**

| Metric | Current | Ref |
|---|---|---|
| Unit tests | ~62 passing (7 files) | `tests/unit/` |
| Parsing accuracy | resume F1 96.9% · JD F1 92.1% | `docs/week4_report.md`, `docs/week5_report.md` |
| DB integrity | 14 tables + 5 views, FK-checked | `tests/unit/test_db_init.py` |

### 5.5 Risks (top-line; full list in [`roadmap.md`](./roadmap.md))

| Risk | Severity | Mitigation |
|---|---|---|
| Synthetic-only eval hides parser fragility | Med | Add real Kaggle corpora + PII scrubber (open item) |
| Taxonomy drift across 16 weeks | Med | Version it; changelog in YAML header |
| Local-only stack ≠ interview "scale" | Med | Enterprise specs + Mermaid diagrams carry the design story |
| LLM dependency late (Weeks 9–10) | Low | RAG/agents are additive — core analytics already complete |

---

## 6. Open decisions (to resolve during authoring)

1. **Week 7 commit** — `src/ml/scoring_engine.py` + `scripts/run_scoring.py` are
   untracked; specs reference them as the readiness engine. Commit separately.
2. **Real corpora** — research.md marks Kaggle resume + Glassdoor JD download as
   open; synthetic remains the labeled backbone either way.
3. **Power BI vs alternative** — star views are built for Power BI; an altair
   dashboard (`requirements-ml.txt` pins altair) is a fallback.

---

*Next:* `[requirements.md](./requirements.md)` registers the req-ID registry the
rest of the tree cites. See the authoring order in [`README.md`](./README.md#7-authoring-order-dependency-first).
