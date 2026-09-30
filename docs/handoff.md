# Handoff — sift-recruiting

**This file is overwritten every session.** One path; `git log docs/handoff.md` has the previous
ones. Written 2026-09-30, end of session (a throughput session over the 2026-09-22 state).

## State

| | |
|---|---|
| `sift-recruiting` | `e8713bd` on `main`, tree clean; one worktree (`sift-recruiting-main`) plus the original checkout, detached at main |
| `dmg-sift` | `029156b`, render parity **4/4** (untouched this session) |
| served | contract **5.2.0**, deployed 2026-09-22 at `17a19eb`. **Not redeployed since #205**, which changed served text (`resolve_bindings`' description, one `INSTRUCTIONS` line) and three served skills — redeploy on the operator's login is the first act |
| corpus | **0 pool · 0 staged · 9 archive · 27 targets** · 61 sourcing rows. Pools are per candidate since #207: `matt-fili`'s search (17 + 17) cleared by the operator 2026-09-30, recoverable from `f40c30b`; `charan-mann` never searched |

2026-09-30, two PRs: **#204 lane throughput** — the 30–45 minute runs were lane sessions, ~88%
serial model round-trips, no parallel tool call in ~3,000 turns; batching rule, `tools/gate.sh`,
a PostToolUse hook running `check_targets` on target writes, `caffeinate -i` on launch lines
(`docs/decisions/2026-09-30-lane-throughput.md`). **#205 capture declarations** — Workday
declared (boards 1.1.0), Form D asked per industry group (EDGAR 1.1.0; complete lists, not a
sample), `board_hunt` on targets, `resolve_bindings` once per session
(`docs/decisions/2026-09-30-capture-declarations.md`). **The fetches are now one call each** from
the operator-side skill `~/.claude/skills/sift-capture` (hunt, boards with diff and body match,
formd, wires) — outside this repo, which still reaches no host.

**#207 a pool is one candidate's dated search** (operator's ruling): roles in `pool/<candidate>/`,
`pool/<candidate>.search.json` beside it; `pool_stats(searches=...)` leads with SEARCH FIRST on a
missing, null or >14-day search; `check_pool_layout` enforces it. A cold-agent trial asked for
charan-mann's matches: before, it ranked matt-fili's 17 roles; after, it refused and pointed at
elicitation → search-init → the three motions. The two targets whose `pool_id` named a cleared
record (Verana, Arcadia) are nulled with an evidence note.

The 2026-09-22 session merged #193–#203; its detail is in `git log docs/handoff.md`.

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
  vendor name in skill prose, identifiers included; the allowed forms are the declaration path,
  the note address, egress hosts, one cited report filename and the retired `mount_apollo()`.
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
- **`buyers[].counterparty_id` replaces `apollo_id`**, and skill prose names capabilities, never
  tool names (`docs/decisions/2026-09-22-counterparty-id-and-capability-names.md`); no target on
  file carried the field, so no record moved.
- **`functional_leader` stays beside `executive`** (operator's ruling 2026-09-22, reason on the
  profile note). **The plugin split is declined** (`docs/decisions/2026-09-22-no-plugin-split.md`).
- **`skills-lock.json` records its regime**: hand-written artifacts under the lock, rendered ones
  under render parity, never both (`docs/decisions/2026-09-22-skill-provenance.md`).
- **Velocity Clinical Research is confirmed** (its own leadership page, Starzyk's bio); Truveta,
  AVAVA, FIZE, ImpriMed and Veridian are still `confirmed_by: null` after a re-read (no Form D for
  the three raises through 2026-09-22; re-check after 2026-10-03).
- **The ayble-health card is written** (`field-reports/2026-09-22-so-what-ayble-health.md`): a Head
  of Data Science is already in seat, no technology executive is in the index, and his own
  "health system" exclusion may cover a virtual clinic — **one question for the candidate before
  anything is sent**. 0 credits, nothing revealed or sent.
- **Coverage**: posted demand is SOURCE_EXHAUSTED on both boards swept; the wires are healthy and
  drop-heavy (a capture-quality flag, not thickness).
- **The Databricks key ran**: eight discovery targets (Abacus Insights, Verana Health, Premier,
  Vizient, Ensemble Health Partners, Accolade, SCAN, Health Samurai), two with boards; the vendor's
  own directory pages are client-rendered, so web search over its customer-story pages was the
  surface. **Verana's Senior Director, Data Development is in the pool**; Abacus's two postings are
  senior IC seats and were not pooled, judgment on the target.
- **Re-measured across 17**: not one row satisfies every stated dimension; the #1 row misses three;
  no row misses nothing; the closest are ranks 5, 6 and 13, each missing one (rank 5 is Verana).
  `CLAUDE.md`'s pool line carries these numbers.
- Unchanged: no judgment ledger; the corpus stays here; seven dimensions.

## Blocked on the operator

1. **One question for the candidate**, before the ayble-health draft goes anywhere: is a virtual
   GI clinic "a health system" to him? His exclusion was recorded from those words; as recorded the
   vertical would read *missed*. The same question decides whether Verana (sells real-world data to
   life sciences) is inside his industry exclusion.
2. Nothing else. Sending the ayble-health draft is the operator's act under the outreach floors.

## Next act, in order

0. **A new search for `matt-fili`** into `pool/matt-fili/` — the pool is empty by ruling, so every
   act below that reads the pool starts here; `charan-mann` needs elicitation before any search.
1. **`so-what` over `verana-health` × `matt-fili`** on the `posting` branch: a live req, re-read
   today, comp stated ($209,534–$261,918, below his soft floor), a credential gate he may or may
   not clear (`requirements`, graduate degree). Contact pass at veranahealth.com, 0 credits.
2. **Board hunts for the six Databricks targets with none** — half found: Premier
   (`premierinc.wd1…/External_Professional`), Ensemble (`ensemblehp.wd5…/EnsembleHealthPartnersCareers`)
   and SCAN (`scanhealthplan.wd108…/scancareers`) are on Workday, now declared. Run
   `sift-capture boards --terms databricks` over them, write `board` + `postings_seen` + `board_hunt`;
   `sift-capture hunt` the other three (Vizient, Accolade, Health Samurai) and record what it finds.
3. **Re-read the five unconfirmed targets** after 2026-10-03 (Form D window) and Truveta's
   leadership page any time.
4. **Widen the two thin lanes** (`sales-engineering-solutions` one row, `ai` two): the Databricks
   run found data seats; a `segment` run on the sales-engineering titles or a re-ask of those titles
   is the move.
5. Phase 6's remaining item is generator-side (§10.3 the pack); Phase 7 (§10.5–10.10) is
   generator-side; Phase 8's §11.3 cold-agent trials are not built. Phase 5 stays punted.

## Open items, lower priority

1. Clario is closed and still in the pool, reported UNVERIFIABLE; archive by hand with cited evidence.
2. dmg-sift #750 and #751.
3. `search_plan.company_discovery.stage` is on the old vocabulary; ask before changing (rule 3).
4. Loxo as the pipeline store, through the bindings on the agent's side.
5. Three pool rows with an unsourced funding rung (Pivotal, Tebra, Trella); enrichment is 1 credit
   per company found.
6. Merged branches on origin in both repos (worktrees cleared 2026-09-30).

## A pattern worth carrying

Discovery's best surface was not the vendor's directory but web search over its story pages,
because the directory renders client-side; when a surface returns "Loading…", search the pages
the directory would have listed and read each one directly. Word budgets cannot be estimated while drafting: every draft this session ran fifteen percent over
its target and the gate caught each one. Write, measure with the gate, cut, measure again. The
same applies to shell chains: a gate's exit code has to be tested explicitly, or a red step is
carried to GitHub with a green message on it.

## Environment

- Python **3.13** always (`uv run --python 3.13 --script …`); never bare `uv run` in `~/Dev/dmg-sift`.
- `tools/relock.py` hashes **committed** content — commit, then `--refresh <path>` with paths written out.
- `plan.py derive --force` re-derives a fresh plan; a lane judgment is written onto the lane by hand.
- Deploy: `env -u FLY_API_TOKEN fly deploy --build-arg GIT_SHA="$(git rev-parse HEAD)" --build-arg
  GIT_BRANCH=main --app sift-recruiting`, then `doppler run … ./skills/deployment-audit/scripts/served-sha.sh`.
- Do not reach for `/loop`, workflows or subagent fan-out here. The work is sequential — one agent;
  independent reads still go out in one message (`CLAUDE.md`, Working posture).
- Gate: `tools/gate.sh` once before a PR. Fetches: `~/.claude/skills/sift-capture` with `SIFT_UA` set.

## Read first

`CLAUDE.md` · `docs/decisions/2026-09-22-skill-provenance.md` · `connectors/apollo.notes.md` ·
`tools/check_skill_budgets.py` · `tools/check_vendor_names.py` ·
`docs/decisions/2026-09-22-counterparty-id-and-capability-names.md` ·
`field-reports/2026-09-22-so-what-ayble-health.md` · `field-reports/2026-09-22-company-discovery-databricks-run.md` ·
`~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md`
