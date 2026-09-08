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
