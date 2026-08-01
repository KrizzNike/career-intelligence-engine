---
spec: portfolio
status: draft
owns_req_ids: [REQ-POR-*]
depends_on: [everything]
updated: 2026-08-02
---

# Portfolio — Career Intelligence Engine

> The interview-ready, portfolio-ready pack: README, architecture narrative,
> resume bullet points, LinkedIn post, presentation outline, interview guide,
> system walkthrough.

Status badges: `[implemented]` · `[partial]` · `[planned]` · `[deferred]`
(legend: [`README.md`](./README.md#3-status-badges)).

## Real state

- **`[implemented]`** — root `README.md` (product narrative, setup, roadmap);
  weekly reports `docs/week{4,5,6}_report.md` (F1 metrics, honest limitations);
  this `specs/` tree itself.
- **`[planned]`** — resume bullets, LinkedIn post, presentation, interview
  guide, walkthrough (W16).

## Domain coverage (to be authored one-by-one)

- Root README rewrite (the current one is a Phase-0 snapshot).
- Architecture narrative for interviews (walk the C4 diagrams + the
  explainability story).
- Resume bullet points (metrics-driven: F1 0.969/0.921, 600 resumes, 300 JDs,
  14-table schema, 5 star views, ~62 tests).
- LinkedIn post, presentation outline, interview guide, system walkthrough.

## Authoring

Depends on every other spec (it packages them). Cross-refs to:
[roadmap](./roadmap.md#w16), [mlops](./mlops.md). Run the Consistency Contract
before writing.
