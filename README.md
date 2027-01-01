# RoundOne

A placement-prep copilot for Indian engineering students.

RoundOne watches company career pages, hiring announcements, contest calendars and
college placement circulars, then sends each student one short daily brief: what
opened, the round structure and eligibility, what closes soon, and what to do today
given where they are on their DSA sheet.

## Status

Phase 1: service skeleton and CI. The API answers `/health`; ingestion, clustering,
summarisation, ranking and the mobile client arrive in later phases.

## Running it locally

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -e ".[dev]"

uvicorn app.main:app --reload
pytest
ruff check .
```

Settings come from the environment, prefixed `ROUNDONE_` (see `app/core/config.py`).
