---
name: search-init
description: Derive a candidate's search_plan from the category table and orchestrate the sourcing motions, running none itself. Use when a profile is newly elicited, a motion refuses for want of a plan, a lane is proposed, or coverage reports. Not for eliciting → the playbook; not for running a motion.
generated_from: hand-built
---

# `search-init` — the entrant

Starts after elicitation, configures every sourcing motion, orchestrates them in the lifecycle's
order, and **never runs a motion itself**. `scripts/plan.py derive` reads the candidate's category
row in `../recruiting-support/references/categories.md` at run time and writes `search_plan`:
demand visibility, market thickness, buyers, and one parameter block per motion. No cell is retyped
into the script.

## When it runs

| Condition | Do |
|---|---|
| `elicitation_status: elicited`, no `search_plan` | `derive` |
| `search_plan.written` predates `elicited` — stale by name | `derive` again |
| A lane carries `status: proposed` — `lanes_proposed` | judge it (below) before anything downstream reads the plan |
| The start of any sweep | `sweep --dry-run`, which reports the state above per candidate |
| `coverage` reported a reading | `replan` — `references/replanning.md` |

Never hand-edit `search_plan`; re-derive it (`--force` when `categories.md` itself changed). The
one sanctioned hand edit is a lane's own `status`, `judged` and `judged_note`.

## Refusals — each names its remedy, none writes a plan

- **`not_elicited`** — no elicitation recorded. Run the playbook.
- **`category_missing`** — elicited, no `category`. Run the playbook's category step.
- **`category_unknown`** — outside the four; name them and `categories.md`.
- **`plan_invalid`** — a field `contract.json` declares required is missing. `posted_demand.titles`
  is the standing case; the remedy is elicitation, never a contract change.
- **A required cell with nothing to fill it** — the `ic` row requires `company_discovery.stack`.

**A category is never inferred** from a title, a résumé or the narrative: a plan derived from a
guessed category is wrong in a way that looks fine.
`why:` `docs/decisions/2026-09-22-search-init-rulings.md`

## Lanes — derived, then judged, before any sweep reads them

`derive` proposes `search_plan.lanes`, one per cluster of the plan's own `posted_demand.titles`
sharing a content word, each with `id`, `label`, `narrative`, `titles`, `boards`, its share of
`expected_thickness`, `derived_from` (the exact `answer_literal` quotes) and `status: proposed`.

**The agent judges each lane; the operator never hand-writes one.** Read its `derived_from`
against the profile's own statements, then write onto the lane and commit: `status` (`kept`;
`merged`, naming the lane that absorbs its titles; or `dropped`), `judged`, and a one-line
`judged_note`. A judgment survives a re-derive while the lane's titles are unchanged. A lane with
no `derived_from` is a bug, not a thing to judge (`does not count`).

Any `proposed` lane refuses `sweep`; `search_plan`, `coverage_report` and `match_roles` read only
`kept` lanes.

## The rest, in order

- **Derivation** — `references/the-derivation.md`, before the first `derive`.
- **Orchestration** — every motion, every candidate, in order; `--dry-run` is required.
  `references/the-orchestration.md`, before the first `sweep`.
- **Re-planning** — which reading widens which blocks. `references/replanning.md`.
- **What this does not do** — no general override. `references/what-this-does-not-do.md`.
- **What checks the plan** — `contract.json`'s `query_fields.search_plan.shape`.
  `references/what-checks-the-plan.md`.

## After running it

Report per candidate: categories; thickness and how it was arrived at; expected thickness and
window; every gap named; proposed lanes with their
`derived_from`; for a sweep, the motions in order with their blocks; for a re-plan, the reading
and which blocks changed.
