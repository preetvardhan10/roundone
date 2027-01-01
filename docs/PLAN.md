# Build plan

RoundOne is built in eight phases, one per milestone. Each phase ends with something
that runs and has tests; `main` always builds and passes CI.

| Phase | Milestone | What exists at the end |
| --- | --- | --- |
| 1 | Skeleton and CI | FastAPI service, settings, health check, pytest, ruff, GitHub Actions |
| 2 | Ingestion | Fetchers for company career pages and college placement circulars, stored raw |
| 3 | Dedup and clustering | The same opening seen twice (career page + circular) becomes one record |
| 4 | Summariser | Round structure, eligibility and key dates written from the raw posting |
| 5 | Eligibility and deadlines | A student's branch, batch, CGPA and backlogs checked against each posting |
| 6 | Personal ranking | Briefs ordered by fit and by where the student is on their DSA sheet |
| 7 | Mobile brief | React Native client showing the daily brief |
| 8 | Polish, deploy, docs | Deployed API, scheduled runs, contribution and ops docs |

## Commit rules

- Every commit is a coherent step; the message says what the commit does.
- No filler commits: nothing is committed just to make the graph green.
- The default branch always builds and passes tests.
