# Week 7 — Career Readiness Scoring

> **Status: COMPLETE.** A transparent, five-component readiness score now
> turns each candidate profile into an actionable 0–100 assessment.

## Objective

Provide an explainable career-readiness score for every candidate and target
role, with each component stored separately for downstream analytics and
candidate-facing explanations.

## Delivery

- `src/ml/scoring_engine.py` loads candidate education, experience, projects,
  evidence-tagged skills, and role-market demand from MySQL.
- `scripts/run_scoring.py` batch-scores the corpus and reports run statistics.
- Scores persist to `Career_Readiness` with the consistent `v1.0` model
  version and a timestamp.
- `tests/unit/test_scoring_engine.py` validates the rules independently of a
  database.

## Scoring model

| Component | Weight | Signal |
|---|---:|---|
| Technical skills | 35% | Coverage of the role's top market skills |
| Projects | 25% | Project count and skills inferred from projects |
| Experience | 20% | Experience-entry count (v1 tenure proxy) |
| Education | 10% | Masters / bachelors / other / no education ladder |
| Market alignment | 10% | Coverage of the three most-demanded skills |

The composite is the weighted sum of those five stored sub-scores. This keeps
the result auditable: a candidate can see which factor reduced their score.

## Verification

Run the focused checks with:

```bash
pytest tests/unit/test_scoring_engine.py
```

Run the batch scorer against the initialized database with:

```bash
python scripts/run_scoring.py
```

## Next step — Week 8

Build the Power BI dashboard on `v_fact_candidate_match` and the dimension
views, including readiness-by-role and skill-gap heatmaps. The Week-8 gate is
that every dashboard question can be answered from the analytics views without
manual joins.
