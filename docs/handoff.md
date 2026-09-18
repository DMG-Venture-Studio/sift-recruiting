# Handoff — sift-recruiting

**This file is overwritten every session.** One path, so there is never a question of which handoff
is current; `git log docs/handoff.md` has the previous ones. Standing order, 2026-09-16.

---

## 2026-09-17, end of session — READ THIS FIRST

**Phase 3 is built, merged and deployed (#181), the notes are shrunk (#183). Phases 1–3 are done; nothing is open.**

**Standing preference, 2026-09-17: keep repo prose short** — notes, docstrings and skill steps in one to three sentences; history lives in the cited report, not inline. In memory as well as here.

| repo | main | state |
|---|---|---|
| `sift-recruiting` | `8c00254` — **deployed to Fly** 2026-09-17, machine version 26; served-SHA check handed to `dmg-sift-6a` | contract **5.1.0**; #183 shrank the notes (bindings.json one sentence per slot, the resolution step five lines) |
| `dmg-sift` | `029156b` | untouched tonight; parity 4/4 |

**Standing order, 2026-09-17: merge on green, both repos, without asking.** `dmg-sift-6a` merges in
the generator under its own operator's approval.

### Phase 3 — bindings resolve by capability (#181)

`resolve_bindings(tools)` is served: pure compute over the tool list the caller passes, matching
by the tool's own parameter names first, then a name hint, then description words, never guessing
between two fits. `bindings.capabilities.json` declares, per slot, what each step needs
(`org.enrich_by_domain`, `person.search_by_title_at_domain`, `person.reveal_contact`, …) with
`spends`/`gated`; `bindings.json` keeps its generator-valid shape and its cost per slot. The
directive's proof passes: the attached Apollo connector's real names (schemas read this session)
and Tower's registered names both resolve `record-enrichment` and `counterparty-source`, all eight
at the schema rung; a host with neither gets every capability named as unresolved. Every sourcing
and enrichment document opens with: resolve, show the operator the table, confirm before any row
that spends, estimated cost before and actual after.

**Built practice-first** (operator: practice-scoped choices stay here). Promoting the resolver
and the capability ids into the generator is a follow-up with a working reference, not a
prerequisite. §9a's notes are shrunk too (#183).

**Next: run the sourcing the ranking has been asking for.** With bindings resolving against the
attached connector, `hiring-triggers` and `company-discovery` can run for venture-backed
companies in the candidate's segment — the first output a headhunter would call a result. Open
a Cowork session with the Apollo connector attached, call `resolve_bindings` with its tool list,
put the table in front of the operator, and spend only on confirmation. Then Phase 5's two small
defaults, then Phases 6–8 (the rewrite, ~3× the directive's estimate).

### Earlier tonight — Decision 1: the judgment ledger is retired (#177)

The operator's reasoning, in his words: a thumbs-up/thumbs-down loop over pass/fail "tightens a
candidate's search over time, over-indexing on mathematical nuance rather than the human nuance of
why someone would pick a role", and "compounds into fewer results / diminishing returns from a
headhunter's perspective". Simple over stateful; more choices over fewer; widen over narrow.
**A rank is inferred from the candidate's stated facets and never learns from what happened to
earlier rows.** Categorical exclusion is stated once at elicitation; the pool-shape verdict is the
widening signal; nothing narrows on history. Where a pair stands (floated, passed, placed) is a
CRM's job — **Loxo is the purpose-fit tool and unexplored** — or the agent's own notes, and this
practice never reads it back.

What went: `make_judgment`, `gaps_report`, the ranking trace and `/data/rankings`, `trace_id` on
ranking replies, `pool_stats(judgments_jsonl)`, the `judgments` block in the state contract, six
rendered scripts (`record`, `float`, `track`, `board`, `gaps`, `train`) dropped from **this
practice's render list** — the generator is untouched and still renders them; which renders a
practice keeps is the practice's call (operator: "it's not a shared surface") — `judgments.jsonl`,
the stateful-board demo, and every document that told a reader to record a judgment. Contract
4.1.0 → **5.0.0** (two tools, a field and an argument gone). ~7,100 lines removed. Parity is 4/4.

What this changes in the plan: **Phase 5's 30-row gate is gone**; ranking changes are argued from
mechanism and measured by whether the marks are true. **Phase 4.2's last step ("record every
judgment the same day") is gone.** so-what's reveal-cost accounting now lands in the run report,
which is the proof; Apollo's own credit usage is the second copy.

**The bridge not crossed yet, by agreement:** the corpus itself (pool, profiles, targets, sourcing
rows) still lives in this repository. It is `expected_from_agent` by the state contract's own
name, and the served side already takes it by value; moving the canonical copy out is a two-party
migration discipline (contract vocab changes become version handshakes; validation moves to the
boundary) that is not worth doing until a real store exists. When Loxo (or another store) can
produce contract-shaped records, drop the directories and this repo becomes contracts, skills,
scripts and bindings only. Until then, treat the directories as the agent's store that happens to
be git.

### Decision 2 — corporate is the miss, not the rung (#178)

Operator: *"Don't over index on stage. Corporate vs startup is a miss, startups vary intensity and
excitement at any stage."* `company_stage` is now an **exclusion of `established`** (the one value
meaning not on the venture ladder: public, PE-controlled, subsidiary, nonprofit); the contract kind
flipped `membership → exclusion` in the same commit (rule 1 — the contract kind decides the rule;
the first measurement had the marks inverted for exactly that reason).

```
company_stage   before: satisfied 2 · missed 10 · cannot_check 3   → verdict FIRED (2 of 15)
                after:  satisfied 5 · missed 7  · cannot_check 3   → no verdict (33%)
```

The "wrong shape" verdict from earlier tonight was an artefact of the three-rung reading. Tebra and
Trella stay `cannot_check` (venture-backed by ownership, rung unsourced); the decision file names
the two fixes — source a named round, or move the preference to `company_type` — and leaves the
call to the operator. `docs/decisions/2026-09-17-company-stage-corporate-is-the-miss.md`.

**Note for the next deploy:** `contract.json` ships inside the image, so a contract change IS a
redeploy (profiles are not; they arrive by value). #178's PR body said otherwise; the second
deploy tonight corrected it.

### Where the served surface stands, seven dimensions, 15 rows

`stated_weights_ignored: []`, no pool-shape verdict, no row satisfies everything and none misses
nothing — the normal case. Sourcing more is still the right next act, now for the plain reason
that fifteen is few, not because a verdict says the pool is the wrong shape.

**Next: Phase 3 — bindings resolve by capability (§9).** Retiring the ledger did not touch it.
Then run the sourcing (hiring-triggers, company-discovery) for venture-backed companies in the
candidate's segment — the first output a headhunter would call a result.

### Earlier tonight — Phase 2's PRs (all merged 2026-09-17)

**sift-recruiting #173 — `first_of_function`, the §5 answers, healthverity's key.**
- The field read from all 41 records' own text, no spend: **6 true, 35 null, 0 false.** Adonis,
  Tebra, Planned Parenthood (pool); Kipu, SCA Health (staged); Abridge (archive), each with the
  sentence in `evidence`. No `false` because *an existing team is not an existing leader* and *the
  capture's own inference is not a source* — both null. `docs/decisions/2026-09-17-first-of-function.md`.
- Declared `equality`/`want` against the profile's `first_of_function: true` ("Build, then run",
  stated 2026-09-16). Pool: **satisfied 3 · cannot_check 12 · missed 0**; `stated_weights_ignored: []`.
- The directive's §5 table into the profile: equity appetite, operate-vs-govern, founder ambitions,
  push/pull, the stale category note replaced. `category` unchanged (`functional_leader` is the
  operator's call). `elicited` → 2026-09-16, which made `search-init` re-derive `search_plan` on its
  own staleness rule: **19 titles where the plan had 11**, lane narratives on the 2026-09-16 wording.
- `staged/healthverity--svp-product`: `remote_states` → `remote_from_states` (finding 7, bug 1).

**dmg-sift #760 — a query-relative override's query side may state several values.** Finding 7,
bug 2: `effective_record_value` normalised the query side as a scalar, so a list stringified and the
override silently never fired. Both sides through `_as_set`, fire on overlap; one test. Reviewed on
the branch by `dmg-sift-6a` (five cases incl. the untested "query states none"), no blocks.

**dmg-sift #761 — `pool_shape` (#749).** The rendered ranking now carries `pool_shape` (every
dimension's marks counted across the pool), `pool_shape_thresholds` (the contract's block or null)
and `pool_shape_verdict` (one clause per dimension whose satisfied share is below the floor or above
the ceiling, or null). Thresholds live in the consumer's `contract.json` as a top-level
`{"pool_shape": {"floor": 0.2, "ceiling": 0.9}}`, read by `read_pool_shape` the way `fields` is;
present-and-wrong is refused by name. Text mode prints the verdict before any row. **It switches
nothing.** Twelve tests.

**Measured on this pool, 2026-09-17, floor 0.2 / ceiling 0.9** (rendered from the branch, run here,
script restored — nothing committed):

```
pool shape: company_stage (want): 2 of 15 satisfy it (3 state no value) — below the 20% floor,
            so this pool is the wrong shape for that preference and the order below cannot show
            what is not in it
first_of_function  3 of 15 — exactly the floor, does not fire ("fewer than")
seniority          wanted null — exempt (no preference, no claim about the pool's shape)
```

### Three design calls in #761 that differ from the directive's §3 — do not re-derive

1. **Per dimension, symmetric, no must/want asymmetry.** The directive's rule ("any must below 20%,
   or any two wants") needs the generator to know a domain's weight words, which it does not and
   should not. Every dimension is judged alone at both ends and the clause names its weight; the
   reader weighs it. More sentences, never fewer, and each switches nothing.
2. **A dimension the query states no value for is exempt.** `seniority` with a null band would
   otherwise fire "0 of 15" at the floor — a claim about the pool that is really a fact about an
   unstated preference.
3. **Record-side nulls count against the share and are named.** "3 of 15 (12 state no value)" and
   "3 of 15, 12 miss" call for different next moves — enrich vs. re-source — so the clause says which.
4. **A floor clause names its cause** (review note from `dmg-sift-6a`, applied): when the shortfall
   is mostly records that missed, "this pool is the wrong shape for that preference"; when it is
   mostly records that state no value, "the shortfall is mostly records that state no value, so the
   order below cannot show what the records do not carry". Same threshold, same firing; the sentence
   and the count now agree about what went wrong.

`dmg-sift-6a` reviewed #761 on the branch at its boundaries: **no blocks.** One gap it will note on
#749 when it closes, not a ticket: the ticket asked for a second, query-free measure (modal share —
how much of the corpus sits on a field's most common value, computable when the contract is
written). Not built; the two ends catch most of what it would, and what they lose is the *cause* of
a uniform field. Worth building the day a practice needs it, not before.

`dmg-sift-6a`'s note that an exclusion over a wide vocabulary satisfies most rows by construction is
covered by the ceiling end, which applies to every kind; no kind-specific rule.

### Decisions made here, small but binding

- **`contract.json` `version` stays 4.1.0.** The last three dimension changes (#171, #172, the
  seniority commit) did not bump it either; the directive's "bump major" was never followed. If it
  should be, do it once for all four, not piecemeal.
- **No `false` on `first_of_function` today.** Write it only where a record's text states a
  successor or backfill seat. None does.
- **The evidence quote is the record's mandate/context, not the posting verbatim**, and the note
  says so. Replacing it with the posting's own sentence is the honest upgrade where a posting can
  still be read.

## Still open, carried forward (priority order)

1. **Clario is genuinely closed and still in the pool**, reported UNVERIFIABLE (CXS detail 403 for
   that job only). Operator's choice unchanged: (a) `method`/`body` on the verifier shape,
   (b) archive by hand with cited evidence, (c) leave and file. Measured: one POST with
   `searchText` set to the requisition id settles it.
2. **dmg-sift #750** (`verify_pool` archives mid-pass — live defect) and **#751**
   (`median_days_to_close` guard). Filed by `dmg-sift-6a`, unchanged.
3. **`search_plan.company_discovery.stage` still uses the old vocabulary** (`growth`, `hypergrowth`,
   `established`, `turnaround`) because `contract.json`'s `query_fields.search_plan.shape` still
   declares it. The re-derived plan carries it. One contract edit plus a re-derive; not done here
   because it is a query-side vocabulary and rule 3 says ask, not infer, what the candidate's stage
   appetite means for *discovery*.
4. **`category`: whether `functional_leader` stays** — the operator's one-line call (directive §5).
5. **Loxo, unexplored.** The purpose-fit home for pipeline state, and (later) possibly for the
   corpus itself. Plugs in through Phase 3's bindings on the agent's side; this practice would
   write nothing to it and read nothing from it.
6. **Stale worktrees in the shared `~/Dev/dmg-sift` checkout** from the previous session's
   scratchpad (`exclusion-wt`, `post2`, `pre2`, `scoping-wt` — all merged or superseded). This
   session's own three were removed after their PRs merged. `git worktree list` shows the rest;
   `git worktree remove <path>` each. Never `git add -A` in the shared tree. Five merged local
   branches also linger in this repo (`git branch --list`); `git branch -d` them at leisure.

## The rule this session confirmed

**A generator PR's suite is the whole suite** — `uvx --python 3.13 --with-editable . --with pytest
--with jsonschema --with psycopg --with pgvector --with qdrant-client pytest tests/ -q` — which runs
on this machine since #755: **4,104 passed, 293 skipped** on #760; **4,119 passed** on #761. Not
the subset that looks relevant. The shape records (#758) were the lesson; #760 and #761 change no contract shape, so the
records are untouched, and that claim was checked by running `tests/config` and `tests/mcp`, not by
reasoning.

## Environment gotchas (unchanged, still true)

- **Python 3.14 breaks everything here.** Always `uv run --python 3.13 --script …`.
- **Never bare `uv run` in `~/Dev/dmg-sift`.** Work in a worktree off `origin/main` under the
  scratchpad; use the `uvx … --with-editable .` form above.
- `tools/relock.py` hashes **committed** content; `--refresh <path>` re-stamps only what you re-read.
- `plan.py derive` re-derives only when the profile's `elicited` date is newer than the plan's
  `written`; `--force` otherwise. Never hand-edit `search_plan`.
- Fly: `fly deploy --build-arg GIT_SHA=$(git rev-parse HEAD) --build-arg GIT_BRANCH=main`; the
  served-SHA check needs the bearer token, which `dmg-sift-6a` holds via Doppler and is authorised
  to use. The `sift-recruiting-live` MCP server failed to connect this session (HTTP 401) — the
  configured bearer is stale; not fixed here.

## Coordination

`dmg-sift-6a` owns the generator repo. It reviews, and **it merges there under its own operator's
approval to coordinate merges** — it merged #760 and #761 itself after reviewing them (a
correction to an earlier line here that said it does not merge). It has not been given the
merge-on-green order and will not act on a report of it; that is correct, and nothing needs it
to. It reviewed #760 on the branch,
withdrew its parity note (my `1aa2f9d` already carried #759), ran the served-SHA check (MATCH), and
cleared #749 for this session. Its own open work is #746 (script headers name a version; touches
`splice.py` in a different region from #761 — shallow conflict at worst) and #742. It said it would
announce before picking #746 up.

## Read these first, in this order

| What | Where |
|---|---|
| The posture ruling | `~/Dev/dmg-sift/CLAUDE.md`, Standing orders |
| The approved plan — phases, findings, acceptance criteria | `~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md` |
| The operator's directive | `field-reports/2026-09-16-live-run-directive.md` |
| Per-field reasoning (5 files now) | `docs/decisions/2026-09-1*.md` |

Corpus: **15 pool / 17 staged / 9 archive**. No judgment ledger (retired 2026-09-17).

Do **not** reach for `/loop`, workflows, or subagent fan-out. This work is sequential and the
expensive mistakes have all come from acting before measuring.
