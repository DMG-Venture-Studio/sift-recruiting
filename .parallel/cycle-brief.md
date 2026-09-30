# Cycle brief — sift-recruiting

# CYCLE 8 — 2026-09-07 — recruiting v2, waves 3 to 5: pure focus (the owner's direction, 2026-09-07)

Direction: "pure focus on waves 3–5 for that full v2 as a fast follow to whatever this cycle was."
The whole path is umbrella #13 (this repository), cut from the owner-approved spec
(`docs/field-reports/2026-09-03-recruiting-v2-spec.md` in dmg-sift — §11 acceptance, §12 cut, §9
rulings). This cycle runs everything #13's graph says is ready: wave 3 here, the factory half of
wave 5 and the wave-1 remainder in dmg-sift (their own brief section there).

## Zoom-out (≤40 lines)

**What done looks like (this cycle).** The practice can capture: EDGAR filings and the two press
wires become events; Apollo is composed under this repository's namespace with four tagged
surfaces and its cost model, tested against the paid key with the credit balance before and after;
`bindings.json` resolves the four Apollo surfaces the wave-4 skills will call. In dmg-sift, the
served side gains composed lifespans, the scope-and-provenance middleware, a skills provider, and
the four target/coverage/plan tools; `verify.py` reads `decays` and `validate_record` accepts a
profile. Wave 4 (the seven skills) then has everything it reads.

**What is in flight.** Nothing here. In dmg-sift, cycle 7's last two sessions (the example-honesty
lane and the #577 grill) finish independently; nothing in this cycle writes their files.

**How the lanes were cut.** `epic_sequence.py` over #14–#27: `epic-sequenced: #13 — ready: #14 #15
#16 #25 #26`. The four wave-3 tickets all write `bindings.json` and three write `mcp/server.py`, and
the spec's §12 says "one PR; test against the live key" — one cluster lane. #25 (declarations)
reads as ready only because its blockers are in the other repository; it waits on dmg-sift
#595–#597. #26 (deploy stamp) writes `mcp/server.py` too — bench, spun the moment the cluster lands.

**Critical path.** The connectors cluster: it is the only lane whose evidence is a live paid
account, and the one design fork in the wave (the RSS shape) is on its nod. Judgment tier, chair
model, theseus re-pass before merge. No separate grill this cycle; #577's grill (dmg-sift, still
running) rules the served-side feedback loop and does not touch this repository's path.

**Restraint.** No live blind trial this cycle, by the owner's direction; the served surface this
practice exposes changes in wave 5, and the trial that audits it is cycle 9's. Nothing from
dmg-sift's cycle-7 bench (#582 #584 #585 #580, grill #575) is spun.

**Repository facts a lane needs.** No `CLAUDE.md` here; the working agreement is dmg-sift's
(`~/Documents/fili/sift/CLAUDE.md`) — the same standing orders apply, read it once. Tests: this
repository's own `uv run pytest -q` if a `tests/` directory exists at the time, else the
generator's suite is not this repository's gate — the gate here is `python3 tools/relock.py` clean
and the live-key evidence in the PR. The service is live on Fly (`sift-recruiting.fly.dev`, bearer
gate); nothing in this cycle deploys.

## Critical path — Lane 1 — cluster connectors ×4 — #14 #15 #16 #17   [judgment → model: chair]  [review: full (canon-conformance + architecture-reviewer before the PR; theseus re-pass before merge) + design nod]

Shape litmus, one line: "the practice can capture from EDGAR, the press wires and Apollo through
one composition, each surface tagged with the capability it serves and the cost it carries — and
the spec's one correction is honoured: Apollo enriches a named company, it never detects a raise."
One worktree (`worktrees.sh spin-cluster connectors 14 15 16 17` from this checkout → branch
`cluster/connectors`), one PR; done-means per ticket — land what lands, record a straggler
honestly.

### Read exactly (no exploration beyond this)
- `mcp/server.py:47-91` — the FastMCP construction: `SkillsDirectoryProvider(roots=ROOT / "skills")`
  is already mounted by hand (`:91`); `:582-620` — `list_board_openings` and
  `check_posting_still_open`, the two tools already tagged `capability:record-source` /
  `capability:record-verifier` with `READ_ONLY_EXTERNAL` annotations: the precedent for every
  externally-reaching tool this lane adds; `:629-700` — the bearer gate, untouched.
- `bindings.json` — three slots (`counterparty-source`, `outreach-channel`, `record-source`), each
  `{tools, notes, cost}`; the rows this lane adds follow that shape.
- `skills/hiring-triggers/references/source-rules.md` — thirteen kinds, each naming its entity and
  its confirmation move; the feed → kind map for #15 and the Form D / 8-K 5.02 → kind map for #14
  come from here, never from the lane's head.
- `skills/recruiting-service/references/tool-contract.md` — the served contract the four surfaces
  extend; `contract.json`.
- `tools/relock.py:28-45` — the per-skill staleness windows (re-stamp after).
- The generator, read-only: `connectors.py` line 274 under the generator's `sift/mcp/` (`compose_connectors`
  — OpenAPI and `mcp_proxy` composed under a namespace with `capability:` tags: the machinery this
  lane declares against, never re-implements) and `capabilities.py` under the generator's `sift/` package
  (the closed vocabulary of six — no new capability, spec §9).
- The spec, read-only: the v2 spec in the generator repository (its field-reports folder, dated 2026-09-03)
  §5.1 (`:365-385`, the capture table), §6 (`:414-445`, Apollo precisely), and the verify-first
  report beside it (`2026-09-03-recruiting-v2-verify-first.md:18-29`, the funding-filter
  correction).

### Plan
1. #14 EDGAR: a minimal OpenAPI document (a new `edgar.openapi.json` under a new `connectors/` directory) over
   `efts.sec.gov` full-text search with the two queries the source rules use (Form D; 8-K Item
   5.02), the SEC's `User-Agent` from a declared variable, ~10 req/s stated; composed through
   `compose_connectors` under this repository's namespace, tagged `capability:record-source`; each
   hit an event `{source, kind, text, url, date}`.
2. #15 press: decide the shape in the nod — the recommendation is one small fetch tool in
   `mcp/server.py` over a declared feed list (GlobeNewswire subjects 17, 27, 86, 11, 29; PR
   Newswire VC, M&A, Financing, Personnel), because parsing RSS by hand is the kind of task a model
   gets plausibly wrong (the owner's rule for when a script earns its place). Items → events; the
   same item in two feeds → one event with both sources; an unreachable feed refuses by name and
   the rest still read.
3. #16 Apollo: `mcp_proxy` to `https://mcp.apollo.io/mcp` under this repository's namespace, with
   transforms exposing exactly four tagged surfaces — `record-source` (people-search with
   technology, headcount, job-title, domain filters; **no funding filters**), `record-enrichment`
   (organizations/enrich), `counterparty-source` (people-search by title at a domain, 0 credits),
   `outreach-channel` (sequences create/update, add contacts; one-off email declared, opt-in,
   disabled with §9's reason). Every transform carries `cost.kind` (`free` / `per_call` /
   `reveal`). A request for a funding-date filter refuses naming the correction.
4. #17 bindings: four rows in the three slots with the fields the pack ladder reads (slot, the
   proxied tool name, `cost`, `intent`); `relock.py` re-stamped.
5. Live-key evidence in the PR body: one people-search at 0 credits (balance before and after),
   one enrichment with its cost, one EDGAR Form D and one 8-K 5.02, one Financing Agreements
   item — all real, none revealed, nothing sent.

### Success predicate + Does NOT count (per ticket)
- #14 — yes/no: does a Form D query return events with source, kind `growth_round`, text, URL,
  date, proven on a real filing? Does NOT count: a hardcoded `User-Agent`; classifying a filing
  the source rules do not cover as anything but `unclassified` with the reason.
- #15 — yes/no: does the Financing Agreements feed become `growth_round` events, proven live, with
  one feed down not stopping the others? Does NOT count: a feed list in code rather than data; a
  duplicate event for one item in two feeds.
- #16 — yes/no: does a technology-filtered people-search return companies and person ids with no
  email or phone and an unchanged credit balance, proven live; does a funding-filter request
  refuse naming the correction? Does NOT count: Apollo's own prefix on any tool; a reveal; a
  sequence enrolled; email or phone anywhere in a result.
- #17 — yes/no: does the ladder resolve `record-source` to the free people-search row and
  `outreach-channel` to sequences enabled and one-off email disabled with its reason? Does NOT
  count: a fifth surface; a row without `cost`.

### Return condition
Open the PR when the four predicates hold (stragglers recorded per ticket), `python3
tools/relock.py` is clean, the live-key evidence is in the body with the balance before and after,
and canon-conformance + architecture-reviewer have run. Then stop; the orchestrator runs the
theseus re-pass and merges.

### Design nod (answer before writing code)
"In one example: Thursday's Financing Agreements item about Acme becomes one event
`{source: globenewswire/financing, kind: growth_round, text, url, date}` from the fetch tool;
`hiring-triggers` (next cycle) will confirm it and then ask Apollo organizations-enrich for
Acme's stage — through `<namespace>.enrich`, tagged `record-enrichment`, `cost.kind: per_call` —
and never ask Apollo whether a raise happened. A people-search for Laravel shops returns forty
companies and forty person ids, no email, no phone, balance unchanged." Confirm two calls: the RSS
shape (fetch tool vs OpenAPI), and how the four Apollo transforms are expressed in
`compose_connectors`'s declaration (one connector, four tagged tool subsets) — state both in the
PR.

## Bench (re-entry order — each waits on the edge named)
- **#26 deploy stamp** (mech, sonnet) after Lane 1 lands — same-file edge on `mcp/server.py`.
  Reading: `Dockerfile`, `fly.toml:27-31`, `deploy.md`, `skills/deployment-audit/SKILL.md` and
  `scripts/`; the health handler in `mcp/server.py`.
- **Wave 4, in #13's order** once Lane 1 lands: #18 posted-demand (mech) → #19 hiring-triggers
  (judgment) and #20 company-discovery (mech) → #21 candidate-marketing (judgment) → #22 coverage
  (mech) → #23 so-what (judgment) → #24 search-init (judgment, last). Pairwise, every wave-4 lane
  writes its own its own skill directory, `skills-lock.json` (append-only, a text conflict not a meaning
  conflict) and one of `targets/` / `profiles/` / a ledger — the next prep runs the footprint check
  over the ready set.
- **#25 declarations** after dmg-sift #595 #596 #597 land (cross-repository edge, stated on the
  ticket).
- **#27 acceptance** last.

## State as of 2026-09-09 evening (orchestrator)
- **Cycles 11 and 12 landed in full**, plus the legibility audit's fixes (#137: `pool_stats` names
  the ids on file and `next` names the pair; the served instructions stop describing a vendor
  mount) and Tower's registered names (#139: the reveal is `apollo_people_enrich`, job postings
  `apollo_organization_job_postings`; org lookup and enrichment marked not in the part; the toolset
  table has a status column and `apollo_key_health`).
- **The Apollo contract with Tower is settled and thin** (2026-09-09, the two lanes, the owner's
  word): Tower's part is an MCP server on the agent's machine whose tools self-describe on the
  handshake; Tower reads nothing from this repository — not the declaration, not `practice.json`;
  the whole contract is that the served skill names each tool as Tower registers it. Stated in
  `skills/recruiting-service/references/apollo-toolset.md`.
- **Audit after the fixes** (headless, served tools only, twelve-turn cap): fresh start — ten turns,
  the first act named exactly; card — the pair addressed by id, cells marked as absences rather than
  invented, the tier order and the gated tools named as Tower registers them, one wrong turn
  (`search_plan` on a profile with no plan, refused by name); sweep — the candidate addressed by id,
  stopped at `plan_missing` (the seed had no plan; search-init runs locally), the turn cap hit.
  Static: only the dynamic-registration blind spot remains (mcp-legibility #1).
- **Left**: #123 (pool field rules, one line from the owner), #109 (deferred), #32 (advisory), the
  umbrella #13's re-run (Tower-owed: condition 3, the deployed column after the owner's three Fly
  commands in `deploy.md`).

## Restraint (cycle 8)
- No live trial this cycle (owner's direction: pure focus); cycle 9 audits the wave-5 surface.
- Nothing from dmg-sift's cycle-7 bench is spun; #575 stays a grill for later.
- `sift-recruiting` has no lane-count config file; the default lane cap applies and is nowhere
  near reached.
- The two stale branches here (`v2-contracts`, `mcp-consumer-contract`) are behind the remote main branch
  and hold nothing unmerged; delete them when convenient — not a lane.

## Lane 4 — #66 the rendered scripts drifted from the generator   [mech → model: sonnet]  [review: lite]

Cycle 10 (2026-09-08, fresh-run readiness). Reading list, plan, done-means, does-not-count and the
return condition are the plan comment dated 2026-09-08 on #66 — follow it verbatim. Footprint
writes: `skills/recruiting-support/scripts/`, `tools/render_scripts.py`, `skills-lock.json`.
Design nod: none expected.

## Lane 5 — cluster front-doors ×2 — #114 #113   [mech → model: sonnet]  [review: lite]

Cycle 10. One PR, one shape: every served front door reads short, in order, and linked. The plan
comment dated 2026-09-08 on #114 (posted on #113 too) is the whole brief — follow it verbatim.
Done-means is per ticket; land what lands and record a straggler honestly. Footprint writes: the
eight skill directories named in #114, `skills/recruiting-support/SKILL.md`, `skills-lock.json`.
Not `mcp/server.py` (#112 belongs to the fresh-run lane). Design nod: none expected.

## Lane 6 — cluster fresh-run ×4 — #116 #118 #117 #112   [judgment → model: chair]  [review: full (canon-conformance + architecture-reviewer before the PR; theseus re-pass before merge)]

Cycle 10, the critical path: the practice starts a fresh run correctly — an empty practice tells
a cold agent the first act, the machine reads what the agent commits (a clone on the volume,
pulled by `reload_inputs`), the synthetic state is gone, `pool_stats` registers first. The plan
comment dated 2026-09-08 on #116 (posted on all four) is the whole brief — follow it verbatim,
in its order; the fresh-start rehearsal is the acceptance and its transcript goes in the PR body.
Footprint writes: `mcp/server.py`, `mcp/state_contract.json`, `deploy.md`, `fly.toml`,
`Dockerfile`, `.gitignore`, `skills/recruiting-service/SKILL.md`, `profiles/`, `targets/`,
`sourcing.jsonl`, `judgments.jsonl`, `field-reports/2026-09-08-v2-acceptance/`,
`skills-lock.json`, both review logs. Not the eight skills Lane 5 owns. Design nod: none
expected.

## Cycle 11 — 2026-09-09, the mechanical bench in four clusters (owner: finish today; Tower is blocked until this is done)

The owner's rule for today: lanes fix the reasonable findings they meet in place (inside their own files, under about forty lines) and list the rest in the PR body — **no new tickets from lanes**. Every judgment question comes to the owner in plain English through the orchestrator, never through a lane's design nod.

## Lane 7 — cluster served-text ×9 — #124 #120 #67 #68 #84 #94 #90 #83 #122   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #124 (posted on every member) is the whole brief. Writes: `skills/search-init/`, `skills/company-discovery/`, `skills/recruiting-service/`, `skills/recruiting-support/references/categories.md`, `mcp/server.py` (the docstring count only), `plugin.json`, `docs/architecture/conventions.md`, `tools/`, `skills-lock.json`.

## Lane 8 — cluster targets-and-checkers ×11 — #101 #102 #103 #104 #111 #97 #80 #72 #78 #79 #77   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #101 (posted on every member) is the whole brief; order contract → checker → reader. Writes: `skills/hiring-triggers/references/`, `tools/check_targets.py`, `skills/so-what/scripts/pairs.py`, `skills/so-what/SKILL.md`, `mcp/server.py` (only where a reader of `relationships.jsonl` lives), `skills-lock.json`. Never a rendered script.

## Lane 9 — cluster coverage-and-sweeps ×5 — #88 #106 #65 #89 #73   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #88 (posted on every member) is the whole brief. Writes: `skills/hiring-triggers/SKILL.md` and its references, `skills/posted-demand/`, `skills/coverage/`, `skills/candidate-marketing/`, `skills-lock.json`. Never a rendered script (#71 #75 run in the generator).

## Lane 10 — cluster lock-and-reports ×7 — #87 #91 #98 #107 #108 #110 #82   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #87 (posted on every member) is the whole brief. Writes: `tools/relock.py`, `skills-lock.json`, `field-reports/2026-09-08-v2-acceptance/`, `mcp/server.py` (the ranking-trace body only), `deploy.md`.

## Cycle 12 — 2026-09-09, the owner's six rulings as three Sonnet clusters

The owner ruled on 2026-09-09 (the newest comment on #105, #74, #76; the bodies of #129, #130, #131). Today's rule stands: fix reasonable findings in place, list the rest in the PR body, file no tickets; no design nods — the product questions are ruled.

## Lane 11 — cluster ledger-and-cards ×2 — #105 #74   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #105 (posted on #74 too) is the whole brief. Writes: `skills/posted-demand/`, `skills/hiring-triggers/` (the capture step's row only), `skills/company-discovery/`, `skills/coverage/`, `mcp/server.py` (the coverage filter only), `skills/so-what/scripts/`, `skills/so-what/references/card-shape.md` (the branch table row only), `skills-lock.json`.

## Lane 12 — cluster tiers-and-reveal ×3 — #129 #76 #130   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #129 (posted on #76 and #130) is the whole brief. Writes: `practice.json`, `mcp/state_contract.json`, `mcp/server.py` (`pool_stats` and the declared input only), `connectors/apollo.connector.json`, `skills/recruiting-service/references/apollo-toolset.md`, `skills/so-what/` (the tier and reveal sections), `deploy.md`, `skills-lock.json`.

## Lane 13 — cluster people-from-apollo ×3 — #131 #55 #51   [mech → model: sonnet]  [review: lite]
The plan comment dated 2026-09-09 on #131 (posted on #55 and #51) is the whole brief. Writes: `skills/hiring-triggers/`, `skills/candidate-marketing/references/building-the-buyer-list.md`, `skills/so-what/references/card-shape.md` (the person cell only), `tools/check_targets.py`, `tools/check_targets_test.py`, `README.md`, `deploy.md` (the promise paragraph only), `skills-lock.json`.

## Lane 14 — cluster audit-fixes ×2 — #135 #136   [mech → model: sonnet]  [review: lite]
Cycle 12 (2026-09-09), from the legibility audit. The plan comment dated 2026-09-09 on #135 (posted on #136 too) is the whole brief. Writes: `mcp/server.py`, `skills/search-init/SKILL.md`, `skills/search-init/references/`, `skills-lock.json`.

## Lane 15 — #138 the served skills name each Apollo tool as Tower registers it   [mech → model: sonnet]  [review: lite]
Cycle 12 (2026-09-09), settled between the two lanes with the owner's word. The plan comment dated 2026-09-09 on #138 is the whole brief. Writes: `skills/` (every skill that names an Apollo tool), `connectors/apollo.connector.json`, `bindings.json`, `skills-lock.json`. Not `mcp/server.py` (Lane 14 owns it today).

## Lane 16 — #123 the pool's field rules   [mech → model: sonnet]  [review: lite]
Ruled by the owner on 2026-09-09. The plan comment dated 2026-09-09 on #123 is the whole brief. Writes: `skills/recruiting-support/references/jd-input-contract.md`, `mcp/state_contract.json`, `tools/check_targets.py`, `tools/check_targets_test.py`, `skills/recruiting-support/assets/example-jds/`, `skills/so-what/references/card-shape.md` (one line), `skills-lock.json`.

## Lane standing rules (verbatim into every lane prompt)
- **A review verdict is finished at the final commit (2026-09-07, from the re-pass on sift-recruiting#69).** After folding in canon-conformance's or architecture-reviewer's fixes, append a dated addendum to each log entry naming the final commit and the standing verdict — before opening the PR. A merged change whose last logged verdict is a Block is a stale claim born at merge.
- **The lock is stamped against a commit (#63, 2026-09-07).** `tools/relock.py` hashes committed content and
  `--refresh` refuses a directory with uncommitted changes: commit the content first, then `--refresh`, then
  commit `skills-lock.json` — never stamp and commit in one step, and never run `--refresh` before the
  content commit.
- Read the brief + your lane section + your ticket. Do not re-explore the repo.
- **Batch independent reads (2026-09-30, `docs/decisions/2026-09-30-lane-throughput.md`).** The issue,
  its comments, every file the plan names, `git status`/`git log` — one message, many tool calls.
  23 lanes made ~3,000 tool turns and none were parallel; that seriality was about a fifth of lane
  wall-clock. `mcp/server.py`: grep the symbol map once, then read ranges — never page it.
- **Decide at the nod, not mid-lane.** Long thinking turns (2k+ tokens) were 7% of turns and
  27–46% of model time, mostly before a one-line Bash. If a design choice is still open after the
  plan comment, it belongs in the nod question.
- **Tests: your suite while iterating, `tools/gate.sh` once before the PR.** Lanes ran suites
  15–21 times each.
- **A review subagent never blocks the lane.** Where your section says review: full, launch the
  reviewers in the background and rebase/draft the PR body while they run (Cycles 8–10 lanes spent
  13–53 minutes waiting on them).
- One design nod before code: post your "In one example" + approach, ask, proceed on a yes.
  A few quick questions are fine; a silent guess on design is not.
- No side quests: findings go in the PR body as one-liners, never as new tickets, review-log
  edits, or doc reconciliation from a lane — the orchestrator collects them at cycle end.
- Briefs not dumps: PR description = summary + example + test evidence; bulk output stays in
  files.
- Deterministic gates (tests, repo check scripts) must pass before the PR opens; do not
  invoke judged-review or grill skills from a lane unless your section says review: full.
- Evaporated scope: if your assigned deliverable turns out to already be on main, you may
  ship your ticket's RULED REMAINDER only — the ruling must already exist on the ticket
  (quote it in your nod), the footprint must be clean vs running lanes, and it must stay
  lite. Otherwise stop, record the fact, and let the orchestrator reassign.
- Return on the RETURN CONDITION — the diff clears your success predicate AND is off your
  does-NOT-count list — never on "I think it's done". When that holds and the PR is open and
  green: stop. The Stop hook records you.
- **An acceptance rehearsal runs the ticket's own task text, verbatim.** Rewording the task — even to state a constraint the agent would otherwise discover — makes it a different test; put the ticket's text in the PR body beside the transcript.

