# The nine verbs, three groups

Everything in `scripts/` is rendered by sift from the generator's own tested modules
(`tools/render_scripts.py` is the parameterization; run it with `--write` after a generator bump,
never edit a script by hand — the tool's default mode names any that drifted).

| Verb | What it does |
|---|---|
| `match.py rank` | orders a pool for one query record and says why: score, tier, and a mark per contract dimension |
| `float.py float` | packages one pair for action and records the judgment, in one command |
| `board.py build` / `sync` | the whole bench's state as data; `sync` writes captured actions to the ledger |
| `record.py record` | the one validated write path into `judgments.jsonl` |
| `track.py track` | where every judged pair stands: live vs settled, day counts |
| `calibrate.py` | does this ranking mean anything? spread, ties, the off-domain floor, ablation, `--bakeoff` |
| `verify.py verify` / `admit` | liveness, archiving, staleness, closing-soon, cadence |
| `gaps.py gaps` | judgments that disagree with their marks, routed to a proposed edit |
| `train.py train` | a learned ranker over the ledger, once there is enough of it |

See the "Who calls what" table on `../SKILL.md` for which served skills call which of these, and
when in that skill's own order.
