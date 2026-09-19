# The orchestration — every motion, every candidate, in the lifecycle's order

`scripts/plan.py sweep --profiles <dir> --dry-run` prints, per candidate, the motions in the order
spec §8 fixes, each with the block it is handed:

```
1. run   posted_demand        {"titles": [...], "boards": "all"}
2. run   hiring_triggers      {"kinds": [...], "sectors": [...]}
3. run   company_discovery    {"keys": [...], "stack": [...], "stage": [...], "headcount": [...]}
4. run   candidate_marketing  {"buyers": [...], "comp_structure": {...}}
5. read  coverage             — the reading per candidate, not a motion
```

That order is **the table's own motion column order**, read off it rather than listed in code, so
re-ordering the table re-orders the sweep. `--dry-run` is required and the bare verb refuses: this
skill hands each motion its block and calls nothing.

**Every motion runs for every candidate.** A category configures what each motion *asks*, never
which ones run — `categories.md` is explicit, and its worked case is why: a near-zero from
`posted-demand` for an over-market executive **is the finding**. A motion skipped produces no rows,
and no rows is indistinguishable from a market nobody looked at.

**The coverage reading is reported per candidate, not looked up on request.** Pass
`--ledger sourcing.jsonl` and each candidate's block is followed by its reading and `coverage`'s own
move:

```
priya-backend-ic.json:
  ...
     coverage: [motion=posted-demand] SOURCE_EXHAUSTED — widen to company-discovery on this candidate's own keys, add boards
dana-enterprise-cio.json:
     coverage: no sourcing.jsonl rows are scoped to dana-enterprise-cio — nothing has swept for them
               yet. Not the same thing as NOTHING_POSTED.
```

That is §4.1's "so a headless or Cowork consumer sees *Laravel keyword yield collapsed,
company-first is next* **without remembering to look**". The reading is `skills/coverage`'s, taken
by running its own script — this skill re-implements none of that arithmetic and prints the move
string that skill emits (C12: the edge is crossed by running the sibling, never by copying it).
Without `--ledger` the sweep says the reading was not read rather than implying `HEALTHY`. A
candidate whose plan is missing or stale is named and the verb exits 2: a refusal is not a clean
sweep.
