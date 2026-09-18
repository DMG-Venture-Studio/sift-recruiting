---
name: company-discovery
description: Run the inverted query — start from a stack (not a posting) and find companies that run it, confirm with a free Apollo technology filter, then check each company's board. Writes targets/<slug>.json with origin:discovery and stack.evidence filled. Use when a candidate's niche stack has no posting to chase, when a sweep on a keyword has saturated, or when the operator says "find companies running <stack>". Not for detecting hiring triggers off events — that is hiring-triggers; not for formatting an already-found posting — that is sourcing-sweep.
capability_slots:
  - name: record-source
    intent: confirms a technology-detected company set at zero cost, then lists that company's board
    cardinality: many
    required: true
generated_from: hand-built 2026-09-07 (#20, wave 4), against the #31 ruling and the live paid Apollo key
---

# Company discovery — the inverted query

Posted demand asks *which company posted this seat*. This asks **which companies run this
stack**, and then whether any of them has a board worth watching. The order is fixed: **stack →
ecosystem surfaces → company list → Apollo confirmation → board check → target.** Full detail on
the seven surface classes and the per-stack table is `references/ecosystem-surfaces.md` — read it
before the first sweep for a new stack.

## Step 0 — where the stack comes from, and what this motion spends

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


The stack is the candidate's own `search_plan.company_discovery.stack`
(`../recruiting-support/references/candidate-profile-contract.md`) for an `ic` profile, or stated
directly by the operator ("find companies running Laravel"). Either way, name it before doing
anything else.

**This motion spends nothing, and says so before it runs.** The only paid-vendor call it makes is
Apollo's people-search technology filter — 0 credits, `apollo_people_search` per
`connectors/apollo.connector.json` — used only to *confirm* a company already found on one
of the seven surfaces, never to originate one (the technology filter is vendor-detected, not
`stack.evidence` — see the surfaces reference). `apollo_enrich` (1 credit when found; not in the
consumer's part today) and any reveal are out of scope for this motion; if a later step of yours
would call either, stop and say so rather than spending to fill a field this motion does not
require. Company facts this motion cannot get for free (stage, headcount) are filled from public
research and cited, or left `null`.

**Apollo calls run from the operator's own session through the operator's own Apollo connector**
(the #31 ruling on #20) — never through this repository's served `vendor_` tools, which do not
exist unless a host has separately opted in. `connectors/apollo.connector.json` is read for the
surface and its cost, not called through.

## The flow

1. **Confirm the stack** on one of the seven surface classes in `references/ecosystem-surfaces.md`
   and write it down as `{url, note}` — the note names the surface class and the date of the item.
   A stack claimed with no surface citation is the guess this motion exists to avoid.
2. **Confirm with Apollo, free.** `currently_using_any_of_technology_uids` (+ the domain, once you
   have one) on people-search returns the employer set as a side effect at 0 credits. This step is
   confirmation, never origination — it tightens confidence, it does not replace step 1's citation.
3. **Resolve the domain and hunt the board slug**, exactly as `posted-demand` does, and read it
   through the board's own API, fetched by your own toolset — `connectors/boards.declaration.json`
   states the three endpoint shapes; see `../posted-demand/SKILL.md`'s board table too.
4. **A posting that conforms is not this motion's to format.** If the board already carries an
   open, matching posting, say so in the target's `evidence` and leave `postings_seen` empty —
   graduating it into `pool/` is `posted-demand`'s motion, not this one. A
   company with a board and **no** matching posting is not a failure; it is the speculative-approach
   case this motion exists for.
5. **Write the target** — `targets/<slug>.json`, `origin: "discovery"`, per
   `../hiring-triggers/references/target-contract.md`'s whole shape, with two discovery-specific
   defaults: `events: []` and `implied_seats: {}` (a discovery target carries no event by default,
   so nothing rules an implied seat yet — `../hiring-triggers/references/source-rules.md`'s rows
   apply only once a real event lands here) and `decays: null` (nothing expires a discovery target
   on its own; it goes stale on `retrieved` like everything else, and picks up a real decay only
   when a real event later does).

## A company already on file

If the slug already exists as a `trigger` (or `marketing`) target, **do not write a second file.**
Read the existing record, add or merge `stack` onto it, and leave every trigger-owned field
(`events`, `implied_seats`, `decays`) exactly as that motion left them. `origin` stays whatever it
was first written as — it names which motion created the record, not which motions have since
touched it.

## Honesty rules

- **`stack.evidence` is the whole claim.** A discovery target without it is worth nothing — never
  write one from the Apollo technology filter alone (vendor-detected, no date, a lead not
  evidence).
- **Date every surface citation.** A 2019 partner-program name or a 2016 manifest tell is evidence
  of 2019 or 2016, not of today — confirm the surface is still current before trusting its name.
- **Structured fields are sourced or null**, the same discipline the JD contract uses
  (`../recruiting-support/references/company-research-moves.md`) — `company_stage` and
  `company_type` come from what you actually read, never from the shape of the stack.
- **No silent skips.** A surface that yields nothing, a board hunt that fails, an event this
  motion declines to touch because it belongs to another motion — say so in the report, never drop
  it quietly.

## After a sweep

- **Write one `sourcing.jsonl` row per candidate the read served** (the shape in `../posted-demand/references/sourcing-jsonl.md`, motion `company-discovery`, source the surface you read, `scope` the one candidate): coverage counts discovery only through those rows, and a read that served three plans writes three rows with each candidate's own counts (#105).

Report: which stack, which surface(s) confirmed it and their dates, the Apollo confirmation call
and its 0-credit result, whether a board exists and what it currently shows, and the target file
written (or why none was). Then `so-what` is what turns a speculative target into a sentence for a
candidate; this motion's job ends at the evidence.

## Read next

- **`references/ecosystem-surfaces.md`** — the seven surface classes, the per-stack table, and the
  Apollo rung in full.
- **`../hiring-triggers/references/target-contract.md`** — the whole target shape this motion
  writes into.
