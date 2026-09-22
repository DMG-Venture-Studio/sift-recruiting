# `coverage`: the rulings its body used to narrate

**Date:** 2026-09-22 (moved out of `skills/coverage/SKILL.md` for the §10.1 budget; each ruling
keeps its own date)

- **Built 2026-09-07** (#22, wave 4, cycle 8) on the factory's `coverage.py` (dmg-sift #508).
  Spec §4.6: the reading is the factory's, the move is this skill's.
- **The interim is over (#65).** `scripts/read_coverage.py` used to vendor the reading arithmetic
  byte for byte because the render did not exist yet; it now imports
  `skills/recruiting-support/scripts/coverage.py` in-process through the same `sys.path` adapter
  `mcp/server.py`'s `_rendered()` uses. One arithmetic, two callers.
- **The table is read at run time (#89)** rather than retyped into the script.
- **One row per candidate per query (#105)** — a read shared across candidates writes one row per
  candidate with that candidate's own counts, never one shared row every served candidate is
  credited from.
- **The refusal posture (#24)** — a profile with no `search_plan.coverage` refuses by name, the
  same posture `posted-demand` holds for a missing plan.
- **Lanes (#153)** — the served `coverage_report` returns a per-`kept`-lane reading; the fix for
  "thin in one lane reads HEALTHY inside a thick window". The CLI has no `--lane` flag.
- **`DROP_HEAVY_FRACTION` = 0.2** was set by the 2026-09-07 `globenewswire/financing` run: 4 of 19
  items dropped as not financings.
- **The worked pair** — `skills/coverage/assets/example-sourcing.jsonl`: an IC's sweep found nine
  against an expected eight, but the later half of the window yielded a fifth of the earlier
  half, so `SOURCE_EXHAUSTED`; the same window read for an over-market executive expecting one
  found nothing across two sweeps, so `NOTHING_POSTED`.
