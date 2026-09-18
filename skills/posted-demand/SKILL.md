---
name: posted-demand
description: Run a posted-demand sweep for the recruiting pool — find live executive postings for each swept profile's own search plan, verify each against its board's own API, divert agency-placed postings instead of pooling them, and log one coverage row per query. Formerly `sourcing-sweep`, kept here as an alias for one round (spec §9) so field reports and links naming the old skill still resolve. Use when the user asks to hunt roles, refresh the pool, source postings for a candidate, or says "go find JDs". Not for matching or judging — that is recruiting-support's job once records exist.
capability_slots:
  - name: record-source
    intent: returns open executive postings matching a profile's search plan
    cardinality: many
    required: true
  - name: record-verifier
    intent: confirms a single posting is still live at its source
    cardinality: one
    required: true
generated_from: hand-built 2026-08-28 (the #405 worked-example reflection; the field runs' third re-improvised brief, made durable); revised 2026-09-01 by the round-5 promotion for the verifier and closes capture (#425, #431) and bench-derived segments (#432); renamed from sourcing-sweep and rebuilt onto each profile's search_plan by #18 (recruiting v2 wave 4, cycle 8, 2026-09-07 — spec §4.2)
---

# Posted demand — hunt, verify, format

One sweep = read each profile's own plan for what to ask, find candidate postings against it,
verify every one against its board's own API, classify who placed it, format the survivors to the
JD input contract, and hand them to validation. The 2026-08-28 field runs measured why verification
is load-bearing: 21% of pooled postings died within one day, and every dead one had looked fine in
stale HTML.

## Step 0 — slot resolution, every sweep, in this order

**Before any call that sources or enriches, resolve the bindings.** Call the served
`resolve_bindings(tools=<the tool list your own host handed you>)` — or read
`bindings.capabilities.json` by eye if you cannot — and put its `table` in front of the operator:
slot → capability → the tool YOUR host actually has → confidence → spends → cost. It matches by
the tool's own parameters first, then a name hint, then its description, and it never guesses
between two fits: an `unresolved` row means this motion has no reachable tool for that step, and
you say so rather than calling a name from a document. Confirm before any row whose `spends` is
true, stating the estimated cost before and the actual cost after (§9, 2026-09-17: nine of nine
names in `bindings.json` were Tower's, not the attached connector's, and a whole run routed
nothing).


1. **Operator direction wins outright.** If the operator has said "source from Loxo" or "use
   this MCP for postings", that binding takes the `record-source` slot — no second-guessing.
2. **A plausibly matching operator-attached MCP is offered, never adopted.** If the session has
   an attached MCP whose tools look like a posting source, name it and ask — silence is not
   consent.
3. **First rung: the board APIs, fetched by your own toolset.** As of #156 this repository serves
   no board tool at all — the same move #95 already made for Apollo. `connectors/boards.declaration.json`
   is the declaration: the three endpoint shapes, the row fields, the attribution rule, and the
   403/404 lessons. Build the call with whatever HTTP-capable tool you hold.
4. **The repo's own server, second rung: `apollo_people_search`.** `bindings.json`'s
   `record-source` slot also names `apollo_people_search` — the Apollo `people_search` endpoint,
   proxied under this repository's namespace, free (`cost: free` on its transform in
   `connectors/apollo.connector.json`). `references/apollo-second-rung.md` says when and how it runs.
5. **Web research is the floor**, under the honesty rules below.

**Provenance is mandatory whatever bound:** the binding that produced a record is written into
that record's `source_url`, `verifier` and `evidence` — a Loxo-sourced JD and a web-scraped JD must never be
indistinguishable in the pool.

## Matching a posting to a plan title (#146)

A posting matches a plan title when a recruiter would say it is **the same function at the same
level** — function and level must agree; wording never has to. Tower's first real sweep for
matt-fili pooled "VP, Data Platform" and "Head of Engineering, Data Platform" against the plan
title "VP Data & Analytics" — none equal by letter, all three the same seat a recruiter would call
"data leadership" at "VP". **Say how it matched, on the record** (which plan title, function and
level, in your own words) — a posting pooled on this judgment with nothing said about it is
indistinguishable later from one matched by letter. No normalizing matcher script: the judgment is
the point, and a synonym table is a maintenance surface with no owner (#146's own fork).

## The rest of the sweep, in order

- **What to sweep** — titles and boards come from each profile's own `search_plan.posted_demand`,
  or — for a profile carrying `search_plan.lanes` (#153) — from each `kept` lane's own `titles` and
  `boards` individually, one sweep per lane, never the plan's top-level block once lanes exist. A
  board read also matches on `search_plan.company_discovery.stack` terms found in the posting body
  when no title matches — never from this skill's own judgment; a profile with no plan, a stale one,
  or one carrying a `proposed` lane refuses by name, pointing at `search-init`.
  `references/what-to-sweep.md`.
- **The board APIs always beat stale HTML.** A posting found anywhere else gets its company's board
  slug hunted and re-verified through the API before it enters a sweep's results. The full shape to
  build from — endpoint, row fields, the 403/404 lessons — is `connectors/boards.declaration.json`
  (#156: this repository fetches none of them itself any more); the table below is the same three
  endpoints for a quick lookup, plus the one ATS the declaration does not cover:

  | Board | Endpoint |
  |---|---|
  | Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` — never `?content=true`, since one board's full descriptions ran to 1.6M characters (#145); fetch one posting's own text (`/<slug>/jobs/<id>`) as a separate call once it is the one you are formatting. |
  | Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>` |
  | Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
  | Workday | the tenant's CXS endpoint: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` (POST, JSON body) — not in the declaration; build it from this row. |

- **Every survivor gets `poster` before it can enter `pool/`**, and `poster: agency` never enters
  the pool — it is diverted to an `agency_posting` event on the employer's target, or dropped with a
  one-line reason. `references/poster-and-agency-diversion.md`.
- **`sourcing.jsonl` gets one row per candidate per query**, exactly nine keys, through the
  rendered `skills/recruiting-support/scripts/coverage.py record` verb (#65: it is rendered here
  now) — a query that serves N candidates writes N rows, one `record` call per candidate, each
  stating that candidate's own counts, never a shared row every served candidate is credited from
  (#105). `references/sourcing-jsonl.md`.
- **Format the survivors** to the JD input contract — four fields only this sweep can fill
  (`narrative`, `verifier`, `closes`, `evidence`) — and read every file against the contract before
  it touches `pool/`. `references/formatting-the-survivors.md`.

## Honesty rules

- **Only report postings you actually fetched.** A short honest list beats a padded one — never
  fill a quota with unverified links.
- **Board API beats stale HTML**, always. If only HTML exists, say so in the record's evidence
  and expect the verifier to be the tiebreaker.
- **Every structured field is sourced or null** — the JD input contract's rule; the sweep never
  invents `company_stage` from vibes (see `../recruiting-support/references/company-research-moves.md`).

## After the sweep

Report: which profiles' plans this sweep read, how many queries ran across both rungs, how many
candidates found, how many survived verification, how many conformed, how many carry a `verifier`
and how many state a `closes`, how `poster` broke down (including every agency diversion and
whether it became a target event or was dropped), and which bindings served each slot. Then
recruiting-support takes over for matching and judgment.

## Read next

- **`references/apollo-second-rung.md`** — read at step 0.4, before calling `apollo_people_search`.
- **`references/what-to-sweep.md`** — read before the first query, every sweep.
- **`references/poster-and-agency-diversion.md`** — read before any posting is classified.
- **`references/sourcing-jsonl.md`** — read before the first row is appended.
- **`references/formatting-the-survivors.md`** — read before any record touches `pool/`.
- **`references/agency-domains.md`** — the live domain classifications; consulted, not memorized.
