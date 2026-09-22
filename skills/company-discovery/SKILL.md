---
name: company-discovery
description: Start from a company attribute — a stack, an enterprise system, a segment or an ownership shape — find the companies that carry it, confirm it, and check each board. Use when a keyword sweep saturates, a niche has no posting, or asked to find companies that run X. Not for events → hiring-triggers.
capability_slots:
  - name: record-source
    intent: confirms an attribute-detected company set at zero cost, then lists that company's board
    cardinality: many
    required: true
generated_from: hand-built
---

# Company discovery — the inverted query

Posted demand asks *which company posted this seat*; this asks **which companies carry this
attribute**, and whether any has a board. The order is fixed: **discovery key →
ecosystem surfaces → company list → free confirmation → board check → target.** Read
`references/ecosystem-surfaces.md` before the first sweep on a new key.
`why:` `docs/decisions/2026-09-22-company-discovery-rulings.md`

## Step 0 — the key, and what this motion spends

Call `resolve_bindings(tools=<your own tool list>)` before any call that sources or enriches, show
the operator its table, and confirm any row that spends.

**The key is the attribute this run inverts from.** Four kinds: `stack` (the profile's own, the one
cell required only for an `ic`), `enterprise_system` (the candidate's own words about the system of
record they have run), `segment` (the profile's `market` and `sector`), `ownership` (the plan's
sponsor buyer classes). `search_plan.company_discovery.keys` names which apply; name the kind and value before anything
else.

**A null `stack` is not a refusal**; refuse only when `keys` is absent or every named kind has no
value, and point at the playbook.

**This motion spends nothing, and says so before it runs.** Its one vendor call is the free
organization lookup (`record-source`'s `org.search_by_attribute`), which confirms a company
already found on a surface and never originates one. Enrichment and reveal are out of scope: stop
and say so rather than spend. Facts not free are cited public research or `null`. Vendor calls run
from the operator's own session, never through this repository.

## The flow

1. **Confirm the key** on a surface class and write it down as `{url, note}`, the note naming the
   class and the item's date.
2. **Confirm free** with the organization lookup; it tightens confidence and never replaces step
   1's citation.
3. **Resolve the domain and hunt the board slug**, and read the board's own API from your own toolset (`connectors/boards.declaration.json`).
4. **Record what the board showed.** Write **every** posting into `postings_seen` with the day
   first seen; `tools/check_targets.py` reds a named board with an empty one. Graduating a posting into
   `pool/` is `posted-demand`'s job (`pool_id` stays null until then); a board with no matching
   posting is the speculative-approach case, not a failure.
5. **Write the target** — `targets/<slug>.json`, `origin: "discovery"`, per
   `../hiring-triggers/references/target-contract.md`: `discovery_key` filled, `events: []`,
   `implied_seats` with all four category keys and empty lists,
   `decays: null`. `references/surfaces-to-target.md`.

**A company already on file** gets `discovery_key` merged onto its record; every trigger-owned
field and `origin` stay as first written.

## Honesty rules

- **`discovery_key.evidence` is the whole claim.** A vendor's own detection alone is a lead, not
  evidence.
- **Date every surface citation**; a 2019 program name is evidence of 2019.
- **Structured fields are sourced or null**, never from the shape of the key.
- **A segment key is the widest and the weakest**; say which key produced each company.
- **No silent skips**: an empty surface, a failed board hunt, an event left to another motion.

## After a sweep

Write one `sourcing.jsonl` row per candidate served (motion `company-discovery`, `query` as
`<kind>:<value>`; `../posted-demand/references/sourcing-jsonl.md`). Report the key, the surfaces
that confirmed it with dates, the confirmation result, what the board shows, and the target
written or why none was. `so-what` takes it from there.
