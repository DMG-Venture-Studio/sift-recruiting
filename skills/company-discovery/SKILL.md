---
name: company-discovery
description: Run the inverted query — start from an attribute of the company rather than a posting, find the companies that carry it, confirm on a surface someone outside the company maintains, then check each company's board. The attribute is a discovery key — a technology stack, an enterprise system, a market segment, or an ownership shape — and the candidate's plan names which kinds apply. Writes targets/<slug>.json with origin:discovery and discovery_key.evidence filled. Use when a sweep on a keyword has saturated, when a candidate's niche has no posting to chase, or when the operator says "find companies that run X". Not for detecting hiring triggers off events — that is hiring-triggers; not for formatting an already-found posting — that is sourcing-sweep.
capability_slots:
  - name: record-source
    intent: confirms an attribute-detected company set at zero cost, then lists that company's board
    cardinality: many
    required: true
generated_from: hand-built 2026-09-07 (#20, wave 4), against the #31 ruling and the live paid Apollo key. Generalized off the stack 2026-09-18 — `field-reports/2026-09-18-company-discovery-generalization-audit.md`, the operator's call: `categories.md` sets `stack: null` for three of four categories, so a stack-only entry switched this motion off for three quarters of the bench.
---

# Company discovery — the inverted query

Posted demand asks *which company posted this seat*. This asks **which companies carry this
attribute**, and then whether any of them has a board worth watching. The order is fixed:
**discovery key → ecosystem surfaces → company list → free confirmation → board check → target.**
The surface classes and the per-key table are `references/ecosystem-surfaces.md` — read it before
the first sweep on a new key.

## Step 0 — the discovery key, and what this motion spends

**Before any call that sources or enriches, resolve the bindings.** Call
`resolve_bindings(tools=<your host's own tool list>)`, show the operator its `table` (slot →
capability → your tool → confidence → spends → cost), and confirm before any row that spends,
estimated cost before and actual after. An `unresolved` row means no reachable tool for that
step — say so; never call a name from a document.

**The key is the company attribute this run inverts from.** Four kinds, and the candidate's
`search_plan.company_discovery.keys` names which apply to them
(`../recruiting-support/references/candidate-profile-contract.md`). An operator may also state one
directly ("find companies running Epic"). Either way, name the kind and its value before anything
else.

| kind | the attribute | where its value comes from |
|---|---|---|
| `stack` | the named technologies a team runs | the profile's own `stack`, the one cell `categories.md`'s `ic` row marks required |
| `enterprise_system` | the system of record a function is built around — an EHR, a CRM, a claims or safety platform | the candidate's own words about what they have run; the practice's `pool/` and `archive/` are full of them |
| `segment` | the market a leader is hired into, not a tool | the profile's `market` and `sector` |
| `ownership` | who owns the company — a sponsor's portfolio rather than a company | the plan's `candidate_marketing.buyers` sponsor classes |

**A null `stack` is not a refusal.** Three of four categories state it null on purpose
(`categories.md`); read `keys` and run the kinds it names. Refuse only when `keys` itself is
absent or every named kind has no value — say which, and point at the playbook.

**This motion spends nothing, and says so before it runs.** Its confirmation call is the free
organization lookup (`record-source`'s `org.search_by_attribute`, 0 credits) — used only to
*confirm* a company already found on one of the surface classes, never to originate one. Enrichment
(1 credit when found) and any reveal are out of scope; if a later step of yours would call either,
stop and say so rather than spending to fill a field this motion does not require. Company facts
this motion cannot get for free are filled from public research and cited, or left `null`.

**Apollo calls run from the operator's own session through the operator's own connector** (the #31
ruling on #20) — never through this repository, which reaches no host at all.

## The flow

1. **Confirm the key** on one of the surface classes in `references/ecosystem-surfaces.md` and write
   it down as `{url, note}` — the note names the surface class and the date of the item. A key
   claimed with no surface citation is the guess this motion exists to avoid.
2. **Confirm free.** The organization lookup takes an attribute set — technologies, keyword tags,
   headcount bands, industry codes, location — and returns candidate companies at 0 credits. This
   step is confirmation, never origination: it tightens confidence, it does not replace step 1's
   citation.
3. **Resolve the domain and hunt the board slug**, exactly as `posted-demand` does, and read it
   through the board's own API, fetched by your own toolset —
   `connectors/boards.declaration.json` states the three endpoint shapes.
4. **Record what the board showed; a posting that conforms is not this motion's to format.**
   Write **every** posting the board carried into `postings_seen` with the day you first saw it,
   the same rule `hiring-triggers` follows — a board named with an empty `postings_seen` is a read
   that recorded nothing, and `tools/check_targets.py` reds it (measured 2026-09-18). What this
   motion does **not** do is graduate a conforming posting into `pool/`: that is `posted-demand`'s
   motion, and the row's `pool_id` stays null until it runs. A company with a board and **no**
   matching posting is not a failure; it is the speculative-approach case this motion exists for.
5. **Write the target** — `targets/<slug>.json`, `origin: "discovery"`, per
   `../hiring-triggers/references/target-contract.md`, with `discovery_key` filled and two
   discovery defaults: `events: []` and an `implied_seats` carrying **all four category keys with
   empty lists** (nothing rules a seat until a real event lands here — and the four keys stay
   present because that is what makes the fan-out a lookup; `tools/check_targets.py` reds a bare
   `{}`, measured 2026-09-18 on this motion's first run), and `decays: null` (nothing expires a
   discovery target on its own; it goes stale on `retrieved` like everything else, and picks up a
   real decay only when a real event later does).

## A company already on file

If the slug already exists as a `trigger` (or `marketing`) target, **do not write a second file.**
Read the existing record, add or merge `discovery_key` onto it, and leave every trigger-owned field
(`events`, `implied_seats`, `decays`) exactly as that motion left them. `origin` stays whatever it
was first written as — it names which motion created the record, not which motions have since
touched it.

## Honesty rules

- **`discovery_key.evidence` is the whole claim.** A discovery target without it is worth nothing —
  never write one from a vendor's own detection alone (undated, unobserved: a lead, not evidence).
- **Date every surface citation.** A 2019 partner-program name is evidence of 2019, not of today.
- **Structured fields are sourced or null** — `company_stage` and `company_type` come from what you
  actually read, never from the shape of the key.
- **A segment key is the widest and the weakest.** It returns companies that merely operate in a
  market, so the board check is doing more of the work than it does on a stack key. Say which key
  produced each company, in the target's own `discovery_key.kind`.
- **No silent skips.** A surface that yields nothing, a board hunt that fails, an event this motion
  declines to touch because it belongs to another — say so in the report.

## After a sweep

**Write one `sourcing.jsonl` row per candidate the read served** (the shape in
`../posted-demand/references/sourcing-jsonl.md`, motion `company-discovery`, source the surface you
read, `query` the key as `<kind>:<value>`, `scope` the one candidate): coverage counts discovery
only through those rows, and a read that served three plans writes three rows with each candidate's
own counts (#105).

Report: which key and kind, which surfaces confirmed it and their dates, the free confirmation call
and its 0-credit result, whether a board exists and what it currently shows, and the target written
(or why none was). Then `so-what` turns a speculative target into a sentence for a candidate; this
motion's job ends at the evidence.

## Read next

- **`references/ecosystem-surfaces.md`** — the seven surface classes, the per-key table, and the
  free confirmation rung in full.
- **`../hiring-triggers/references/target-contract.md`** — the whole target shape this motion
  writes into.
