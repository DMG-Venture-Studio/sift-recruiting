# Embedding bake-off, full pool — and a documented no on the lexical channel

- **Date:** 2026-09-15
- **Pool size:** 18 (every record in `pool/`, ranked for `profiles/matt-fili.json`)
- **Closes:** #408 (choose the embedding configuration on measured evidence) and #410 (decide
  whether to fuse a lexical channel). Both were listed as round 4's opening moves in
  `2026-08-28-round3-closing.md` and had not been run.
- **Supersedes:** `2026-08-28-embedding-bakeoff.md`, which measured a stratified 15-of-35 subset
  because the full grid could not finish inside the operator machine's 180-second shell ceiling.
  This run is the full-pool re-run under the resumable mode (#426) that field report 4 asked for.

## What was compared, and the rule

`calibrate.py --bakeoff` walks a fixed grid of embedding model × query-instruction policy. The
rule is the script's own, not chosen here:

> winner = highest `separation_above_floor` (the real query's best match minus the off-domain null
> probe's best match); ties broken by fewer `ties_in_top_10`

**Why that rule and not accuracy.** There are three labelled judgments on file, which is far too
few to score a ranking against. `separation_above_floor` needs no labels: it asks whether the
machine can tell this candidate from a deliberately off-domain probe. A configuration that cannot
is broken however plausible its top row looks.

| Candidate | Model | Query instruction | Std | Top gap | Ties (top 10) | Floor separation | Pool NN mean |
|---|---|---|---|---|---|---|---|
| `default-bare` | BAAI/bge-base-en-v1.5 | bare | 0.0313 | 0.0122 | 6 | 0.2121 | 0.7114 |
| `default-instructed` | BAAI/bge-base-en-v1.5 | instructed | 0.0337 | 0.0158 | 5 | 0.2130 | 0.7114 |
| **`alternative-bare`** | **sentence-transformers/all-MiniLM-L6-v2** | **bare** | **0.0680** | **0.0229** | 6 | **0.4743** | **0.6284** |

**Winner: `alternative-bare`** — `sentence-transformers/all-MiniLM-L6-v2`, query embedded bare.
It separates the real query from the off-domain floor more than twice as well as either bge
configuration (0.4743 against 0.2130 and 0.2121), spreads scores twice as widely (std 0.0680), and
opens more than twice the gap at the top (0.0229).

The `pool_nn_mean` column is the tell behind those numbers. Under bge, every record's nearest
neighbour sits at 0.7114 — higher than the real query's own best match, which means the model is
reading "these are all senior healthcare data roles" and little else. Under MiniLM that collapses
to 0.6284, below this query's best match of 0.6506, so the best match is finally closer to the
candidate than the pool is to itself.

**The decision does not change; its evidence does.** The 2026-08-28 subset run picked the same
winner, and `embedding.json` has named it since. What was missing was a full-pool measurement, and
`embedding.json` said so in its own `provenance` field. It no longer has to.

## The lexical channel: no

`--hybrid` fuses a BM25 word-overlap channel with the dense one by reciprocal rank fusion. Measured
on the same pool and query, it is not close:

| | dense only | fused (dense + BM25 by RRF) |
|---|---|---|
| separation above floor | **0.4743** | **−0.0004** |
| ties in top 10 | 6 | 9 |
| score range | 0.4046 – 0.6506 | 0.0261 – 0.0309 |
| top three gaps | 0.0229, 0.019, 0.0024 | 0.0001, 0.0003, 0.0002 |
| null probe, best score | 0.1764 | 0.0312 |

**Read the sign, not the size.** Fused separation is *negative*: the off-domain null probe's best
fused score (0.0312) is higher than the real query's (0.0309). A ranking that cannot tell this
candidate from a deliberately irrelevant probe is not a ranking, and no reordering within it can
be trusted.

The mechanism is reciprocal rank fusion itself, and it is a property of this corpus's size rather
than a bug. RRF discards scores and keeps only ranks, so every one of 18 records lands somewhere
in a band of width 0.005, with adjacent rows separated by 0.0001 — a third of the top-10 rows tie
where dense had six, and the dense channel's real 0.25-wide spread is thrown away to buy word
overlap on prose that is already all the same register.

**Decision: the lexical channel stays off.** Not declared in the scoping configuration, so
`match.py` runs `dense` alone and reports `stages_run: ["dense"]`. Revisit if the pool grows past
a few hundred records, or if the corpus ever mixes registers — with 18 records of executive job
descriptions written in one voice, there is no lexical signal for it to add.

## What was written

- `embedding.json` — the winner, with this file as its `decision_record`.
- No re-embedding was needed: the winner is the model already in use, so the cached vectors beside
  the pool stay valid. A model change would have invalidated them.

## How to reproduce

```bash
# the bake-off reads plain text, one file per record, so project the field that is embedded
python3 -c "
import json,glob,pathlib
out=pathlib.Path('/tmp/bake'); (out/'pool').mkdir(parents=True,exist_ok=True)
for f in glob.glob('pool/*.json'):
    r=json.load(open(f)); (out/'pool'/(r['id']+'.txt')).write_text(r['narrative'])
(out/'query.txt').write_text(json.load(open('profiles/matt-fili.json'))['narrative'])
"
uv run --script skills/recruiting-support/scripts/calibrate.py \
    --query /tmp/bake/query.txt --pool /tmp/bake/pool \
    --bakeoff --decision-date 2026-09-15 --state /tmp/bake/state.json

# the hybrid question is a separate axis -- --bakeoff walks model x instruction only, so
# passing --hybrid alongside it changes nothing. Compare the two channels directly instead:
uv run --script skills/recruiting-support/scripts/calibrate.py \
    --query /tmp/bake/query.txt --pool /tmp/bake/pool --hybrid --json
```

First run downloads the bge weights and takes about seven minutes; the `--state` checkpoint makes
a re-run resumable (#426), which is what the 180-second ceiling in field report 4 needed.

## One honest limit on all of the above

Eighteen records, one query, one candidate. `separation_above_floor` is a label-free sanity check,
not a measure of whether the ordering is *good* — it says the machine can tell this candidate from
an off-domain probe, and nothing about whether row 3 belongs above row 4. That question needs the
judgment ledger, which holds three rows against the thirty `train.py` requires. Re-run this
bake-off when the pool has grown substantially or the corpus changes character; the numbers above
describe this pool on this day.

---

## Addendum, 2026-09-16 — the fused separation was noise, and "read the sign" was wrong

**The measured table above stands exactly as measured. One sentence of its interpretation does
not.** "Read the sign, not the size" is backwards: on a fused score the sign is the part that
carries no information, and the −0.0004 never showed that BM25 hurts.

Reciprocal rank fusion discards scores and keeps ranks, so a fused score cannot exceed
`sum(weights) / (k + 1)` — here `2 / 61 = 0.03279` — no matter what the query says or how good the
match is. Both the real query's best fused score (0.0309) and the null probe's (0.0312) are pinned
just under that same ceiling, because both are "something ranked at or near the top of both
channels". Their difference is not a measurement of relevance; it is a measurement of which of two
arbitrary items happened to land at rank 1 in both channels.

Simulated against the shipped `weighted_reciprocal_rank_fusion` formula, 400 trials per pool size,
random scores in both channels — so any separation is noise by construction:

| pool size | mean fused separation | sd | range | sign |
|---|---|---|---|---|
| 12 | −0.000021 | 0.00059 | −0.0015 … +0.0015 | 42% positive |
| **18** (this pool) | **−0.000022** | **0.00074** | −0.0020 … +0.0018 | **45% positive** |
| 40 | +0.000070 | 0.00116 | −0.0030 … +0.0036 | 52% positive |
| 100 | +0.000124 | 0.00173 | −0.0044 … +0.0048 | 50% positive |

At this pool's own size the separation is zero-mean with a standard deviation of 0.00074. **The
−0.0004 reported above is roughly half of one standard deviation from zero** — indistinguishable
from a coin flip, and a rerun could as easily have produced +0.0004 and "proved" the opposite.

**The decision does not change; the argument for it does.** The lexical channel stays off, on the
mechanism this report already described correctly in its next paragraph: RRF throws away the dense
channel's real 0.25-wide spread and collapses all 18 records into a band 0.005 wide, tripling ties
in the top 10 to buy word overlap on prose that is uniformly the same register. That is a real,
reproducible property of fusing two channels over a corpus this small. The null-probe comparison
simply never added anything to it.

**Owed, and deliberately not done here.** `separation_above_floor` should not be reported for a
fused run at all, or should carry `"comparable": false` with a reason, so no future reader repeats
this mistake — the two channels' scores are not the same kind of number. That is a generator
change and is queued behind the rerun, because a change to ranking behaviour may not claim an
improvement until the judgment ledger holds 30 rows (it holds 3).
