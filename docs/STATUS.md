# Status

Where the build is, and what the next session picks up. Updated at the end of every
working session.

## Phases

- [x] 1. Skeleton and CI
- [ ] 2. Ingestion from career pages and circulars (in progress)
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

## Phase 2: in progress

Landed so far:

- `app/ingest/sources.py` source registry: one JSON file per source (company, kind,
  URL, poll interval, parser), strict loading that names the offending file, and
  duplicate ids rejected. Placeholder sources live in `data/sources/`.
- `app/ingest/fetch.py` fetch with retries and exponential backoff on 429/5xx and
  timeouts, no retry on a page that is gone, plus a per-source health record
  (`SourceHealth`, `HealthRegistry`) so a failing source can be backed off.
- `app/ingest/models.py` the `Posting` record and the `fingerprint` helper.
- `app/ingest/parsers/` the parser registry and the generic career-page parser,
  tested against a saved HTML fixture.

Next session, in order:

1. Circular parser: placement notices from a college notice page, fixture-tested,
   sharing the `Posting` record with a `closes_on` date where the notice states one.
2. Ingest CLI: `python -m app.ingest --source <id>` fetches, parses and prints the
   postings as JSON, recording health for the run.
3. Real sources: verify a handful of Indian company career pages by hand, add their
   configs, and note in each config's commit which URL was checked and when.

Tests use fixtures only; no test reaches the network.
