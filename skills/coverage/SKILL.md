---
name: coverage
description: Read the factory's coverage reading over sourcing.jsonl for one candidate's own window and expected thickness, and turn each named reading (HEALTHY, SOURCE_EXHAUSTED, THIN_MARKET, NOTHING_POSTED) into this domain's next move — source exhausted widens to company-discovery and adds boards, thin market raises the weight of hiring-triggers and candidate-marketing, nothing posted says so plainly and proposes the marketing motion. Writes nothing; computes nothing the factory already computes. Use when the operator asks "are we finding enough for <candidate>", after a sweep, or when search-init needs to know whether to keep sourcing or widen. Not for writing sourcing.jsonl rows (posted-demand/hiring-triggers/company-discovery do that) and not for re-planning search parameters (search-init's job, #24).
generated_from: hand-built 2026-09-07 (#22, recruiting v2 wave 4, cycle 8). The factory's `coverage.py` module (dmg-sift #508) is rendered into this repository as `skills/recruiting-support/scripts/coverage.py`; `scripts/read_coverage.py` imports it in-process for the reading itself (#65 ended the earlier vendored-copy interim) and keeps only its own CLI role.
---

# Coverage — a factory reading, turned into this domain's move

`posted-demand`, `hiring-triggers` and `company-discovery` each write one `sourcing.jsonl` row
per candidate per query — a read shared across several candidates writes one row per candidate,
each with that candidate's own counts, never one shared row every served candidate is credited
from (`../posted-demand/references/sourcing-jsonl.md`, #105). Three sweeps in, the boards return
the same eleven postings and nothing new — is that
source finished, or was this market always thin? The factory's `coverage.py` module answers with
one of four named readings, crossing **thickness** (distinct new-to-pool records the window found,
against what this candidate's bench expects) with **yield trend** (rising, flat, collapsing, or
zero). **The reading is the factory's; the move is this skill's** (spec §4.6) — this skill never
re-derives the arithmetic, only states what to do about what it already says.

In one example: an IC's sweep found nine new records this month against an expected eight — enough
— but the later half of the window yielded a fifth of the earlier half, so the reading is
`SOURCE_EXHAUSTED` and the move is *widen to company-discovery on this candidate's own keys, add boards*. The
same window, read for an over-market executive whose expected thickness is one, found nothing at
all across two sweeps — `NOTHING_POSTED` — and the move is *say so to the recruiter plainly,
propose the marketing motion*. Same ledger, same window, two candidates, two different readings —
`skills/coverage/assets/example-sourcing.jsonl` is exactly this pair, runnable below.

## The interim is over (#65)

`scripts/read_coverage.py` used to vendor `coverage.py`'s reading arithmetic byte for byte because
the render did not exist yet. It exists now, at `skills/recruiting-support/scripts/coverage.py`,
and `read_coverage.py` imports it in-process — the same `sys.path` adapter `mcp/server.py`'s
`_rendered()` uses — instead of carrying its own copy. There is one arithmetic, reached by both
callers, and a change to the render reaches this script's CLI wrapper without anyone editing it.

## Where the two arguments come from

`window_days` and `expected_thickness` are **read off the candidate's own profile, never
invented**: `search_plan.coverage` (`../recruiting-support/references/candidate-profile-contract.md`)
already carries them as a count derived by `search-init` from the category's `market_thickness`
word through `../recruiting-support/references/categories.md`'s table — this skill is downstream
of that derivation, not a second place it happens.

```
--profile profiles/<id>.json
```

reads `id`, `search_plan.coverage.window_days` and `search_plan.coverage.expected_thickness`
straight off the file and scopes the reading to that candidate. **A profile with no `search_plan`
or no `coverage` block refuses this reading by name** — say exactly what is missing and point the
operator at `search-init` (#24), the same posture `posted-demand` holds for a missing
`search_plan` entirely. Never guess a window or a count from the category on your own; that
derivation is `search-init`'s, not this skill's.

**For a profile carrying `search_plan.lanes` (#153), `--profile` still reads the whole-window
reading** — every row scoped to `<candidate>` or `<candidate>/<lane id>` alike
(`../posted-demand/references/sourcing-jsonl.md`). The served `coverage_report` MCP tool goes one
step further and also returns one reading per `kept` lane, each against that lane's own
`expected_thickness`, over rows scoped to that lane exactly — the fix for "thin in one lane reads
HEALTHY inside a thick window". This CLI does not yet take a `--lane` flag of its own; read a laned
candidate's per-lane split through the served tool until it does.

Without a profile on file yet (or for a whole-practice read), state both by hand:

```
--scope <candidate-id> --window-days 30 --expected-thickness 1
```

Omit `--scope` for every row in the ledger, ungrouped by candidate.

## Running it

```
uv run --script skills/coverage/scripts/read_coverage.py report \
    --ledger sourcing.jsonl --profile profiles/<id>.json
```

Prints one line per (motion, source) slice: the reading, its yield and trend, and the move — plus,
whenever the slice's `returned` is above zero, `dropped <excluded>/<returned>`, the share of what
it returned the capturing motion's own reading rules kept out (nothing returned means no share to
state). A slice at or above `DROP_HEAVY_FRACTION` (0.2 — the 2026-09-07 `globenewswire/financing`
drop, 4 of 19, set it) also carries `[drop-heavy <name>]` beside its reading. `--json` carries the
same two numbers as `excluded` and `dropped_share` per slice, plus `drop_heavy`, for the
machine-readable form `search-init` re-plans from. Two honesty cases, stated rather than silent:

- **Rows exist for this candidate but none fall inside the window** — say so, and say it is not a
  reading at all, not a guessed `HEALTHY`.
- **No row is scoped to this candidate anywhere in the ledger** — say so, and say plainly that this
  is *not* the same thing as `NOTHING_POSTED`, which the factory reserves for rows that exist and
  yielded zero. A candidate nobody has swept for yet has no coverage to read, and reporting one
  invents a fact.

## The reading → move table (spec §4.6, verbatim)

| reading | what it means | the move |
|---|---|---|
| `HEALTHY` | as expected or thicker, yield flat or rising | keep sweeping — this is finding what was expected |
| `SOURCE_EXHAUSTED` | as expected or thicker, yield collapsing or zero | widen to `company-discovery` on this candidate's own `keys`, add boards |
| `THIN_MARKET` | thinner than expected, yield nonzero | confirm the plan's `expected_thickness`, raise the weight of `hiring-triggers` and `candidate-marketing` for this candidate |
| `NOTHING_POSTED` | thinner than expected, yield zero across the window | say so to the recruiter plainly, propose the marketing motion |

This table is the whole of this skill's domain judgment. It writes nothing — `search-init` is what
turns a reading into a re-planned `search_plan`; this skill only reports. **This is the only place
these four sentences are written.** `scripts/read_coverage.py` reads this table at run time (#89)
rather than carrying its own copy — edit a move here and the script prints the new sentence with no
edit to it.

**A `drop-heavy` feed is not a fifth reading, and its move is not this table's.** It rides beside
whatever reading the slice already carries and names a capture-quality problem, never a thickness
one: the feed's own declared kind is wrong often enough that reading against it drops a real share
of what it returns. Narrow that feed's kind claim in `../hiring-triggers/references/source-rules.md`
— never treat it as `SOURCE_EXHAUSTED`, which the factory reserves for yield collapse and would
widen sourcing for a capture problem widening cannot fix.

## After running it

Report: which candidate (or the whole practice) this read, the window and expected thickness it
was decided against, every (motion, source) slice's reading and move, and either honesty case above
when it applies. Then hand the report to the operator or to `search-init` — this skill's job ends
at the sentence, per its own non-goal.

## Read next

- **`../recruiting-support/references/candidate-profile-contract.md`** — the `search_plan.coverage`
  shape this skill reads.
- **`../recruiting-support/references/categories.md`** — the thickness → `expected_thickness` table `search-init` applies.
- **`../posted-demand/references/agency-domains.md`** — the nine-key `sourcing.jsonl` shape both sides use (#65).
- **`../recruiting-support/scripts/coverage.py`** — the rendered arithmetic the CLI imports (#65).
