# Handoff — sift-recruiting

**This file is overwritten every session.** One path; `git log docs/handoff.md` has the previous
ones. Written 2026-09-21, end of session.

## State

| | |
|---|---|
| `sift-recruiting` | `3600f55` on `main`, tree clean |
| `dmg-sift` | `029156b`, render parity **4/4** |
| served | contract **5.2.0**, SHA matches `origin/main`, 17 skills on the index |
| corpus | **16 pool · 17 staged · 9 archive · 19 targets** (12 discovery, 7 trigger) · 56 ledger rows |

Six PRs merged this session: #186 the Doppler bridge, #187 the trigger sweep, #188 the audit,
#189 the discovery-key generalization, #190 discovery's first run, #191 lanes and the graduation.
Nothing open in either repo.

## Standing orders (operator)

- **Merge on green, both repos, without asking.** Red or pending means do not, and say why.
- **Practice-scoped choices stay in the practice.** The generator changes only when the machinery
  is wrong for every practice.
- **Keep repo prose short, and dated.** History lives in the cited report.

## What is true now, one line each

- **The live MCP entry is a stdio bridge under `doppler run`** (`skills/mcp-local-test`). The bearer
  resolves however Claude Code was launched; `bridge.py probe` is the check. A changed project entry
  needs one `/mcp` approval **in the running session** — not a relaunch.
- **`company-discovery` inverts from a discovery key, not a stack** (contract 5.2.0). Four kinds —
  `stack`, `enterprise_system`, `segment`, `ownership` — named per category in `categories.md` and
  derived into `search_plan.company_discovery.keys`. On targets, `discovery_key {kind, value,
  evidence}` replaced the stack-only field.
- **All nine binding capabilities resolve, none ambiguous.** `org.search_by_attribute` on the free
  organization lookup; reveal is one person per call; send is the send verb. Caveat: the `cost`
  column is per **slot**, so a free capability in a paid slot still reads "variable (credit)" —
  `spends` is the field to read.
- **`resolve_bindings` wants every tool's schema or none.** A partial set resolves wrong at the
  "schema" rung with no warning. Names-only is correct and is what every run here used.
- **The three lanes are judged `kept`** (2026-09-21, reasons on each). `plan_state` is clear. The
  `ai` lane's note records the merge case rather than taking it: zero over two windows, fold it into
  `data-analytics`.
- **Not one row satisfies every stated dimension**, now across 16. Same finding as 2026-09-17 across
  15. `pool_shape_verdict` fires on `first_of_function`: 3 of 16 satisfy and 12 state no value — a
  gap in the corpus, not in the order.
- **No judgment ledger** (#177); **the corpus stays in this repo, by agreement**; **`company_stage`
  is an exclusion of `established`** (#178); **seven dimensions declared**; **`contract.json` ships
  in the image**, so a contract or bindings change is a redeploy.

## Blocked on the operator — nothing below moves without these

1. **Which systems of record have you run a function on?** Epic, Veeva, a claims platform, a
   warehouse. Unlocks the `enterprise_system` discovery key, which this session could not run.
   "None" is a real answer and leaves `segment` doing the work alone.
2. **Three missing rows in `source-rules.md`.** Add `globenewswire/86` to the `interim_in_seat` and
   `exec_departure` rows, and `globenewswire/11` to `new_ceo`. Until then Truveta and Velocity
   Clinical carry `unruled` events and **no implied seats**. Also: `pe_add_on`'s `ic` cell names a
   seat `categories.md` does not trigger on, and the checker reds it.
3. **Does `functional_leader` stay in the category list?** Open since 2026-09-17.
4. **Rotate the Fly token in Doppler** — it is revoked (`no verified tokens … root banned`). The
   2026-09-18 deploy ran on the local `fly auth` login. A headless deploy fails today.

## Next act, in order

1. **Re-read the six unconfirmed targets** on the surfaces each record names. Truveta's leadership
   page reading "interim" is the one that opens a C-suite seat at a healthcare-data company.
   The others: AVAVA, FIZE Medical, ImpriMed, Velocity Clinical, Veridian.
2. **`so-what` over `ayble-health`** — the only confirmed target — **and `coverage` over the
   window**, which now holds hiring-triggers, company-discovery and posted-demand rows together.
3. **Widen the two thin lanes.** `sales-engineering-solutions` holds **one** row and `ai` two. That
   is the lane split working, not failing: both were invisible inside a blended eleven-row order.
   Either source more for them or re-ask the titles.
4. **Run `company-discovery` on the `enterprise_system` key** once question 1 is answered.
5. Then Phase 5's two generator defaults; Phases 6–8.

## Open items, lower priority

1. Clario is closed and still in the pool, reported UNVERIFIABLE: verifier `method`/`body`, archive
   by hand with cited evidence, file it.
2. dmg-sift #750 (`verify_pool` archives mid-pass) and #751 (median guard).
3. `search_plan.company_discovery.stage` is on the old vocabulary (`growth`/`hypergrowth`/
   `established`/`turnaround` rather than `contract.json`'s letters); ask before changing a
   query-side vocabulary (rule 3).
4. `tools/check_targets.py` reads `interim_in_seat`'s "Press" as no source; decide whether the table
   names feeds or the checker learns the word.
5. Loxo as the pipeline store; plugs in through the bindings on the agent's side.
6. Three pool rows have an unsourced funding rung (Pivotal, Tebra, Trella). Enrichment is 1 credit
   per company found; confirm the count before any call.
7. Stale worktrees and merged branches in `~/Dev/dmg-sift` and here.

## A pattern worth carrying

Four contradictions between prose and checker surfaced this session, all the same shape: a rule
written for a path nobody had executed. The stack-only entry, `implied_seats: {}`, a named board
with empty `postings_seen`, and two stale expectations in `derive_test.py` frozen against a profile
re-elicited five days later. **Run the path before trusting the prose**; this repo has no CI, so
nothing else catches them.

## Environment

- Python **3.13** always (`uv run --python 3.13 --script …`); never bare `uv run` in `~/Dev/dmg-sift`.
- `tools/relock.py` hashes **committed** content — commit, then `--refresh <path>` with paths written out.
- `plan.py derive --force` is the only way to re-derive a fresh plan (use it when `categories.md`
  changed); a lane judgment is written onto the lane by hand, which the judge step sanctions.
- Deploy: `env -u FLY_API_TOKEN fly deploy --build-arg GIT_SHA="$(git rev-parse HEAD)" --build-arg
  GIT_BRANCH=main --app sift-recruiting` — the `-u` is what avoids the revoked Doppler token.
  Then `doppler run … ./skills/deployment-audit/scripts/served-sha.sh`.
- EDGAR and the wires are fetched by the session's own client with the operator's contact as
  User-Agent; the SEC's ceiling is ten requests a second.
- Do not reach for `/loop`, workflows or subagent fan-out here. The work is sequential.

## Read first

`CLAUDE.md` · `field-reports/2026-09-18-company-discovery-run.md` ·
`field-reports/2026-09-18-company-discovery-generalization-audit.md` ·
`field-reports/2026-09-18-hiring-triggers-run.md` · `skills/mcp-local-test/SKILL.md` ·
`~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md`

The slate as published for the operator, 2026-09-21:
<https://claude.ai/artifact/CFa4AgAV4vGGdgvhzC5qbq>
