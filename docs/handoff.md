# Handoff — sift-recruiting

**This file is overwritten every session.** One path; `git log docs/handoff.md` has the previous
ones. Written 2026-09-18, end of session.

## State, as of 2026-09-18

| | main | served / parity |
|---|---|---|
| `sift-recruiting` | this PR's merge; last code `8b7ebae` (bridge) | Fly machine serves `8c00254`; served skill index is one skill behind the tree (`mcp-local-test`) |
| `dmg-sift` | `029156b` | render parity **4/4** |

Contract **5.1.0**. Corpus **15 pool / 17 staged / 9 archive / 7 targets**. Nothing open in either repo.

## Standing orders (operator, 2026-09-17)

- **Merge on green, both repos, without asking.** Red or pending means do not, and say why.
- **Practice-scoped choices stay in the practice.** The generator changes only when the machinery
  is wrong for every practice.
- **Keep repo prose short, and dated.** History lives in the cited report.

## What is true now, one line each

- **The live MCP entry is a stdio bridge under `doppler run`** (`skills/mcp-local-test`, PR #186):
  the bearer resolves however Claude Code was launched; `bridge.py probe` is the check. A changed
  project entry needs one `/mcp` approval in the running session, not a relaunch.
- **The first sourcing run happened** (`field-reports/2026-09-18-hiring-triggers-run.md`): 180 wire
  items and five EDGAR queries read for `matt-fili`, seven targets written, one confirmed, 0 credits.
- **`company-discovery` cannot run for `matt-fili`**: `search_plan.company_discovery.stack` is null.
  Ask the candidate for the stack (rule 3); its `stage` list is also on the old vocabulary.
- **`resolve_bindings` wants every tool's schema or none.** Trimmed schemas for a few tools resolve
  wrong at the "schema" rung with no warning. Names-only resolves six of nine; three rows are
  ambiguous and need the operator's pick (report §1).
- **No judgment ledger** (#177); **the corpus stays in this repo, by agreement**; **`company_stage` is
  an exclusion of `established`** (#178); **bindings resolve by capability** (#181); **seven
  dimensions declared**; **`contract.json` ships in the image**.

## Next act

1. **Operator decisions**, each one line: the stack for `company-discovery`; the three ambiguous
   binding rows; the three source-rules rows the run proposes (`globenewswire/86` on
   `interim_in_seat` and `exec_departure`, `globenewswire/11` on `new_ceo`) and the `pe_add_on` `ic`
   cell that disagrees with `categories.md`.
2. **Re-check the six unconfirmed targets** on the surfaces each record names; Truveta's leadership
   page reading "interim" is the one that unlocks a C-suite seat at a healthcare-data company.
3. **`so-what` over `ayble-health` and the bench; `coverage` over the 2026-09-15..18 window.**
4. **Enrichment is optional and priced**: `apollo_organizations_enrich` is 1 credit per company
   found; confirm the count before any call. The three pool rows with an unsourced rung (Pivotal,
   Tebra, Trella) are the standing candidates.
5. Then Phase 5's two generator defaults; Phases 6–8.

## Open items, priority order

1. Clario is closed and still in the pool, reported UNVERIFIABLE: verifier `method`/`body`, archive by hand, file it.
2. dmg-sift #750 (`verify_pool` archives mid-pass) and #751 (median guard).
3. `search_plan.company_discovery.stage` on the old vocabulary; ask before changing (rule 3).
4. `category`: whether `functional_leader` stays.
5. Loxo as the pipeline store; plugs in through the bindings on the agent's side.
6. `tools/check_targets.py` reads `interim_in_seat`'s "Press" as no source; decide whether the table
   names feeds or the checker learns the word.
7. Redeploy so the served skill index carries `mcp-local-test` (`deploy.md`; served-SHA check under
   `doppler run`).
8. Stale worktrees and merged branches in `~/Dev/dmg-sift` and here.

## Environment

- Python **3.13** always (`uv run --python 3.13 --script …`); never bare `uv run` in `~/Dev/dmg-sift`.
- `tools/relock.py` hashes **committed** content; `--refresh <path>` with the path written out.
- `plan.py derive` re-derives only when the profile's `elicited` is newer than the plan's `written`.
- Deploy: `fly deploy --build-arg GIT_SHA=$(git rev-parse HEAD) --build-arg GIT_BRANCH=main`.
- `sift-recruiting-live` in `.mcp.json` is a stdio bridge started under `doppler run`
  (`skills/mcp-local-test`); a 401 means run its probe, never export the token.
- EDGAR and the wires are fetched by this session's own client with the operator's contact as
  User-Agent; the SEC's ceiling is ten requests a second.
- Do not reach for `/loop`, workflows or subagent fan-out here. The work is sequential.

## Read first

`CLAUDE.md` · `field-reports/2026-09-18-hiring-triggers-run.md` · `skills/mcp-local-test/SKILL.md` ·
`~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md` · `docs/decisions/2026-09-17-*.md`.
