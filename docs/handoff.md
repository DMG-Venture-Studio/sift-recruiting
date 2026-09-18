# Handoff — sift-recruiting

**This file is overwritten every session.** One path; `git log docs/handoff.md` has the previous
ones. Written 2026-09-18 (end of the 2026-09-17 session), for a fresh session with cleared state.

## State, as of 2026-09-18

| | main | served / parity |
|---|---|---|
| `sift-recruiting` | `4e6b857` (docs); last code `8c00254` | Fly machine v26 = `8c00254`, served-SHA **MATCH** (checked by `dmg-sift-6a`) |
| `dmg-sift` | `029156b` | render parity **4/4** |

Contract **5.1.0**. Corpus **15 pool / 17 staged / 9 archive**. Nothing open in either repo.
Phases **1–3 done**; Phase 4 effectively done; Phase 5 rewritten (below); Phases 6–8 not started.

## Standing orders (operator, 2026-09-17)

- **Merge on green, both repos, without asking.** Red or pending means do not, and say why.
  `dmg-sift-6a` also merges in the generator under its own operator's approval.
- **Practice-scoped choices stay in the practice.** Which renders or surfaces a practice keeps is
  decided here (render list, server registration), never by a generator ticket. The generator
  changes only when the machinery is wrong for every practice.
- **Keep repo prose short, and dated.** Notes, docstrings, skill steps: one to three sentences,
  the date or ruling they rest on, history in the cited report.

## What is true now, one line each

- **No judgment ledger** (#177). A rank is inferred from the candidate's stated facets and never
  learns from what happened to earlier rows. Where a pair stands is a CRM's job (**Loxo, unexplored**)
  or the agent's notes; the served surface records nothing about acts. Six rendered scripts
  (`record`, `float`, `track`, `board`, `gaps`, `train`) are not rendered here; the generator is untouched.
- **The corpus stays in this repo, by agreement.** It is `expected_from_agent` by the state
  contract's own name and the served side takes it by value; move the canonical copy out only when
  a real store (Loxo or other) can produce contract-shaped records. Then this repo is contracts,
  skills, scripts and bindings only.
- **`company_stage` is an exclusion of `established`** (#178): corporate is the miss, any venture
  rung satisfies. Pool: 5 satisfied · 7 missed · 3 unknown (Pivotal, Tebra, Trella — rung
  unsourced; fix by sourcing a named round, or move the preference to `company_type`).
- **`first_of_function`** (#173): 6 true / 35 null, from each record's own text; no `false`.
- **Pool-shape verdict** (dmg-sift #761, #174): per dimension, below 20% or above 90%, names its
  cause, switches nothing; `reading-a-ranking.md` rule 7. No verdict fires on today's pool.
- **Bindings resolve by capability** (#181): served `resolve_bindings(tools)` + `bindings.capabilities.json`.
  The attached Apollo connector's real names and Tower's registered names both resolve
  `record-enrichment` and `counterparty-source` at the schema rung. Built practice-side; promote
  to the generator only when a second practice needs it, carrying the refusal rung first.
- **Seven dimensions declared**: company_stage, first_of_function, functional_focus, industry,
  remote_posture, seniority (null band, "shown, not judged"), vertical. `stated_weights_ignored: []`.
- **`contract.json` ships in the image**: a contract change is a redeploy; profiles and the corpus
  arrive by value and are not.

## Next act — the sourcing run (the first output a headhunter would call a result)

1. Open a Cowork session **with the Apollo connector attached**.
2. `pool_stats()`, then `resolve_bindings(tools=<the tool list your host handed you>)`. Put the
   `table` in front of the operator. An `unresolved` row means no reachable tool for that step.
3. Run `skills/hiring-triggers` and `skills/company-discovery` for **venture-backed companies in
   the candidate's segment** (not payer, provider or pharma; corporate is the miss). Confirm before
   any row that spends; estimated cost before, actual after; cite every fact into `evidence`.
4. Format new postings to `jd-input-contract.md`, `validate_record`, admit to `pool/`, re-rank,
   read the pool-shape line before any row, show the whole slate (rule 6).

After that: Phase 5's two small generator defaults (bake-off winner rule, relative tie gap — no
claims attached, the 30-row gate is gone); then Phases 6–8 (every skill rewritten to budget,
prompts, the pack, the plugin split — ~3× the directive's estimate).

## Open items, priority order

1. Clario is closed and still in the pool, reported UNVERIFIABLE (CXS detail 403 for that job only):
   (a) `method`/`body` on the verifier shape, (b) archive by hand with cited evidence, (c) file it.
2. dmg-sift #750 (`verify_pool` archives mid-pass, a live defect) and #751 (median guard).
3. `search_plan.company_discovery.stage` still on the old vocabulary (contract's `search_plan`
   shape); ask before changing a query-side vocabulary (rule 3).
4. `category`: whether `functional_leader` stays — the operator's one-line call.
5. Loxo: explore as the pipeline store; plugs in through the bindings on the agent's side.
6. Shared `~/Dev/dmg-sift` checkout: four stale worktrees from 2026-09-16 (`exclusion-wt`, `post2`,
   `pre2`, `scoping-wt`) and five merged local branches here — `git worktree remove`, `git branch -d`.

## Environment

- Python **3.13** always (`uv run --python 3.13 --script …`); never bare `uv run` in `~/Dev/dmg-sift`
  — work in a worktree off `origin/main` under the scratchpad, `uvx --python 3.13 --with-editable . …`.
- `tools/relock.py` hashes **committed** content; `--refresh <path> <path>` with the paths written
  out (zsh does not word-split `$VAR`).
- `plan.py derive` re-derives only when the profile's `elicited` is newer than the plan's `written`.
- Deploy: `fly deploy --build-arg GIT_SHA=$(git rev-parse HEAD) --build-arg GIT_BRANCH=main`; the
  served-SHA check needs the bearer, which `dmg-sift-6a` holds and runs on request.
- `sift-recruiting-live` in `.mcp.json` is a stdio bridge started under `doppler run`
  (`skills/mcp-local-test`), so the bearer resolves however Claude Code was launched; the probe
  there is the check. A plain HTTP entry sent an empty bearer and got 401 (found 2026-09-18).
- Do not reach for `/loop`, workflows or subagent fan-out here. The work is sequential.

## Read first

`CLAUDE.md` · `~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md` (phases,
findings, ACs) · `field-reports/2026-09-16-live-run-directive.md` · `docs/decisions/2026-09-17-*.md`
(six files: first_of_function, company-stage corporate-is-the-miss, a practice declines a
capability, and the three vocabularies).
