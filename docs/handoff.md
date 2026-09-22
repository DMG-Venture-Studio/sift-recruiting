# Handoff — sift-recruiting

**This file is overwritten every session.** One path; `git log docs/handoff.md` has the previous
ones. Written 2026-09-22, end of session.

## State

| | |
|---|---|
| `sift-recruiting` | `fc03675` on `main`, tree clean |
| `dmg-sift` | `029156b`, render parity **4/4** (untouched this session) |
| served | contract **5.2.0**; **the served image is now behind `main`** — every skill and `mcp/server.py` changed, so `served-sha.sh` will report drift until a local `fly deploy` |
| corpus | **16 pool · 17 staged · 9 archive · 19 targets** (unchanged) |

Six PRs merged this session: #193 the three operator blockers, #194 the skill-budget gate and
one-line provenance, #195/#196/#197 every skill rewritten to the budgets, #198 vendor names out of
the skills. Nothing open in either repo.

## Standing orders (operator)

- **Merge on green, both repos, without asking.** Red or pending means do not, and say why.
- **Practice-scoped choices stay in the practice.** The generator changes only when the machinery
  is wrong for every practice.
- **Keep repo prose short, and dated.** History lives in the cited report.
- **2026-09-22: Phase 5 is punted; Phases 6–8 are the focus, shipped as PRs.** A local
  `fly deploy` on the operator's own login is fine; the Doppler Fly token stays revoked.

## What is true now, one line each

- **Every skill is within the §10.1/§10.2 budgets** (body ≤500 words, description ≤300 chars with
  `Use when` and `Not for`, references ≤1,500 words, `generated_from` one line).
  `tools/check_skill_budgets.py` reds the next overrun by name; its allowance is empty.
  The history each body narrated is in `docs/decisions/2026-09-22-<skill>-rulings.md`.
- **Twelve references were split at their own section boundaries**; each original ends in
  "Continued in" and each continuation opens by naming its parent. `source-rules.md` keeps only the
  parsed table (three readers parse it by column); `tool-contract.md`'s changelog is its own file.
- **Vendor names live on the binding side.** `connectors/apollo.notes.md` (four former skill
  references, verbatim) is served at `connector://apollo/notes`; `resolve_bindings` returns
  `notes_to_read` only for a slot that resolved. `tools/check_vendor_names.py` reds any other
  vendor name in skill prose; the allowed forms are identifiers, the declaration path, the note
  address, egress hosts and the `sourcing.jsonl` source value.
- **`relock.py` runs seven checks**: targets, registration order, links, conventions citations,
  plugin manifest, skill budgets, vendor names. Exit code is the only honest signal — this session
  pushed a red branch once because a `set -e` subshell did not stop on the gate; the chains now
  test `$?` explicitly.
- **The two leadership feeds sit on every leadership row.** Truveta is `interim_in_seat` (decays
  2027-06-12), Velocity Clinical is `new_ceo` (decays 2027-09-18); both `confirmed_by: null` until
  their own surfaces are read. `pe_add_on`'s `ic` cell and `interim_in_seat`'s `functional_leader`
  cell read none, the #51 move.
- **Databricks is the candidate's `enterprise_system` answer** (profile, asked 2026-09-22); the
  `enterprise_system` discovery key can run.
- **`skills-lock.json` records its regime**: hand-written artifacts under the lock, rendered ones
  under render parity, never both (`docs/decisions/2026-09-22-skill-provenance.md`).
- Unchanged: no judgment ledger; the corpus stays here; seven dimensions; not one pool row
  satisfies every stated dimension across 16.

## Blocked on the operator

1. **`functional_leader` stays alongside `executive`?** Recommendation: **keep** — 13 of 16 pool
   rows are VP, Head or Director seats, the band that row configures, and the growth-round row
   implies "first-time VP/Head of that function", which is the build-then-run seat. The profile
   already carries both; a "keep" needs only the `answer_literal` note updated.
2. **A vocabulary ruling on the vendor identifiers.** `buyers[].apollo_id`,
   `apollo_people_search` and friends are the last vendor names in skill prose, allowed by the gate
   for a stated reason. Renaming them is a contract-plus-records-plus-checker change in one commit
   (rule 1). Yes, no, or later.
3. **The plugin split (§10.11).** Recommendation: **do not split now.** The plugin docs forbid a
   plugin referencing files outside its own directory, so three plugins means moving skills into
   three trees, which breaks every `../<skill>/references/…` link a served reader follows, and each
   plugin would start its own copy of the MCP server. Descriptions now route by audience, which was
   most of the point. Revisit when a second practice adopts the shape, as §11.5 says.
4. **Redeploy** so the served skills and server match `main` (local `fly deploy`, then
   `served-sha.sh` under `doppler run`).

## Next act, in order

1. **Redeploy**, then probe (`skills/mcp-local-test`); read `connector://apollo/notes` through
   `read_guidance` on the live service once.
2. **Re-read the six unconfirmed targets** on the surfaces each record names. Truveta's leadership
   page reading "interim" confirms a C-suite seat at a healthcare-data company.
3. **`so-what` over `ayble-health`**, and **`coverage` over the window**.
4. **Widen the two thin lanes** (`sales-engineering-solutions` one row, `ai` two).
5. **Run `company-discovery` on `enterprise_system: Databricks`.**
6. Phase 6's remaining item is generator-side (§10.3 the pack); Phase 7 (§10.5–10.10) is
   generator-side; Phase 8's §11.3 cold-agent trials are not built. Phase 5 stays punted.

## Open items, lower priority

1. Clario is closed and still in the pool, reported UNVERIFIABLE; archive by hand with cited evidence.
2. dmg-sift #750 and #751.
3. `search_plan.company_discovery.stage` is on the old vocabulary; ask before changing (rule 3).
4. Loxo as the pipeline store, through the bindings on the agent's side.
5. Three pool rows with an unsourced funding rung (Pivotal, Tebra, Trella); enrichment is 1 credit
   per company found.
6. Stale worktrees and merged branches in both repos.

## A pattern worth carrying

Word budgets cannot be estimated while drafting: every draft this session ran fifteen percent over
its target and the gate caught each one. Write, measure with the gate, cut, measure again. The
same applies to shell chains: a gate's exit code has to be tested explicitly, or a red step is
carried to GitHub with a green message on it.

## Environment

- Python **3.13** always (`uv run --python 3.13 --script …`); never bare `uv run` in `~/Dev/dmg-sift`.
- `tools/relock.py` hashes **committed** content — commit, then `--refresh <path>` with paths written out.
- `plan.py derive --force` re-derives a fresh plan; a lane judgment is written onto the lane by hand.
- Deploy: `env -u FLY_API_TOKEN fly deploy --build-arg GIT_SHA="$(git rev-parse HEAD)" --build-arg
  GIT_BRANCH=main --app sift-recruiting`, then `doppler run … ./skills/deployment-audit/scripts/served-sha.sh`.
- Do not reach for `/loop`, workflows or subagent fan-out here. The work is sequential.

## Read first

`CLAUDE.md` · `docs/decisions/2026-09-22-skill-provenance.md` · `connectors/apollo.notes.md` ·
`tools/check_skill_budgets.py` · `tools/check_vendor_names.py` ·
`~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md`
