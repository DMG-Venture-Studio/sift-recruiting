# 2026-09-22 — coverage reading for matt-fili

`read_coverage.py report --ledger sourcing.jsonl --profile profiles/matt-fili.json`, window 30d,
expected thickness 1 (from the plan; `executive` is the thinner of his two categories).

**Whole window: 56 rows, 23 new-to-pool records found against an expected 1 — AS_EXPECTED_OR_THICKER.**

| slice | reading | yield | move |
|---|---|---|---|
| motion `company-discovery` | HEALTHY | 12/89 new, untrended | keep sweeping |
| motion `hiring-triggers` | HEALTHY, drop-heavy | 7/326 new, untrended (262 dropped) | keep sweeping; the drops are capture quality, not thickness |
| motion `posted-demand` | **SOURCE_EXHAUSTED**, drop-heavy | 4/26 new, collapsing | **widen to `company-discovery` on his own keys, add boards** |
| source `greenhouse` | SOURCE_EXHAUSTED | 2/6, collapsing | same |
| source `lever` | SOURCE_EXHAUSTED, drop-heavy | 2/40, collapsing | same |
| every wire and EDGAR source | HEALTHY, drop-heavy | 0–3 new of 20 each | keep sweeping; narrow each feed's kind claim in `source-rules.md` |

**What it means.** Posted demand for his titles has run dry on the two boards swept, and the
reading's own move is the next act already planned: run `company-discovery` on the
`enterprise_system: Databricks` key, which is what a leader's plan inverts from. The wires are
finding events at the expected thin rate; their drop-heavy flags are the feeds' kind claims being
too broad (every subject feed carries several shapes), a capture problem `source-rules.md` now
addresses for the two leadership feeds (#193) and not a reason to widen.

**Not a fifth reading:** every drop-heavy flag rides beside a HEALTHY reading and none of them is
SOURCE_EXHAUSTED.
