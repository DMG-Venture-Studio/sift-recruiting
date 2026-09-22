---
name: posted-demand
description: Hunt postings on employers' boards against each profile's plan, verify each on the board's API, divert agency postings, format survivors to the JD contract. Use when asked to hunt roles, refresh the pool, or find JDs. Not for matching → recruiting-support; not for unposted seats → hiring-triggers.
capability_slots:
  - name: record-source
    intent: returns open executive postings matching a profile's search plan
    cardinality: many
    required: true
  - name: record-verifier
    intent: confirms a single posting is still live at its source
    cardinality: one
    required: true
generated_from: hand-built
---

# Posted demand — hunt, verify, format

One sweep: read each profile's plan, find postings against it, verify every one against its
board's own API, classify who placed it, format the survivors to the
JD input contract. Verification is load-bearing: a fifth of pooled postings have died within a
day while their HTML still looked fine.
`why:` `docs/decisions/2026-09-22-posted-demand-rulings.md`

## Step 0 — resolve the bindings, every sweep

Call `resolve_bindings(tools=<your own tool list>)` before any call that sources or enriches,
show the operator its table, and confirm any row that spends with cost stated before and after.
An `unresolved` row means no reachable tool: say so. Then, in order:

1. **Operator direction wins.** "Source from Loxo" takes the `record-source` slot.
2. **A plausibly matching attached MCP is offered, never adopted.**
3. **First rung: the board APIs, fetched by your own toolset.** This repository fetches nothing;
   `connectors/boards.declaration.json` is the declaration, `references/board-endpoints.md` the
   quick lookup.
4. **Second rung: the free people-search the `record-source` slot also names.**
   `references/apollo-second-rung.md`.
5. **Web research is the floor.**

**Provenance is mandatory:** the binding that produced a record is written into
its `source_url`, `verifier` and `evidence`.

## Matching a posting to a plan title

A posting matches when a recruiter would call it **the same function at the same level** —
function and level must agree, wording need not. **Say how it matched, on the record**: which
plan title, function and level, in your own words. No normalizing matcher script exists: the
judgment is the point.

## The rest of the sweep, in order

- **What to sweep** — titles and boards from each profile's `search_plan.posted_demand`, or, once
  a plan carries `lanes`, from each `kept` lane's own, one sweep per lane. A board read also
  matches on the plan's term-shaped discovery keys (`stack`, `enterprise_system`) in the posting
  body when no title matches. No plan, a stale one, or a `proposed` lane refuses by name, pointing
  at `search-init`. `references/what-to-sweep.md`.
- **The board API always beats stale HTML.** A posting found anywhere else gets its board slug
  hunted and re-verified through the API first.
- **Every survivor gets `poster` before `pool/`**, and `poster: agency` never enters the pool: it
  becomes an `agency_posting` event on the employer's target, or is dropped with a one-line
  reason. `references/poster-and-agency-diversion.md`.
- **`sourcing.jsonl` gets one row per candidate per query**, nine keys, through the rendered
  `coverage.py record` verb. `references/sourcing-jsonl.md`.
- **Format the survivors** to the JD input contract — four fields only this sweep can fill
  (`narrative`, `verifier`, `closes`, `evidence`) — and read each against the contract before
  `pool/`. `references/formatting-the-survivors.md`.

## Honesty rules

- Report only postings you actually fetched; never pad a list.
- If only HTML exists, say so in `evidence`; the verifier is the tiebreaker.
- Every structured field is sourced or null
  (`../recruiting-support/references/company-research-moves.md`).

## After the sweep

Report: plans read, queries per rung, found, survivors, conformers, how many carry a `verifier`
and a `closes`, the `poster` breakdown with every agency diversion's fate, and which binding
served each slot. Then `recruiting-support` takes over.
