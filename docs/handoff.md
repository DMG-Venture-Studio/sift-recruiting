# Handoff — sift-recruiting

**This file is overwritten every session.** One path, so there is never a question of which handoff
is current; `git log docs/handoff.md` has the previous ones. Standing order, 2026-09-16.

---

## 2026-09-16, late

**Phase 1 of the live-run plan is complete and both PRs are open**, awaiting review by
`dmg-sift-6a` and merge by their operators.

| repo | PR | branch | head |
|---|---|---|---|
| `dmg-sift` | **#752** | `liveness-that-can-say-no-and-churn-that-was-observed` | `4b83b41` |
| `sift-recruiting` | **#170** | `rendered-liveness-and-churn-fixes` | `dd414fe` |

**Two review Blocks from `dmg-sift-6a` are fixed** (both "the generated artifact is the
contract", the hardest class to see from inside the change):

1. **The rendered header described the deleted behaviour** — still promising "URL-fetch floor
   ... HTTP 200 -> OPEN". Inverting that paragraph to say the opposite of the code changed no
   test, because `compile()` reads no prose. Fixed as a **seam**: `LIVENESS_LADDER` in
   `verify.py` is the single home, interpolated into the generated docstring, with three tests
   pinning it. Verified by reintroducing the stale prose and watching all three go red.
2. **Recruiting vocabulary was shipping into every rendered repository** (recruiting 0→3,
   Workday 0→1, advert 0→2, requisition 0→1, role 0→4 against `main`) — worst of all in the
   runtime evidence string, which told operators of any corpus their record was "a posting page
   ... advertising a role". Every spliced string is now neutral; the measured narrative lives in
   the module docstring, which is not spliced. Counts back to `main`'s.

Plus a **404 blast-radius gate** its review asked for: the 404/410 branch now requires the
locator to appear in the endpoint. Measured first — **all 5 Workday detail routes carry the
locator in the URL; all 13 listing verifiers do not** — so it admits exactly the group the
original measurement covered, and one retired listing API can no longer archive every record
behind it in a single run. The `imported` field became `closed_on_capture_date`, named for the
test applied rather than a provenance dates cannot establish.

**Known, documented, and deliberately NOT ticketed — decide if it should be.** The same-day
collision: `verify_pool` stamps a closure with the run date, so a record captured and closed on
the same day is excluded from the churn sample as though it were met already ended — the run
excludes an ending it watched itself. The excluded population is the *fastest-moving* records,
which biases the median up and the cadence slower, and too slow misses endings while too fast only
costs requests. `dmg-sift-6a` rated this above both Blocks. Both limits and the bias direction are
now stated in `ChurnEstimate`'s docstring and the field is named for the test applied
(`closed_on_capture_date`), not for a provenance dates cannot establish — but the *behaviour* is
unchanged and there is no ticket. Fixing it needs the corpus to record provenance explicitly,
which is a schema question, not this PR's.

**Also filed by `dmg-sift-6a`, not ours to carry:** **#753** (the new standing order has no
stated boundary or check — read literally it condemns `verifier_liveness_check`; partly the
owner's, since whether it becomes an ADR is a decision-record question) and **#754** (a
bot-blocked verifier and a record with no verifier produce the identical UNVERIFIABLE sentence,
so an operator cannot tell which fix applies).

## Shared-checkout hazard — read before working in `~/Dev/dmg-sift`

**`dmg-sift-6a` works in the same checkout.** This session found HEAD **detached** after a
`git stash` from that session, with 399 lines of *their* uncommitted review output sitting in
`docs/` beside this session's source changes. Nothing was lost, but a habitual `git add -A`
would have swept their work into this branch's commit unnoticed.

Convention now agreed: **whoever is mid-edit owns the shared tree; the other verifies in a
worktree** (`git worktree add --detach <path> <commit>`). And in a shared tree, **never
`git add -A` or `git add .` — stage by path.** Also: commit before handing a branch over for
review, even work-in-progress, or the reviewer reads a tree that no longer exists.

**Merge #752 first**, so the rendered scripts in #170 match a commit that exists upstream. Redeploy
Fly afterwards — the served surface runs the pre-Phase-1 scripts until then.

**Clario is archived** (operator's call). Re-confirmed against the live board immediately before
the write: listing answered HTTP 200 with all 79 postings, locator absent, `searchText='R17462'`
returned total 0, tenant serving other roles normally. Recorded by hand because its detail route's
403 meant `verify.py` could only reach UNVERIFIABLE honestly. **Pool 16 → 15, archive 8 → 9**; every
remaining record settles OPEN through its own verifier, nothing unverifiable. Churn is now 5
observed / 4 imported, median 18.0, cadence 9.

**This repo now has a `CLAUDE.md`** — it had none, so a session working only here never loaded the
posture ruling. Read it first.

Green as of this session: 703 render tests, ruff clean, all ten `mcp/`+`tools/` suites,
`relock.py` exit 0, all ten rendered scripts match their render.

## The ruling that matters more than the code

**A rendered practice holds as little state as possible and is not responsible for egress.** It
owns I/O contracts, order of operations, direction through skills, and suggested tooling through
bindings — *"here is how YOU should structure things to support my matching engine"*. The agent
connecting over MCP does the fetching, exactly as it already does for Apollo.

Operator's call, 2026-09-16. Now recorded in `~/Dev/dmg-sift/CLAUDE.md` under **Standing orders**,
with this session's change as the worked example. **Read it before touching a rendered script.**

It killed a working feature mid-session: a per-host canary probe that detected job boards which
answer HTTP 200 for a URL that cannot exist. It was correct and independently reproduced, and it
was still wrong for this repo, because it bought its answer with egress and a per-run cache.

**Direction for the follow-up:** liveness egress belongs to the MCP-connected agent; the practice
should carry a **skill** giving the direction and the subject-matter expertise. The operator's note
is that this one probably belongs in **sourcing**, not in `recruiting-support`.

## What Phase 1 actually changed

**1.2 — liveness.** Two changes, both pure logic over responses already in hand:

- **`404` from a record's declared verifier now settles CLOSED.** It used to be discarded with
  403s and timeouts. Measured: on Workday's CXS detail route a live requisition id answers 200 and
  an invented one answers 404, on cvs, highmark, iqvia and rayzebio.
- **The floor stops fetching entirely.** `url_fetch_liveness_check` → `liveness_floor`, which
  settles nothing and states why. Only a record's declared verifier may assert a role is live.

**1.3 — churn.** `measured_churn` excludes closures whose `closure_date` equals their `retrieved`
date (imported, never watched closing), names the excluded ids, and applies `MIN_CHURN_SAMPLE` to
the observed count alone. Medians are `None` rather than `0.0` when nothing was observed.

**1.4 — dated addenda** to `archive/README.md` and the embedding bake-off field report. No
measured table was rewritten.

Live result, before → after:

```
clario--head-of-rd-ai-integrations   OPEN  →  UNVERIFIABLE
measured churn    8 closures, median 2.0 d  →  4 observed / 4 imported, median 18.0 d
verify cadence    1 day "large enough to     →  9 days, from the observed median
                  trust as a rate"
```

## Three corrections to the approved plan — do not re-derive these

1. **Finding 9 is wrong, and §1.2(b) as written would have made things worse.** It says the five
   Workday records' per-job verifier endpoints are a migration error that should become list
   endpoints. The per-job detail route is a *good* oracle (200 live / 404 gone); the failure was
   entirely that the 404 was discarded. Repointing at list endpoints costs **977 requests for CVS**
   (Workday caps page size at 20 — `limit: 100` returns HTTP 400 — and CVS has 19,524 postings) and
   any early stop is a false CLOSED. `dmg-sift-6a` re-measured and agrees.
2. **§1.3's predicted outcome no longer holds.** It expected the observed sample to fall below the
   trust threshold and the cadence to fall back to 30 days. With 9amHealth's closure it is 4
   observed against `MIN_CHURN_SAMPLE` 3, so the cadence is a *measured* 9 days. The AC (the 1-day
   claim is gone) holds either way.
3. **Finding 11 is confirmed and sharper than stated.** Simulated against the shipped
   `weighted_reciprocal_rank_fusion`, 400 trials per pool size: fused separation is zero-mean with
   sd 0.00074 at this pool's size, sign positive 42–52% of the time. The bake-off's −0.0004 is half
   a standard deviation from zero. Its "read the sign, not the size" is withdrawn by addendum; the
   decision it supported (lexical channel off) survives on the mechanism argument.

## The measurement worth keeping

**Asked what the eight archived closures serve at their own URLs today — every one confirmed closed
by its board's listing API — seven answer HTTP 200 and three serve the complete, unmodified
advert.** `abridge--head-of-data-science` still returns 66 KB titled "Head of Data Science @
Abridge". Not one of the eight carries closure wording anywhere on the page.

That is why `closure_evidence` has always cited a board's listing API and never a page fetch, and
it is the whole argument for the floor no longer fetching. A posting page is a static document that
outlives the role it advertises. Re-reading it harder does not help; nothing about those pages
changed when the roles closed.

## Open, in rough priority order

1. **Clario is genuinely closed and is still in the pool**, reported UNVERIFIABLE. Absent from its
   board's fully-paginated 79-posting listing; a search for `R17462-1` returns zero. Its CXS detail
   route returns **403 for that job specifically** — a known-live sibling on the same tenant returns
   200 with identical headers, so it is not anti-bot. The operator has not yet chosen between
   (a) adding `method`/`body` to the verifier shape so the tool settles it, (b) archiving it by hand
   with cited evidence, or (c) leaving it and filing the ticket.
   **Measured, if (a):** one POST with `searchText` set to the requisition id settles it in a single
   request, no pagination — Clario returns `total: 0`, and CVS finds its job among 19,524.
2. **dmg-sift #750 — `verify_pool` archives before it has finished judging.** Filed by
   `dmg-sift-6a`, two halves, and **the first half is a live defect today**: the loop writes to the
   archive mid-pass while `outcomes` is a local list, so a failure on record eleven of seventeen
   leaves three records already moved and produces no report at all — a partly mutated tree with no
   record of which parts, against the "no silent skips" rule. The second half is mine: the same
   shape forecloses any verdict that depends on more than one record, because by the time record
   five is judged records one to four are already archived. Verified independently in the code.
   One fix closes both — decide every record, then archive. AC-2 asks for a test that verifies one
   pool twice under two filename orderings and asserts the reports match; it passes vacuously today
   and starts holding the moment a cross-record verdict exists.
3. **dmg-sift #751 — `median_days_to_close` is `float | None`** and `suggested_cadence_days`
   multiplies it guarded only by `MIN_CHURN_SAMPLE` being 3 rather than by the type. Filed by
   `dmg-sift-6a`, framed around when it bites: someone lowers `MIN_CHURN_SAMPLE` to 0 to see what a
   young archive says with no floor, and a different function crashes for a reason nothing connects
   to the edit. Recommendation is the local guard, not splitting the type — the failure is a missing
   check. The optionality itself is correct: a `0.0` median reads as "closes same day", the exact
   false reading the observed/imported split removes.
4. **Phase 2, front of the queue: `company_stage`** — but see the groundwork below first; the
   migration alone does not produce a working dimension.
   Original framing: `rank` reports
   `stated_weights_ignored: ['company_stage']` — the operator has stated the preference and records
   still carry the OLD vocabulary (`growth` 15, `established` 18, `hypergrowth` 3, `turnaround` 1,
   null 4 across 41). Needs a funding stage per record, sourced or null: `hypergrowth`/`growth`
   become a real stage **only where a round is cited**, `established`/`turnaround` carry over.
   **Apollo is a proven source** — one enrich returned `latest_funding_stage`, full `funding_events`
   and `estimated_num_employees` for 1 credit, which also fills `company_size`.
   Then: `company_type`, `first_of_function`; declaring `seniority`/`industry`; §2.3 `pool_shape`
   (generator); retiring `sector`, which still marks satisfied on every row.

## Phase 2 groundwork, measured 2026-09-16 (read-only, no spend)

`tools/field_spread.py` over all 41 records, before declaring anything (rule 6):

```
company_type   3 distinct, 95% stated, modal share 54%
company_stage  4 distinct, 90% stated, modal share 49%
company_size   0 distinct,  0% stated  -> CANNOT SEPARATE, every row would mark cannot_check
first_of_function 0 distinct, 0% stated -> CANNOT SEPARATE
```

`company_stage` looks healthy **at today's vocabulary** and that is misleading. The migration keeps
a real stage only where a round is cited. Scanning all 41 records for round-shaped strings:

- **Only 7 of the 18 `growth`/`hypergrowth` records cite anything.** The other **11 become null**.
- Of those 7, three cite **series E/F** — beyond the operator's stated ceiling, which is
  "early stage through growth" = `pre_seed_seed, series_a, series_b_c`.
- Projected onto the 15-record pool: roughly **1 row satisfies**, ~7 `cannot_check`, ~7 miss.

**Two consequences the plan assumes rather than measures:**

1. Phase 4's AC — ≥70% of rows carrying a non-`cannot_check` mark on `company_stage`,
   `company_size` and `vertical` — **fails at about 53% without enrichment**. Apollo is
   load-bearing for this dimension existing at all, not an enhancement.
2. `pool_shape` (§2.3) would fire at ~7% satisfied against its 20% floor, correctly reporting
   "this pool holds the wrong kind of company for this candidate". Expect it; do not read it as a
   regression.

*Caveat on the count:* the scan matches round-shaped strings anywhere in the record, so `acquired
by` (rayzebio, medidata) is not a funding round, and a miss means the record **as captured** does
not say — not that no round exists. It is a floor on how many are citable.

**Sequencing note.** The `company_stage` migration rewrites records across `pool/`, `staged/` and
`archive/`. PR #170 already modifies `pool/` and `archive/`. **Start Phase 2 from a `main` that has
#170 merged**, or the conflict lands in exactly the data the round is about.

## Read these first, in this order

| What | Where |
|---|---|
| **The posture ruling** | `~/Dev/dmg-sift/CLAUDE.md`, Standing orders |
| **The approved plan** — phases, findings, acceptance criteria | `~/.claude/plans/sift-recruiting-live-run-fixes-2026-09-async-elephant.md` |
| The operator's directive the plan acts on | `field-reports/2026-09-16-live-run-directive.md` |
| Per-field migration reasoning (4 files) | `docs/decisions/2026-09-16-*.md` |

Corpus now: **16 pool / 17 staged / 8 archive**. Judgment ledger: **3 rows** (needs 30).

## Rules earlier rounds learned the hard way — still in force

1. **Contract vocabulary + records + profile must land in ONE commit.** Once a vocabulary is
   declared, `match.py validate` **refuses** (not warns) any record holding a retired value.
2. **New top-level record keys must be added to `mcp/state_contract.json`'s pool block in the same
   change**, and to `jd-input-contract.md`; `check_targets.py` enforces it.
3. **Never narrow a query-side value set by inference.** The repair is asking the person.
4. **Breadth is free on the sourcing side, expensive on the marking side.** `titles` drive sweeps —
   more is better. `preferences` drive marks — more destroys discrimination.
5. **`relock.py` hashes committed content**, so it cannot see an edit until you commit. It
   deliberately does **not** hash `skills/recruiting-support/scripts/` — those are under render
   parity instead, never both.
6. Use `tools/field_spread.py` **before** declaring a dimension.

## Environment gotchas

- **Python 3.14 breaks everything here** (`onnxruntime` has no 3.14 wheel). Always
  `uv run --python 3.13 --script …`.
- **`dmg-sift` has no buildable venv on this Intel Mac.** Do **not** run bare `uv run` there — it
  destroys the venv. Use:
  ```
  uvx --python 3.13 --with-editable . --with pytest --with jsonschema \
      --with psycopg --with pgvector --with qdrant-client pytest tests/render/ -q
  ```
- Re-render: `SIFT_GENERATOR=/Users/fili/Dev/dmg-sift uv run --python 3.13 --no-project
  --with-editable /Users/fili/Dev/dmg-sift python tools/render_scripts.py [--write]`
- **`sift doctor`'s generator-version row cannot fail** (#739). A green row is not agreement.
- `flyctl` **is** authenticated. The bearer token is not readable; `/health` is the operator's.
  **The deployed Fly app still runs the pre-Phase-1 scripts** — redeploy after the PRs land.
- The `sift-recruiting-live` MCP server failed to connect this session (HTTP 401, bearer token).

## Coordination

**`dmg-sift-6a`** owns the generator repo (`SendMessage`; check `ListAgents` first). It reviewed
`23611aa` in detail, independently reproduced the canary finding on a Greenhouse posting, and
confirmed finding 9 is wrong. It then verified the posture ruling in `dmg-sift`'s CLAUDE.md rather
than taking this session's word for it — correctly; a peer's report of a ruling is not the ruling.
It filed **#736–#751** across this run. It does **not** merge — its operator does.

**One correction worth not re-litigating.** It argued the deleted canary would have misclassified
Lever, on the reasoning that a Lever page "presumably also outlives its role". Measured and wrong:
the archive's one Lever closure returns HTTP 404 at 297,266 bytes, byte-identical to a fabricated
id's 404 on the same tenant and on another tenant it checked separately. Lever takes pages down, so
the canary classified all four boards correctly. Withdrawn by agreement. The deletion's
justification is the posture ruling standing alone; the eight-closure measurement is why deleting
it cost almost nothing — and the cost is real, if immaterial: on Lever the floor demonstrably
worked, and both Lever records carry verifiers that settle them anyway.

## Things I got wrong this session

- Built the canary before establishing whether this repo should own egress at all. The measurement
  that justified it (boards answer 200 for anything) was right; the conclusion (therefore probe the
  boards) skipped the prior question. Ask what a repo is *for* before making it cleverer.
- Wrote an addendum to `archive/README.md` claiming a 1-day cadence was still being produced, then
  had to extend it in the next commit once the URL measurement landed. One addendum would have done
  if I had gathered the evidence before writing.

Do **not** reach for `/loop`, workflows, or subagent fan-out. This work is sequential and the
expensive mistakes have all come from acting before measuring.
