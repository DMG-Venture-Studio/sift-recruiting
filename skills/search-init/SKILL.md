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
| `coverage` reported a reading for a candidate | `replan` (see `references/replanning.md`) |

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

## The rest of the skill, in order

- **The derivation** — `scripts/plan.py derive`, reading `categories.md`'s table at run time; no
  cell is retyped into the script. `references/the-derivation.md`.
- **The orchestration** — every motion, every candidate, in the lifecycle's order spec §8 fixes;
  `--dry-run` is required and the sweep prints each motion's block plus the coverage reading.
  `references/the-orchestration.md`.
- **Re-planning from a reading** — which reading widens which blocks; `NOTHING_POSTED` rewrites
  nothing. `references/replanning.md`.
- **What this derivation does not do** — there is no general override mechanism, and `derive` does
  not re-stamp a plan that is already fresh. `references/what-this-does-not-do.md`.
- **What checks the plan** — `contract.json`'s `query_fields.search_plan.shape`, a second reader of
  one declaration. `references/what-checks-the-plan.md`.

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

## Read next

- **`references/the-derivation.md`** — read before the first `derive`.
- **`references/the-orchestration.md`** — read before the first `sweep`.
- **`references/replanning.md`** — read whenever `coverage` reports a reading.
- **`references/what-this-does-not-do.md`** — read once, so a fully-derived-looking plan is never
  over-trusted.
- **`references/what-checks-the-plan.md`** — read if a plan is refused as invalid.
- **`../recruiting-support/references/categories.md`** — the whole derivation lives here; a change
  there changes every plan.
- **`../recruiting-support/references/candidate-profile-contract.md`** — the `search_plan` shape
  and the profile fields the derivation reads.
- **`../recruiting-support/references/elicitation-playbook.md`** — step 0 writes `category`; the
  per-category probes fill the answers this skill derives from.
- **`../coverage/SKILL.md`** — the four readings and each one's move, in words.
