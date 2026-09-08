---
name: search-init
description: The entrant — turn an elicited candidate's category into the parameters every sourcing motion reads, then say which motions run for which candidate in which order and what the coverage reading was. Derives `search_plan` from `categories.md`'s table (demand visibility, market thickness, buyer, and one parameter block per motion), refuses by name when a profile is unelicited or has no category, orchestrates a sweep across the bench, and re-plans when coverage says a source is exhausted or the market is thin. Use when a profile has just been elicited, at the start of any sweep, when another motion refuses for want of a plan, or when the operator asks "what should we be running for this person". Not for eliciting (the playbook does that, and this skill starts after it) and not for running a motion — this skill orchestrates and calls nothing.
generated_from: hand-built 2026-09-08 (#24, recruiting v2 wave 4, cycle 8 — spec §4.1 and §8's lifecycle). Runs last in the wave because it orchestrates the other six (spec §12). The ticket's open question — whether the categories → parameters derivation is prose or earns a rendered script — was ruled `scripts/plan.py` on the owner's bundled-script rule: a five-block table lookup done by hand produces a plausible wrong plan rather than an error.
---

# `search-init` — the entrant

Priya elicits on 30 August: `elicitation_status: elicited`, `category: ["ic"]`, a Laravel stack, no
`search_plan`. Every sourcing motion downstream refuses her by name — `posted-demand` will not
invent titles, `company-discovery` has no stack to invert, `coverage_report` has no window and no
expected thickness to read against. Nothing is broken; nothing has planned yet.

`plan.py derive` reads the `ic` row of
`../recruiting-support/references/categories.md` and writes her plan: visibility `posted`,
thickness `thick`, buyers `ta_team` and `hiring_manager`, and one parameter block per motion —
her own titles and `boards: all` for `posted-demand`, five trigger kinds, her stack and three
headcount bands for `company-discovery`, `hiring_managers` for `candidate-marketing`, and a
30-day window against an expected thickness of **8**. Three sweeps later `coverage` reads
`SOURCE_EXHAUSTED` on greenhouse — the boards found nine and then stopped — and `plan.py replan`
widens where companies come from, stamps a new `written`, and says what it changed.

That is the whole skill: it starts after elicitation, it configures, it orchestrates, and it
**never runs a motion itself** (spec §4.1).

## When it runs

| Condition | What to do |
|---|---|
| `elicitation_status: elicited` and no `search_plan` | `derive` |
| `search_plan.written` predates `elicited` — **stale by name** | `derive` again; the answers changed after the plan was made |
| The start of any sweep | `sweep --dry-run`, which reports the state above per candidate |
| `coverage` reported a reading for a candidate | `replan` (see below) |

## The three refusals, and why they are the feature

Each opens with its own word, and none of them writes a plan.

- **`not_elicited`** — the profile records no elicitation, so there are no answers to plan from.
  Run the playbook. This is the existing gate's word, the same one `float.py` and the served
  `search_plan` tool use.
- **`category_missing`** — elicited, but no `category`. Say **"run the playbook's category step"**
  and stop. `profiles/matt-fili.json` is this case today, on purpose.
- **`category_unknown`** — a value outside the four. Name all four and name
  `../recruiting-support/references/categories.md`, which is the authority on them.

**A category is never inferred.** Not from a title, not from a résumé, not from the narrative. A
CIO with three PE portfolio roles may be exactly the person done with PE; a VP title may be running
a function the size of someone else's division. A plan derived from a guessed category is wrong in a
way that looks fine — the elicitation playbook's own words — which is why the refusal is a feature
and not a gap.

Two more refusals come from the declarations rather than from this skill, and both name the field
to add:

- **`plan_invalid`** — the derived plan is missing something `contract.json` declares **required**.
  `posted_demand.titles` is the standing case, and the refusal says why it cannot simply be added:
  **`candidate-profile-contract.md` declares no `titles` and no `stack` field**, yet `categories.md`
  fills both cells "from the profile". Until those two are declared there, in the template and in
  the playbook's *Recording it* list, the only profiles this skill can plan are ones carrying fields
  no contract names. That is filed as this change's headline finding, not worked around here.
- **A `**required**` cell with nothing to fill it** — the `ic` row marks `company_discovery.stack`
  required, so an `ic` profile with no stack refuses rather than planning a company-discovery motion
  that has nothing to invert.

## The derivation

`scripts/plan.py derive --profiles <dir>`, and **the derivation is not in this file**. It is
`../recruiting-support/references/categories.md`'s table, read at run time: three properties and
five motion blocks per category row, plus the word-to-count map that turns `market_thickness` into
`coverage.expected_thickness`. No cell is retyped into the script (convention C1) — edit the table
and you have edited the plan.

Three scripts, one job each, so the judgment can be read without the plumbing:
`scripts/categories.py` reads **every** declaration — `categories.md`'s table, `contract.json`'s
shape, and `references/replan-moves.md` — and refuses by name when one of them is unreadable, has
moved, or disagrees with another; `scripts/derive.py` is the plan algebra (profile in, plan out,
every refusal, the widening) and opens no file at all; `scripts/plan.py` is the three verbs that
open, stamp, print and write.

Three rules the table states and the script applies:

- **Multi-category takes the broader of the rows, and the *thinner* thickness.** A CIO carrying
  `["executive", "over_market_executive"]` gets the union of both visibility lists, both buyer
  lists and both `comp_structure` flags — and the thinner market word, because the sweep that will
  disappoint is the one to set expectations against.
- **`expected_thickness` comes from the word, not from a row.** Two rows state 8 and 1, and for a
  candidate carrying both, neither is the answer; the word-to-count table is.
- **A flag block is a claim about what the candidate *said*, so it comes from the elicitation
  record.** The row names which comp facts this category's brief must state; whether the person
  actually stated one is the profile's to say, at `elicitation_notes.comp_structure.<flag>`, in
  their words. A flag the profile does not record is written **false** and named as a gap — which
  is what makes `candidate-marketing`'s "or explicitly reports as *not asked*" branch reachable.
  A `true` taken from the row's default would assert an elicitation that never happened.
- **A cell that says "from the profile" reads the profile and never composes.** `titles`, `sectors`
  and `stack` come off the candidate's own file. Where the profile carries none, the plan states
  `null` and the run **names the gap in the table's own words** rather than inventing a title from a
  stack — the elicited-not-inferred rule, applied to the derivation as well as to the category. Where
  a row states a level vocabulary (`VP/Head/Director`, `SVP/EVP`) and the candidate's titles carry
  none of it, that is reported too: check the elicitation, do not compose one here.

## The orchestration — every motion, every candidate, in the lifecycle's order

`scripts/plan.py sweep --profiles <dir> --dry-run` prints, per candidate, the motions in the order
spec §8 fixes, each with the block it is handed:

```
1. run   posted_demand        {"titles": [...], "boards": "all"}
2. run   hiring_triggers      {"kinds": [...], "sectors": [...]}
3. run   company_discovery    {"stack": [...], "stage": [...], "headcount": [...]}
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
     coverage: [motion=posted-demand] SOURCE_EXHAUSTED — widen to company-discovery for this stack, add boards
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

## Re-planning from a reading

```
uv run --script skills/coverage/scripts/read_coverage.py report \
    --ledger sourcing.jsonl --profile profiles/<id>.json --json > /tmp/<id>-coverage.json
uv run --script skills/search-init/scripts/plan.py replan \
    --profile profiles/<id>.json --coverage-json /tmp/<id>-coverage.json
```

Which reading widens which blocks is `references/replan-moves.md` — this skill's own judgment, and
the one place it lives. The reading→*sentence* stays `../coverage/SKILL.md`'s table and is printed
from that skill's own JSON rather than restated here (convention C12: `skills/coverage` runs a
30-day window and this skill 90, so a copy here would outlive the original by two months).

In short: `SOURCE_EXHAUSTED` widens where companies come from; `THIN_MARKET` widens the trigger
kinds and the buyer classes; `NOTHING_POSTED` **rewrites nothing** and says so plainly, naming
`candidate-marketing`; `HEALTHY` changes nothing. A reading that file does not name **refuses** —
an empty cell there is a decision, and a reading nobody wrote a move for is two skills disagreeing,
which must not read as the same thing. A `drop-heavy` feed is not a reading and never
re-plans — its move belongs to `../hiring-triggers/references/source-rules.md`. Every rewrite stamps
a fresh `written`; a run that changes nothing does not, so a plan never looks freshly derived when
nothing was decided.

## What this derivation does *not* do

`categories.md` says a plan "starts from this row and overrides from the candidate's own elicited
answers". What is built is the row, plus the cells the table itself marks profile-sourced
(`titles`, `sectors`, `stack`) and the flag block above. **There is no general override mechanism**
— a candidate who elicited a narrower stage appetite than their row's default does not get a
narrower `company_discovery.stage`, and nothing says so on the plan. Stated here rather than left
for a reader to infer from a plan that looks fully derived.

`derive` also does not re-derive a plan that is already fresh: `written` is the date the answers
were planned from, and re-stamping it on an unchanged plan makes every plan look freshly derived
and quietly resets the staleness the served tool refuses on. `--force` re-derives anyway, for the
case that needs it — `categories.md` itself changed.

## What checks the plan

`contract.json`'s `query_fields.search_plan.shape`, read from the file and walked to the leaf, with
violations reported by dotted path in `../recruiting-support/references/candidate-profile-contract.md`'s
own worked form:

```
search_plan.market_thickness is 'thinnish', not one of ['moderate', 'thick', 'thin']
missing required field 'search_plan.coverage.expected_thickness'
```

**Nothing in this repository ran that check before this skill.** The rendered `verify.py` reads the
contract's `fields` block only, is flat, and validates pool records; `query_fields` stays
authoritative in the generator until the wave-5 rebuild renders its reader. `plan.py` is therefore a
second reader of one declaration, not a copy of it — when that rebuild lands, the served check and
this one are checking the same file, which is the point.

A plan is also written with `written` set to the run's own date, so a plan this skill writes can
never be born `plan_stale`. It is still checked before the write, because "cannot happen" is how it
happens.

## Fixtures

`profiles/fixtures/` holds spec §11's three archetypes — an IC with a niche stack, an enterprise
CIO, an over-market executive. They are synthetic, every file says so, and they sit in a
subdirectory because `mcp/server.py`'s bench reads a non-recursive glob: a fixture there can never
be listed by a served tool. `--profiles profiles/fixtures` is a separate run from the real bench.

## After running it

Report, per candidate: the categories, the thickness **and how it was arrived at** (one row, or the
thinner of several), the expected thickness and window, every gap the derivation named, and — for a
sweep — the motions in order with their blocks. For a re-plan: the reading, `coverage`'s own move,
which blocks changed and which had nothing wider to take, and any drop-heavy feed with the reason it
was not re-planned from.

## References

- **`../recruiting-support/references/categories.md`** — the whole derivation. Four rows, three
  properties, five motion blocks, the word-to-count map, and the multi-category rule. This skill
  reads it at run time and takes the whole authority; a change there changes every plan.
- **`../recruiting-support/references/candidate-profile-contract.md`** — the `search_plan` shape,
  the stale-by-name rule, and the profile fields the derivation reads. This skill takes the shape.
- **`../recruiting-support/references/elicitation-playbook.md`** — step 0 writes `category`; the
  per-category probes fill the answers this skill derives from. This skill takes the entry
  condition and nothing else.
- **`../coverage/SKILL.md`** — the four readings and each one's move, in words. This skill takes the
  reading and prints that skill's own move string; it never restates the table.
- **`references/replan-moves.md`** — which blocks each reading widens. This skill's own judgment.
- **`contract.json`** — `query_fields.search_plan.shape`, the schema the written plan is checked
  against. This skill takes the whole shape.
