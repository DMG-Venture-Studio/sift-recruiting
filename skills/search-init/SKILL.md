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
| A plan carries a `lanes` entry whose `status` is `proposed` — **`lanes_proposed`** | Judge it (below) before anything downstream reads this plan |
| The start of any sweep | `sweep --dry-run`, which reports the state above per candidate |
| `coverage` reported a reading for a candidate | `replan` (see `references/replanning.md`) |

## The three refusals, and why they are the feature

Each opens with its own word, and none of them writes a plan.

- **`not_elicited`** — the profile records no elicitation, so there are no answers to plan from.
  Run the playbook. This is the existing gate's word, the same one `float.py` and the served
  `search_plan` tool use.
- **`category_missing`** — elicited, but no `category`. Say **"run the playbook's category step"**
  and stop. `profiles/<id>.json` — the one profile on file today — is this case today, on purpose.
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
  `posted_demand.titles` is the standing case, when a profile carries no `titles` at all —
  `candidate-profile-contract.md` declares the field (it did not always; #93/#94 fixed that), so the
  remedy today is the playbook's own elicitation step, not a contract change.
- **A `**required**` cell with nothing to fill it** — the `ic` row marks `company_discovery.stack`
  required, so an `ic` profile with no stack refuses rather than planning a company-discovery motion
  that has nothing to invert.

## Lanes — derived, then judged, before any sweep reads them (ruled 2026-09-11, #153)

A generalist's plan carries more than one function: matt-fili's own titles span data/analytics
leadership and sales-engineering leadership, and a plan that read them as one window let the first
sweep's luck narrow him to whichever market it happened to fill. `derive` now also proposes
`search_plan.lanes` — one per cluster of the plan's own `posted_demand.titles` that share a content
word (`scripts/derive.py`'s `derive_lanes`), each carrying `id`, `label`, `narrative`, `titles`,
`boards`, its own share of `expected_thickness`, `derived_from` (the exact `answer_literal` quotes
it was built from), and `status: "proposed"`.

**The operator never hand-writes a lane — the agent judges each proposed one.** Read a lane's
`derived_from` against the rest of the profile's own statements, then write onto that lane, in the
profile file, and commit:

- `status`: `kept` (the titles are a real, distinct market), `merged` (fold it — say which lane it
  joins in `judged_note` and move its `titles` there), or `dropped` (not a real lane — say why);
- `judged`: today's date;
- `judged_note`: one line, the reason.

**A lane with no `derived_from` is not something to judge — it is a bug** (`does not count`,
below): every lane's `derived_from` traces to an actual `answer_literal`, never composed.

A plan carrying any `proposed` lane refuses `sweep`, and `search_plan`/`coverage_report`/
`match_roles` read only `kept` lanes — a `proposed` or `dropped` one is invisible downstream, and a
one-lane plan with its lane kept behaves exactly as a one-lane practice always has.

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

The acceptance run's synthetic fixtures were reset on 2026-09-08; the field report is their record.

## After running it

Report, per candidate: the categories, the thickness **and how it was arrived at** (one row, or the
thinner of several), the expected thickness and window, every gap the derivation named, the lanes
`derive` proposed and their `derived_from`, and — for a sweep — the motions in order with their
blocks. For a re-plan: the reading, `coverage`'s own move, which blocks changed and which had
nothing wider to take, and any drop-heavy feed with the reason it was not re-planned from.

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
