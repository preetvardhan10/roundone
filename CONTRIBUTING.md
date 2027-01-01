# Working on RoundOne

## Setup

```bash
uv venv --python 3.12
source .venv/bin/activate
uv pip install -e ".[dev]"
cp .env.example .env          # optional, only if you want to override defaults
```

## Everyday commands

```bash
python -m app                 # serve on http://127.0.0.1:8000, JSON logs
pytest                        # test suite
ruff check .                  # lint
ruff check --fix .            # lint and auto-fix what is safe
```

## Layout

- `app/api/routes/` one module per resource; routers are registered in `app/main.py`
- `app/core/` settings and logging, shared by the API and the ingestion workers
- `tests/` mirrors the package layout, one test module per source module
- `docs/PLAN.md` the eight phases and what each one delivers

## Commits

Every commit is a coherent step and its message says what the change does:

```
feat: add the career-page fetcher for a single company
fix: keep the same opening when it appears on two sources
docs: describe how to run the ingestion worker locally
```

Nothing is committed just to make the contribution graph look busy. The default
branch always builds and passes CI: ruff and pytest run on every push.
