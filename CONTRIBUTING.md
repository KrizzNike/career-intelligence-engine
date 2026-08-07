# Contributing

Use Python 3.11 and keep implementation logic in `src/`; scripts should stay
thin CLI wrappers. Add or update a focused test for every behaviour change.

Before opening a pull request, run:

```bash
python -m pytest -q
ruff check src tests scripts
```

Do not commit `.env`, credentials, or real resumes. New data must document its
license and provenance in `data/raw/_manifest.csv`.
