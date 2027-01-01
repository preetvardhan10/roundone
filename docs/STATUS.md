# Status

Where the build is, and what the next session picks up. Updated at the end of every
working session.

## Phases

- [x] 1. Skeleton and CI
- [ ] 2. Ingestion from career pages and circulars
- [ ] 3. Dedup and clustering
- [ ] 4. Summariser
- [ ] 5. Eligibility and deadline extraction
- [ ] 6. Personal ranking against DSA-sheet progress
- [ ] 7. Mobile brief
- [ ] 8. Polish, deploy and docs

## Phase 1: done

FastAPI app factory with injected settings (`ROUNDONE_` env prefix), `/health`,
JSON logging, `python -m app` entrypoint, pytest suite, ruff, GitHub Actions on
Python 3.12, README, CONTRIBUTING, `docs/PLAN.md`.

## Phase 2: next

Ingestion from company career pages and college placement circulars.

Planned slices, in order:

1. Source registry: a config file per source (company, careers URL, parser hint,
   poll interval) plus a loader that validates it.
2. HTTP fetcher: one function that fetches a URL with a timeout, retries with
   backoff, and records a per-source health result (last success, consecutive
   failures).
3. Posting model: company, role, location, apply URL, opened/closed dates,
   eligibility text, raw HTML hash.
4. Career-page parser: extract postings from a rendered careers page, with saved
   HTML fixtures so tests never touch the network.
5. Circular parser: pull placement circulars from a college notice page or a
   PDF, with fixtures.
6. CLI: `python -m app.ingest --source <id>` to run one source and print what it
   found.

Tests use fixtures only; no test reaches the network.
