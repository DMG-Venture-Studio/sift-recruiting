# sift-recruiting — working agreement

## What this repository is

**Matching middleware for one recruiting practice, plus the domain judgment that drives it.**

It takes a corpus of job postings and one candidate's stated preferences, and returns an ordering
**plus a per-dimension verdict on every role** — `satisfied`, `missed`, or `cannot_check` — against
what that person actually said. The verdicts are the product. An ordering alone cannot distinguish
"matches what he asked for" from "reads like what he asked for", and on this corpus those disagree
openly: measured 2026-09-22 across seven declared dimensions and seventeen live roles, **not one row
satisfies every stated dimension**, the #1 row misses three, and **no row misses nothing** — the
closest are ranks 5, 6 and 13, each missing one. Re-measure this line whenever the pool or the
dimensions move; stale numbers here are easy to miss because the claim they support stays true.
(That pool was `matt-fili`'s search, cleared 2026-09-30 as an old search; the numbers stand for it.)

It also keeps the corpus honest as it ages — what is still open, what is going stale, how fast
roles here actually close.

**It is generated, not authored.** sift (`~/Dev/dmg-sift`) is a factory that renders matching
middleware; this is one *practice* it rendered. A supplier-deduplication or grant-matching practice
is the same machinery with a different contract, vocabulary and skills — which is why nothing here
may assume recruiting, and why the generated scripts carry no domain nouns.

### The shape of the whole thing: widen, annotate, never narrow

The practice is built end to end to **widen the field and then make it legible** — narrowing is
something the candidate does, not something the machinery does.

- **Sourcing widens from three angles.** `posted-demand` sweeps postings that exist.
  `hiring-triggers` turns a funding round, a CEO change, a carve-out or a PE deal into a target
  **where no posting exists yet**. `company-discovery` starts from an attribute of the company — a
  stack, an enterprise system, a market segment or an ownership shape — and finds the companies
  that carry it. Trigger-based sourcing exists precisely because a practice that waits for perfect,
  posted fits surfaces almost nothing most weeks.
- **Marking annotates and never filters.** Every row stays in the output carrying its per-dimension
  reasons, including the ones that miss.
- **Presentation shows the whole slate**, because **the fifteen contains the two.** The marks have
  already identified which rows satisfy everything, inside the list, row by row. Cutting down to
  those rows deletes the rest and adds no information that was not already on the page. The choice
  is never "fifteen or two" — it is "fifteen, or two and the loss of thirteen."

A stated preference is an input to a conversation, not a filter: people revise what they want once
they see real roles against it. So a run where nothing satisfies every preference is the normal
case, and a low satisfaction rate is a **fact to state**, never a reason to show less.
`skills/recruiting-support/references/reading-a-ranking.md` rule 6 is the operating version.

Presenting the slate and sourcing more are **not alternatives** — do both, and let the human
choose. Widening is worth offering whatever the slate looks like: ten strong options can still be
worth adding to, because the next trigger-sourced company may beat all ten and nothing inside the
current pool can reveal that. No threshold decides it; any verdict about the pool's shape informs
the decision and switches nothing.

### Three layers, and who may change each

| layer | what | who changes it |
|---|---|---|
| **scripts** — `skills/recruiting-support/scripts/` | embeddings, similarity, marks, liveness, churn | **nobody by hand.** Rendered from the generator; drift is a bug. See Commands. |
| **skills** — `skills/` | domain judgment, in prose: elicitation, sourcing, how to read a ranking | hand-written here |
| **corpus** — `pool/`, `staged/`, `archive/`, `profiles/`, `targets/` | the gathered data | operator and agent, through the contracts |

### The words used here

- **record** — one JSON file, one posting. `pool/<candidate>/` live · `staged/<candidate>/` not
  yet admitted · `archive/` closed, with the evidence that closed it. Records move forward only;
  the one removal is the operator clearing a candidate's whole search, recorded in its manifest.
- **search** — one candidate's pool folder plus `pool/<candidate>.search.json`, the date it was
  last run. **A pool is one candidate's dated search, not the market** (operator's ruling
  2026-09-30, after a new agent ranked another candidate's roles and reported them as matches):
  rank a candidate only against their own folder, and a search over 14 days old, or never run,
  is re-run before anything is ranked or presented. "Breadth of rows is free" is about rows
  *within* one candidate's search, never about borrowing another's. `pool/README.md`.
- **profile** — the candidate side, each preference keeping the person's own words beside the
  structured value.
- **contract.json** — which fields become marks, with what vocabulary. Declaring a field is what
  makes it checked.
- **mark** — one dimension's verdict on one role. Marks never filter silently.
- **no judgment ledger** — retired 2026-09-17 (operator's decision). A rank is inferred from the
  candidate's stated facets and never learns from what happened to earlier rows: a pass/fail loop
  over-indexes on score decimals and compounds into fewer results. Where a pair stands is a CRM's
  job or the agent's notes; nothing here records or reads it. A ranking change is argued from
  mechanism and measured by whether the marks are true, never by outcome rows.

## What this repo is responsible for, and what it is not

It holds **as little state as possible** and is **not responsible for egress**. What it owns:

- **I/O contracts.** The shape of a record, a query, a verifier; what a field means, and what
  counts as evidence for it.
- **Order of operations.** Which rung is consulted before which, and what each may conclude.
- **Direction, through skills.** Skills carry the subject-matter expertise — how to do the thing,
  what good looks like, which move comes next. Prose, not plumbing.
- **Suggested tooling, through bindings.** Capabilities declared so a caller resolves them against
  whatever it actually has.

In one line: *"here is how YOU should structure things to support my matching engine."*

**The agent connecting over MCP owns the egress**, exactly as it already does for Apollo. A script
here that reaches the network to decide something is doing the caller's job, and will be wrong
about rate limits, credentials and retries because it cannot see any of them.

The test: if a function fetches something in order to reach a verdict, ask whether the verdict is
this repo's to reach. Usually the practice should state what *would* settle the question and let
the caller settle it. Operator's ruling 2026-09-16; the same text is in `~/Dev/dmg-sift/CLAUDE.md`
under Standing orders, with the worked example.

## Liveness: what may assert a role is open

**Only a record's declared `verifier`** — the board's own listing API. Never a posting URL.

Measured 2026-09-16 across this repo's own archive, every entry confirmed closed by its board's
listing: **seven of eight still answered HTTP 200 at their posting URL, and three still served the
complete, unmodified advert.** None carried closure wording. A posting page is a static document
that outlives the role it advertises, and reading it harder does not help — nothing about those
pages changed when the roles closed. This is why every `closure_evidence` field here cites a
listing ("absent from Abridge's Ashby posting-api board"), never a page fetch.

Board hosts differ in whether they even 404 a fabricated id — Workday, Greenhouse and Ashby return
200; only Lever refuses — so host behaviour is not a usable shortcut either.

## Rules learned the hard way — still in force

1. **Contract vocabulary + records + profile land in ONE commit.** Once a vocabulary is declared,
   `match.py validate` **refuses** (not warns) any record holding a retired value.
2. **A new top-level record key goes into `mcp/state_contract.json`'s pool block in the same
   change**, and into `references/jd-input-contract.md`; `tools/check_targets.py` enforces it.
3. **Never narrow a query-side value set by inference.** Enumerating the corpus to build a
   preference list produces a list that matches everything and discriminates nothing. The repair is
   asking the person.
4. **Breadth of ROWS is always free; breadth of *invented* preferences is not.** `titles` drive
   sweeps — more is better, and more rows is better all the way through to presentation (see
   "widen, annotate, never narrow" above). The expensive kind is different and worth stating
   precisely: a **preference the candidate did not actually state** produces a mark that reads as
   a finding about a company while being a fact about our own guesswork. Every *genuinely stated*
   preference adds justification, which is the product. Every inferred one adds noise wearing the
   same clothes. The count is not the problem; the provenance is — which is rule 3, one field over.
5. **`tools/relock.py` hashes committed content**, so it cannot see an edit until you commit. It
   deliberately does **not** hash `skills/recruiting-support/scripts/` — those are under render
   parity instead. An artifact is under *either* the lock *or* render parity, never both.
6. **Use `tools/field_spread.py` before declaring a dimension** — it answers "can this field
   separate rows" with no query needed.
7. **Never hand-edit `search_plan`** — re-derive it through `search-init` (`plan.py derive`;
   `--force` when `categories.md` itself changed). The one exception the judge step sanctions is
   a lane's own `status`/`judged`/`judged_note`, which is rule 9.
8. **Null is a result, not a gap.** A field is written only where the record's own text sources it;
   everywhere else it is null. This matters because **a value asserts and an absence does not**: a
   null marks `cannot_check` ("unknown"), while any real value marks satisfied or missed — a claim
   about the company. Carrying a vague old label forward to avoid an empty cell manufactures the
   claim. Worked example, `company_stage` 2026-09-17: keeping `growth` for "venture-backed, rung
   unknown" would have marked **unsatisfied** against a stated preference for early-stage — telling
   the operator *this company is not early stage* on the strength of a record that says nothing of
   the kind. Eleven records went null instead.
   The same rule decides what counts as a source: **a round with no letter is not a rung.** "A
   funding round led by General Atlantic" and "TCV strategic investment" name a round and not its
   rung, so both are null rather than a guess dressed as a measurement. An ambiguous source is not
   a source.
   Nulls are then what enrichment targets — they are the visible, countable work, which a
   plausible-looking wrong value never is.
9. **A `proposed` lane blocks everything downstream.** Sweeps, rankings and coverage readings
   all refuse while any lane on a profile is unjudged, and the refusal names `lanes_proposed`.
   Judging is the **agent's** job, never the operator's: read each lane's own `derived_from`,
   then write `status` (`kept`/`merged`/`dropped`), `judged` and a one-line `judged_note` onto
   that lane. Verdicts are per lane and can differ; the gate clears only when none is left
   `proposed`. A judgment survives a re-derive while that lane's titles are unchanged.

## Commands

```bash
# the whole gate before a PR, sized to the diff: relock always, `match.py validate` when pool/ or
# staged/ moved, every suite (eight at a time, ~15s) unless the diff is corpus-only. Exit code only.
tools/gate.sh            # --all forces the suites

# the gate — targets, registration order, links, citations, manifest
uv run --script tools/relock.py

# render parity (all four kept scripts should match; any drift means re-render, never hand-edit)
SIFT_GENERATOR=/Users/fili/Dev/dmg-sift uv run --python 3.13 --no-project \
    --with-editable /Users/fili/Dev/dmg-sift python tools/render_scripts.py [--write]

# every suite
# `skills/*/scripts/` is not optional in this glob — derive_test.py sat red for five days
# behind a loop that left it out. Read the EXIT CODE, not the last line: three suites end
# with a blank line, so `| tail -1` alone reports a pass and a failure identically.
for t in mcp/*_test.py tools/*_test.py skills/*/scripts/*_test.py; do
    out=$(uv run --python 3.13 --script "$t" 2>&1); code=$?
    printf '%-52s %-4s %s\n' "$t" "$([ $code -eq 0 ] && echo ok || echo FAIL)" \
        "$(echo "$out" | grep . | tail -1)"
done

# liveness, staleness, churn, cadence
uv run --python 3.13 --script skills/recruiting-support/scripts/verify.py \
    verify --pool pool/<candidate>/ --archive archive/

# every record against both validators
uv run --python 3.13 --script skills/recruiting-support/scripts/match.py \
    validate --pool pool/<candidate>/ --contract contract.json

# the live service — `.mcp.json` starts a stdio bridge under doppler, so the bearer resolves
# however Claude Code was launched. A 401 means the token never reached the process, NEVER that
# it is stale; run this probe before theorising. skills/mcp-local-test/SKILL.md
doppler run --project sift-dev --config dev -- uv run --python 3.13 --script \
    skills/mcp-local-test/scripts/bridge.py probe https://sift-recruiting.fly.dev/mcp
```

**Python 3.14 breaks everything here** (`onnxruntime` has no 3.14 wheel). Always
`uv run --python 3.13`.

**Do not run bare `uv run` in `~/Dev/dmg-sift`** — it destroys that venv (no x86_64 macOS wheels
for torch/llvmlite). Use the `uvx --python 3.13 --with-editable .` form; see `docs/handoff.md`.

## Where to look

| What | Where |
|---|---|
| **Current state, open decisions, what's next** | `docs/handoff.md` (overwritten each session) |
| Per-field migration reasoning | `docs/decisions/` |
| Measurements, with their evidence | `field-reports/` |
| Canon and review history | `docs/canon/`, `docs/adr/` |

`docs/handoff.md` is the single current handoff — one path, overwritten, with `git log` holding the
previous ones. Write it before ending a session.

## Working posture

Measure before acting. The expensive mistakes in this repo have all come from reasoning about
behaviour that one command would have settled — including a feature built, reviewed and deleted in
a single session because nobody asked first whether this repo should own it at all.

**Run the path before trusting the prose.** Four contradictions between a written rule and its
own checker surfaced on 2026-09-21, every one a rule written for a path nobody had executed:
a stack-only entry that refused three of four candidate shapes, an `implied_seats: {}` the
checker rejects, a named board with an empty `postings_seen`, and two test expectations
frozen against a profile re-elicited five days later. There is no CI here, so running the
path is the only thing that finds them — **a rule that has never executed is a hypothesis**.
The first three cost minutes because the run surfaced them; the fourth had sat red for five
days behind a `for` loop that did not glob its directory, which is why the loop above now
does.

Do **not** reach for `/loop`, workflows, or subagent fan-out here. The work is sequential — one
agent, one context, decisions in order. **That is about agents, not tool calls:** reads that do not
depend on each other go out in one message (the issue and its comments, every file the plan names,
`git status` and `git log` together). Measured 2026-09-30 across 23 lane sessions: about 3,000
tool-using turns and none parallel, while the same model batched when served headless; collapsing
the independent reads is about a fifth of lane wall-clock (`docs/decisions/2026-09-30-lane-throughput.md`).

**`mcp/server.py` is 2,200 lines — navigate it, do not page it.** One lane read it 51 times and
carried 400k+ tokens of context into every later turn. Take the symbol map once
(`grep -n '^def \|^@\|^[A-Z_]* = ' mcp/server.py`), then read the one range you need.

While iterating, run the one suite your change touches; `tools/gate.sh` runs the rest once, before
the PR.
