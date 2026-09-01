# The round-5 promotion: what landed here, what it cost, and the nine tickets it produced

From: the sift-recruiting promotion session, 2026-09-01
Follows: `2026-09-01-round5-promotion-plan.md`, committed before this session started
Generator: `dmg-sift` main `320cde3`, rendered through `tools/render_scripts.py`

The plan said the five hand-built scripts retire and the nine rendered ones land, in one change,
because two writers into `judgments.jsonl` is the fork the whole round was built to prevent. That
happened. This report is the verification it required and the audit it demanded — every capability
the retired scripts had that the rendered ones do not, either shown to be already covered or
carried into the generator as a ticket.

**Nine tickets were filed.** They are dmg-sift #472, #464, #465, #466, #467, #468, #469, #470,
#471, and they are numbered here as findings 1–9 in that order.

---

## Part 1 — the verification the plan required

### 1. Marks agree before the old scripts retire

The hand-built `match.py match` and the rendered `match.py rank`, over the same profile and the
same pool, with the retired script re-run against a copy of the pool as it stood before the
promotion touched it:

| record | hand-built | rendered | |
|---|---|---|---|
| cobalt-advisory--practice-lead | `sector=satisfied` `remote_posture=satisfied` | `sector=satisfied` `remote_posture=satisfied` | match |
| meridian-bio--cio | `sector=satisfied` `remote_posture=satisfied` | `sector=satisfied` `remote_posture=satisfied` | match |
| hartwell-industries--svp-technology | `sector=missed` `remote_posture=satisfied` | `sector=missed` `remote_posture=satisfied` | match |

**All six shared preference marks identical.** Scores identical to four decimals — 0.5240 /
0.5045 / 0.3355 — because the derived `narrative` field was checked to be byte-identical to the
text the hand-built script composed at embed time. Order identical.

Two differences, neither silent, both filed:

- `meridian-bio--cio` carried a third mark on the hand-built side: its `gxp_experience` gate,
  `cannot_check`. The rendered ranking marks a per-corpus dimension list and cannot express a gate
  one record states. **Finding 2 / #464.**
- `hartwell` is tier 3 on the hand-built side and tier 2 on the rendered one. Same score.
  **Finding 6 / #468.**

### 2. The rendered scripts run end to end, here

Against this repository's real pool, profile and contract, with a fresh ledger in a scratch
directory — no fabricated judgment was committed:

```
$ match.py rank --query profiles/matt-fili.json --pool pool/ --contract contract.json
3 record(s) ranked for matt-fili by cosine_score; best cosine 0.524 sits 0.3304 above the off-domain floor
    1. cobalt-advisory--practice-lead  0.524 · tier 1 · sector satisfied, remote_posture satisfied
    2. meridian-bio--cio  0.5045 · tier 2 · sector satisfied, remote_posture satisfied
    3. hartwell-industries--svp-technology  0.3355 · tier 2 · sector missed, remote_posture satisfied

$ float.py float --ledger … --candidate matt-fili --role meridian-bio--cio --relationships relationships.jsonl
float: matt-fili x meridian-bio--cio — rank 2 of 3, tier 2, score 0.5045 (model sentence-transformers/all-MiniLM-L6-v2)
  marks: sector satisfied, remote_posture satisfied
  contact: none on file
  warmth: not checked
recorded: matt-fili x meridian-bio--cio -> floated on 2026-09-01
```

`warmth: not checked` is the empty `relationships.jsonl` reading correctly — `cannot_check`, never
`cold`.

**The elicitation gate refuses.** A copy of the profile marked `elicitation_status: "unelicited"`:

```
refused: 'unelicited-example' carries no elicitation on file — run the elicitation playbook
first, or record with --unelicited to float anyway and note the escape
```

Exit 2, and the ledger still held exactly one line afterwards.

**`track` reads it back, and the board renders both halves:**

```
$ track.py track --ledger … --as-of 2026-09-01 --current-roles pool/
1 pair(s) across 1 candidate(s) as of 2026-09-01: 1 live, 0 settled
live:
  matt-fili x meridian-bio--cio -> floated, 0 day(s) ago (1 judgment(s))

$ board.py build --candidates profiles/ --roles pool/ --rankings … --ledger …
1 board(s) as of 2026-09-01
  matt-fili: 2 undecided of 3 ranked, 1 decided, 0 pending
```

The undecided rows carry their rank, tier, score, marks and `closes`, labelled by `title`; the
decided row carries the judgment, its date, day count and live flag.

**`board sync` writes through `record.py` and drops nothing.** Two captured actions, one valid and
one with a mistyped candidate id:

```
held back: matt-filli x cobalt-advisory--practice-lead: no machine side: the action carried none
and no ranking on file has this pair — rank the pool for this candidate again, or record the pair
with the record verb
1 action(s) are still pending and were not dropped
recorded: 1 judgment(s)
  matt-fili x cobalt-advisory--practice-lead -> passed on 2026-09-01
```

**`gaps` and `train` refuse by name with the new ledger's counts:**

```
$ gaps.py gaps --ledger … --current-candidates profiles/ --current-roles pool/
2 two-sided judgment(s): 1 agree with their marks, 1 disagree
2 judgment(s) on file — below MIN_JUDGMENTS_FOR_RATES=10; too small to generalize.
  matt-fili x cobalt-advisory--practice-lead -> passed: [none recorded] -> add a dimension to the contract

$ train.py train --ledger …
refused: not enough labelled judgments to train — need 29 more judgment(s) total (1/30);
need 4 more positive (floated/placed) judgment(s) (1/5); need 5 more negative (passed/declined) judgment(s) (0/5)
```

### 3. verify settles the three records

No committed record's evidence names an ATS endpoint — all three are `example.com` placeholders —
so **no `verifier` field was written.** The plan's condition ("where their evidence already names
an ATS endpoint") never fires on this corpus, and inventing an endpoint would be worse than none:
the URL floor is honest and a wrong endpoint is not. The durable half of #425 landed in the
sourcing-sweep skill instead, where a record that *was* verified against a board API records the
endpoint and locator it used.

```
3 record(s) checked: 0 open, 0 closed, 3 unverifiable
  cobalt-advisory--practice-lead: UNVERIFIABLE (HTTP 404 from https://example.com/… — not enough information to call this closed)
  …
suggested verify cadence: 30 day(s) — no archive yet, so this falls back to half of stale_after_days (60)
```

Never CLOSED from a fetch failure. And **Finding 10 is closed in this repository** — backdating
one record's `retrieved` in a scratch copy:

```
stale (older than 60 day(s)):
  hartwell-industries--svp-technology: 123 day(s) old (retrieved)
```

The report names the key it read. Before this promotion that key was `recorded`, which no record
here carries, so the staleness report was permanently empty and churn permanently unmeasurable.

### 4. The lock re-stamps

`tools/relock.py` reported both skills DRIFTED after the script and asset changes, and clean after
the documentation caught up and `--refresh` re-stamped them. That ordering is the point: the lock
named the drift until a person re-reviewed it.

### 5. Deleting `bindings.json` changes nothing

No script reads it — it is named in prose in one skill and nowhere else. With the file moved away,
`rank` printed byte-identical output, `float --dry-run` assembled the same package, and the lock
still verified clean. Restored afterwards. The removability the generator tests holds here too.

**One more floor worth recording.** `calibrate` and `rank` now report the same
separation-above-floor for the same query — **0.3304** — because both measure against the same
register-matched null probe. Before this promotion `calibrate` used the generator's domain-neutral
placeholder and `match` used its own, so the same statistic named two different numbers: field
report 4's Finding 13, closed here.

---

## Part 2 — the audit: what the retired scripts knew

Four of the five retired scripts were already rendered, at an older parameterization. Diffing
their top-level surfaces: `calibrate.py` lost nothing and gained the resumable bake-off (#426);
`verify.py` lost nothing and gained the verifier rung (#425) and closing dates (#431); `train.py`
is unchanged; `gaps.py` changed one private helper to public. **No capability lost in those four.**

The hand-built `match.py` is the real audit. Of its 45 top-level names, 13 are present under the
same name in the rendered set and 20 more are covered under a new one — `annotate` →
`marks_for_record`, `rank_with_annotations` → `rank_pool`, `effective_value` →
`effective_record_value`, `cmd_match` → `cmd_rank`, `pool_self_similarity` →
`_pool_self_similarity`, `STALE_DAYS` → `verify.STALE_AFTER_DAYS`, and so on. What follows is
everything left.

### Already covered, no ticket

- **`stats`.** The generator's own package docstring says it: "`stats.py` is the only script still
  unrendered." Owned by #389. Its two useful halves reach an operator anyway — the ledger tallies
  and corpus counts through the MCP server's `pool_stats`, staleness and cadence through
  `verify.py`, which is a better home for them.
- **`_embedding_config` / `QUERY_PREFIX`.** The model is read at *render* time now and spliced in
  by value, so every report names the model that actually produced it. The behavioural change is
  real and deliberate: editing `embedding.json` no longer changes the next run — re-render. That
  is the generator's stated posture, not a loss.
- **`narrative()` / `_hash`.** The composition moved from embed time into the record. Covered by
  the contract change, at the cost named in finding 1.

### The nine findings

**1 — a ranking embeds one field name off both sides. (#472)** This corpus's two record classes
name their prose differently and a role's is a composition of three fields. There was no working
value of `text_field`, so every role record gained a derived `narrative`. Duplicated state in an
authored file. `Corpus` also has no knob for it, so `render_match_script_for_embedding` could not
be used at all and the promotion calls the low-level renderer.

**2 — a gate one record states cannot be expressed. (#464)** The contract is per-corpus and
`marks_for_record` emits one mark per declared dimension for every record. Declaring
`meridian-bio--cio`'s credential gate would report it on two roles that never asked for a
credential; omitting it means the one role that does state a gate is ranked without it. The skill
now tells the agent to read `requirements` by eye for every row it presents. **This is the
sharpest loss in the promotion** — the 2026-08-28 field run's worst failure was exactly a role
whose satisfied preferences made it the most confident row while an unrepresentable credential
gate made it the one role the candidate could not hold.

**3 — nothing rendered checks a record against its repository's field contract. (#465)** The
`validate` verb retired with no counterpart: no enum vocabularies, no required narrative fields,
no query-relative shape check, no requirements shape check. `read_pool` also no longer rejects a
record of the wrong kind, so a profile dropped into `pool/` is now ranked as a role. Three
documents now say "read it yourself"; the MCP server's `validate_record` checks what the rendered
scripts require and names what it did not check.

**4 — one pair marks two ways depending on direction. (#466)** Measured here:
`hartwell × matt-fili` reads `remote_posture satisfied` ranking roles for the candidate (the
`location_state` override fires) and `remote_posture missed` ranking the bench for the role (the
candidate is now the record, so the override cannot fire). The skill's old promise — "marks read
the same direction whichever side queried" — had to be deleted.

**5 — a record's object form reaches a scalar comparison as a stringified dict. (#467)** The mark
actually printed: `'remote_friendly' does not equal {'default': 'hybrid', 'query_relative': [...]}`.
It reads `missed`, which is right here only by accident; a record whose `default` equals what the
query wants would be wrongly marked. Related: a record's own `query_relative` must be duplicated
onto the contract dimension to work at all, and nothing checks the two agree.

**6 — the tier integer is two-valued. (#468)** `rank_pool` assigns tier 1 to the top tied group and
tier 2 to everything else. Field report 4's "spread across ten tiers" and "HealthVerity fell tier 2
→ tier 8" are no longer expressible. Worse, `MachineSnapshot.tier` is recorded on every judgment:
rows written before this promotion carry a 1..n scale, rows written after carry 1 or 2, and both
are called `tier`.

**7 — no embedding cache. (#469)** The retired script cached one vector per record, keyed by model
and text, in a sibling file. The rendered ranking re-embeds the pool, the query and the null probe
every run — about 37 embeds instead of about 1 on the operator's 35-role pool, at the 2–3s each
field report 4 measured. The MCP server's `record_judgment` runs a rank to build its snapshot, so
recording a judgment now costs a full pool embed.

**8 — `ordinal_within` is a radius, not a band. (#470)** This repository's profile contract
documents `[low, high]`; the rendered rule compares distance from the query's single position
against `max_distance`. Not exercised today (the one elicited profile states no ordinal
preference) and silently wrong for the first candidate who says "VP or SVP, not the C-suite".

**9 — a weight is per corpus, an elicited preference's weight is per candidate. (#471)** Today
`contract.json` says `remote_posture: must` and that is true of the one person on the bench. The
next candidate who wants remote as a preference gets `must` written onto every mark in their
ledger rows — a claim they never made, in the field a later reader uses to decide what a judgment
meant.

---

## Part 3 — what this repository can and cannot do now

**Can, that it could not this morning:** rank with a saved, self-describing report; float a pair
and record the judgment in one command; refuse to float an unelicited candidate; build the whole
bench's state as data and sync a surface's captured actions back through the one write path;
project the pipeline; settle liveness through a record's own endpoint; carry a closing date; read
`retrieved` for staleness; resume a killed bake-off; measure every floor against one probe.

**Cannot, that it could:** machine-check a record against its field contract; mark a role's own
requirement gates; read a tier as a position in the whole ordering; reuse an embedding between
runs. Findings 2, 3, 6 and 7, all filed, all documented in the skills that now depend on a person
instead.

**For field test 5.** The ledger is still empty — the two rows written during this verification
live in a scratch directory and were deliberately not committed. Every wall between reading and
recording is down. Thirty two-sided judgments unlock training, and `train.py` will tell you
exactly how many of which class are still missing every time you ask.

The Apollo half remains where #429 left it: bindings declared and validated, the cost floor
stated, the five outreach floors written into the skill, the warmth record created empty. No live
call, no sequence, no enrollment. The send is the operator's act.

---
*Nine tickets filed into dmg-sift from this promotion. Every number in Part 1 was produced by a
command run in this checkout on 2026-09-01, against this repository's own three roles and one
profile.*
