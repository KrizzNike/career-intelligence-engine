# User guide

## Start the full local stack

1. Copy `.env.example` to `.env` and set the MySQL password.
2. Run `docker compose up --build`.
3. In a second terminal, initialise and populate the database:

```bash
python scripts/db_init.py
python scripts/load_resumes.py
python scripts/parse_resumes.py
python scripts/parse_jds.py
python scripts/run_matching.py --method hybrid --sample
python scripts/run_scoring.py
```

4. Open `http://localhost:8501` and choose a candidate in the sidebar.

The advisor uses Ollama automatically when it is available. To enable the
optional container, run `docker compose --profile ai up`; otherwise the app
returns the same evidence-backed deterministic guidance.

## Interpret a readiness score

The score is a weighted summary: technical skills 35%, projects 25%,
experience 20%, education 10%, and market alignment 10%. It is decision
support, not an automated hiring decision. Use the displayed skill evidence
and learning steps to decide what to practise next.
