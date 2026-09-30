# 2026-09-30 — lane throughput: where the 30–45 minutes go

The operator reported 30–45 minute runs. An evaluator profiled the session transcripts under
`~/.claude/projects/` and a researcher looked for speedups; this records what was measured and what
changed. The 2026-09-18 and 2026-09-22 run transcripts are not on this machine, so the lane numbers
are from the newest sessions that are (2026-09-07 to 09-15).

## Measured

- **Served skill runs are short.** A headless `so-what` took 2.6 min; a headless sourcing sweep
  took 5.2 min. Both batched their tool calls.
- **Lane sessions are where the time is.** 20–40 min each, and about 88% of it is model
  round-trips. Tools are 2–3 min a lane; relock (4–5s), `gh` (1s) and the full serial test loop
  (59s) are under 10% together.
- **No lane ever made a parallel call.** Of 3,241 tool-using turns across the
  `*-sift-recruiting-main-lanes-*` sessions, 5 had more than one call; each round-trip costs 3–5.6s
  before any work. Collapsing consecutive independent reads replays to 100.9 of 503.6 lane minutes
  saved (20%), 21–40% on the 20–40 minute lanes. An upper bound from replayed timelines, not an A/B.
- **Re-reads inflate context.** 54% of Reads re-read a file already read; `mcp/server.py` was read
  51 times in one lane, which carried a mean 414k tokens of context into every turn.
- **Long thinking before small acts.** Turns of 2k+ output tokens were 7% of calls and 27–46% of
  model time; 26 of them preceded a single short Bash call.
- **Tests ran 15–21 times a lane**; blocking review subagents took 13–53 min in Cycles 8–10; one
  lane logged 1,184 wall-clock minutes for 22 of work because the host slept.

## Changed

| sink | change |
|---|---|
| serial tool calls | `CLAUDE.md` Working posture and the lane standing rules: independent reads go in one message; "the work is sequential" is about agents, not tool calls |
| `server.py` paging | symbol map once, then ranges (`CLAUDE.md`, standing rules) |
| long thinking | open design choices go into the nod question (standing rules); mechanical lanes launch at `--effort medium` (`launch-lines.md`) — **not yet measured** |
| repeated suites | `tools/gate.sh`: relock always, `match.py validate` when `pool/` or `staged/` moved, suites eight at a time (~15s against ~59s serial) unless the diff is corpus-only |
| target contradictions found late | `.claude/settings.json` PostToolUse hook runs `check_targets.py` (0.4s) on any write under `targets/` |
| blocking reviewers | standing rule: background them |
| host sleep | launch lines run under `caffeinate -i` |

Re-measure after the next cycle's lanes: parallel-call share, lane wall-clock, and whether
`--effort medium` changed a mechanical lane's result as well as its time.
