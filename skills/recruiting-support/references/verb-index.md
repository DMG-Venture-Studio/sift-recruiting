# The four verbs

| Verb | What it does |
|---|---|
| `match.py rank` | orders a pool for one query record and says why: score, tier, a mark per contract dimension, and the pool-shape verdict before any row |
| `match.py validate` | checks records against this repository's field contract, refusing a retired value by name |
| `calibrate.py` | does this ranking mean anything? spread, ties, the off-domain floor, ablation, `--bakeoff` |
| `verify.py verify` / `admit` | liveness, archiving, staleness, closing-soon, cadence |
| `coverage.py record` / `report` | one validated row per sweep into the sourcing ledger; then, over a window: are we finding what exists? |

Four scripts, six verbs. There used to be nine verbs across ten scripts; the six around the
judgment ledger (`record`, `float`, `track`, `board`, `gaps`, `train`) were retired on 2026-09-17
— the ranking never learns from what happened to a row, and where a pair stands is a CRM's job.
