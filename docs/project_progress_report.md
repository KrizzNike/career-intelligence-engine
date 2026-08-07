# Career Intelligence Engine — Progress Report

## Summary

The project has now been brought to a verified local-first working state. The database pipeline, synthetic data ingestion, matching baseline, readiness scoring, and full test suite were exercised successfully against the configured MariaDB instance.

## What was completed

### 1. Database and local environment setup
- Configured the project to use the local MariaDB instance with the expected connection settings.
- Initialised the schema and seed data through the project bootstrap flow.
- Verified that the database contained the expected tables, seeded taxonomy, and analytics views.

### 2. Data ingestion and parsing pipeline
- Loaded the synthetic resume corpus and parsed the resumes successfully.
- Loaded and parsed the synthetic job-description corpus successfully.
- Verified the end-to-end data population workflow for the local database.

### 3. Matching and scoring pipeline
- Verified the baseline matching CLI with the skill-overlap method.
- Fixed a scoring-engine schema mismatch that was causing the readiness scoring CLI to fail.
- Confirmed that readiness scoring now completes successfully and persists results for all candidates.

### 4. Test coverage and validation
- Added a regression test for the scoring loader so the Projects column issue remains covered.
- Ran the full project test suite successfully.

## Key fixes made

### Scoring engine fix
- Updated the query in the scoring loader to use the correct Projects column name, `name`, rather than the outdated `title` column.
- This resolved the runtime error:
  - `mysql.connector.errors.ProgrammingError: 1054 ... Unknown column 'title' in 'SELECT'`

### CLI import path fix
- Ensured the matching CLI runner adds the repository root to `sys.path`, allowing it to import project modules correctly when invoked as a script.

## Verification evidence

The following checks were run successfully:

- Matching CLI:
  - `python scripts/run_matching.py --method skill_overlap --sample`
  - Result: 50 pairs evaluated successfully
- Readiness scoring:
  - `python scripts/run_scoring.py`
  - Result: 600 candidates scored and persisted
- Full test suite:
  - `python -m pytest -q`
  - Result: 82 passed in 3.80s

## Current status

The repository is now in a working local state for the implemented portfolio release. The next practical step is to launch the app locally and review the generated candidate dashboard.

## Suggested next step

Run the application with:

```bash
streamlit run src/app/streamlit_app.py
```

If you want, the next step can be to add a small launch script and a one-command bootstrap workflow for easier local use.
