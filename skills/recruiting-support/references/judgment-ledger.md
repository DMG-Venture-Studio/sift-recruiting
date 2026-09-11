# The judgment ledger

Every float, pass, placement, or decline is one row of ground truth, recorded **the day it
happens** — it outlives every model choice, and it only accumulates if captured. Entries are
two-sided by construction: the row carries the machine's opinion of the pair (score, rank, tier,
pool size, model, marks) beside the human's verdict, because roles close, files get enriched, and
models change — without the snapshot the machine's side of every past judgment is
unreconstructable.

**`record.py` is the only path in.** `float` writes through it; `board sync` writes through it;
the MCP server writes through it. Ids must exist in the bench and pool; a typo is refused by name,
naming the side, the identifier, the directory searched and how many records were there.
`--unlisted` is the explicit escape for a pair outside the corpora, and its row records that the
machine has no opinion. Never backfill a judgment from memory without saying so in the note.

**Floating a candidate whose profile states no elicitation refuses by name.** Run the playbook
first, or pass `--unelicited` — which lifts the refusal and writes the escape into the row's own
note, so the ledger says what it cost.

**At 30 two-sided judgments with at least 5 in each outcome class**, this practice's own data
starts outranking the defaults: `scripts/train.py train` fits a ranker over the snapshots and
prints its ordering beside the heuristic one — adoption is an explicit choice, never a silent
replacement, and below the threshold it refuses naming exactly how many more of which class are
needed.

## A laned judgment's row says which lane it was made in (#153)

`make_judgment`'s reply `scope` is `candidate:<id>/lane:<lane id>` when the trace it judged against
was one of `match_roles`' per-lane rankings (`skill://search-init/SKILL.md`'s lanes), `candidate:
<id>` otherwise — unchanged. `record.py`'s row schema is generated and carries no field of its own
for a lane, so the row's own carrier is `note`: `make_judgment` writes `[lane:<lane id>] ` ahead of
whatever note you passed, and that is what lands in `judgments.jsonl`. Read it back the same way —
a laned judgment is one whose `note` starts `[lane:...]` — and never invent a lane for a row that
does not carry one; an un-tagged row was made against the whole-window ranking, not a lane. This is
also why `train.py`/`calibrate.py` cannot yet take `--lane` (#153's own plan asked for it): both are
rendered by the generator and carry no `note`-parsing of their own; `gaps_report(lane=...)` is the
one served reader that can filter it, since it holds the ledger in-process before handing it to
`gaps.py`.
