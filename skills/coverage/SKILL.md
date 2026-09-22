---
name: coverage
description: Read the factory's coverage reading for one candidate's window and turn it into this domain's next move. Use when asked "are we finding enough", after a sweep, or before search-init widens. Not for writing sourcing.jsonl rows → the sourcing motions; not for re-planning → search-init.
generated_from: hand-built
---

# Coverage — a factory reading, turned into this domain's move

`posted-demand`, `hiring-triggers` and `company-discovery` each write one `sourcing.jsonl` row per
candidate per query (`../posted-demand/references/sourcing-jsonl.md`). The rendered
`../recruiting-support/scripts/coverage.py` turns those rows into one of four named readings,
crossing **thickness** (distinct new-to-pool records in the window, against what this candidate's
bench expects) with **yield trend**. **The reading is the factory's; the move is this skill's.**
`scripts/read_coverage.py` imports the render in-process and writes nothing. `why:` `docs/decisions/2026-09-22-coverage-rulings.md`

## Where the two arguments come from

`window_days` and `expected_thickness` are read off the candidate's own profile, never invented:
`search_plan.coverage`, derived by `search-init` from the category's `market_thickness` through
`../recruiting-support/references/categories.md`.

    --profile profiles/<id>.json

A profile with no `search_plan.coverage` block **refuses by name**; point the operator at
`search-init`. Never guess either number yourself.

For a profile carrying `search_plan.lanes`, this CLI reads the whole window (rows scoped
`<candidate>` or `<candidate>/<lane id>`) and has no `--lane` flag; the served `coverage_report`
also returns one reading per `kept` lane, so read a laned split through it.

Without a profile: `--scope <id> --window-days 30 --expected-thickness 1`; omit `--scope` for
every row.

## Running it

    uv run --script skills/coverage/scripts/read_coverage.py report \
        --ledger sourcing.jsonl --profile profiles/<id>.json

One line per (motion, source) slice: the reading, yield and trend, the move, and — when the slice
returned anything — `dropped <excluded>/<returned>`, the share the capturing motion's own rules
kept out. A slice at or above `DROP_HEAVY_FRACTION` (0.2) also carries `[drop-heavy <name>]`;
`--json` carries the same per slice.

Two honesty cases, stated rather than silent:

- **Rows exist for this candidate but none fall inside the window** — say so; it is not a reading.
- **No row is scoped to this candidate anywhere** — say so, and that this is *not*
  `NOTHING_POSTED`, which is reserved for rows that exist and yielded zero.

## The reading → move table (spec §4.6, verbatim)

| reading | what it means | the move |
|---|---|---|
| `HEALTHY` | as expected or thicker, yield flat or rising | keep sweeping — this is finding what was expected |
| `SOURCE_EXHAUSTED` | as expected or thicker, yield collapsing or zero | widen to `company-discovery` on this candidate's own `keys`, add boards |
| `THIN_MARKET` | thinner than expected, yield nonzero | confirm the plan's `expected_thickness`, raise the weight of `hiring-triggers` and `candidate-marketing` for this candidate |
| `NOTHING_POSTED` | thinner than expected, yield zero across the window | say so to the recruiter plainly, propose the marketing motion |

This table is the only place these four sentences are written; `scripts/read_coverage.py` reads
it at run time.

**A `drop-heavy` feed is not a fifth reading.** It names a capture-quality problem, never a
thickness one: narrow that feed's kind claim in `../hiring-triggers/references/source-rules.md`.
Never read it as `SOURCE_EXHAUSTED`, which would widen sourcing for a problem widening cannot fix.

## After running it

Report which candidate this read, the window and expected thickness, every slice's reading and
move, and either honesty case when it applies. Then hand it to the operator or `search-init`.
