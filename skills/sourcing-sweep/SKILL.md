---
name: sourcing-sweep
description: Run a sourcing sweep for the recruiting pool — find live executive postings in the practice's segments, verify each against its board's own API, and format conforming JD records for the pool. Use when the user asks to hunt roles, refresh the pool, source postings for a candidate, or says "go find JDs". Not for matching or judging — that is recruiting-support's job once records exist.
capability_slots:
  - name: record-source
    intent: returns open executive postings matching a segment brief
    cardinality: many
    required: true
  - name: record-verifier
    intent: confirms a single posting is still live at its source
    cardinality: one
    required: true
generated_from: hand-built 2026-08-28 (the #405 worked-example reflection; the field runs' third re-improvised brief, made durable)
---

# Sourcing sweep — hunt, verify, format

One sweep = find candidate postings in the practice's segments, verify every one against its
board's own API, format the survivors to the JD input contract, and hand them to validation. The
2026-08-28 field runs measured why each step is load-bearing: 21% of pooled postings died within
one day, and every dead one had looked fine in stale HTML.

## Step 0 — slot resolution, every sweep, in this order

1. **Operator direction wins outright.** If the operator has said "source from Loxo" or "use
   this MCP for postings", that binding takes the `record-source` slot — no second-guessing.
2. **A plausibly matching operator-attached MCP is offered, never adopted.** If the session has
   an attached MCP whose tools look like a posting source, name it and ask — silence is not
   consent.
3. **The repo's own server.** List this repo's MCP tools and filter on tags containing
   `capability:record-source` / `capability:record-verifier` — the hand-wired board tools carry
   them. Match on the tag, never on a tool's name.
4. **Web research is the floor**, under the honesty rules below.

**Provenance is mandatory whatever bound:** the binding that produced a record is written into
that record's `source_url` and `evidence` — a Loxo-sourced JD and a web-scraped JD must never be
indistinguishable in the pool.

## The segments

The practice's market, per the scoping conversation (niche executive, not volume):

- **Technology leadership in healthcare and healthcare-adjacent**: CIO / CTO / Chief Data or
  Analytics Officer, VP+ data/analytics/enterprise-systems — providers, payers, life sciences,
  health tech, and companies *serving* healthcare (real-world data, pharma engagement, claims
  platforms).
- **Operating contexts, all live**: PE/VC portfolio companies (hypergrowth especially), corporates
  seeking fresh technology leadership (post-acquisition especially), consulting/advisory practice
  leadership with those flavors.
- Seniority floor: VP as posted; comp and title inflation are the recruiter's judgment, not a
  filter.

## The board APIs — always beat stale HTML

Verified the hard way (the Ashby lesson: HTML said open, the API said closed):

| Board | Endpoint |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` (add `?content=true` for descriptions) |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>` |
| Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
| Workday | the tenant's CXS endpoint: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` (POST, JSON body) |

A posting found anywhere else gets its company's board slug hunted and re-verified through the
API before it enters a sweep's results.

## Honesty rules

- **Only report postings you actually fetched.** A short honest list beats a padded one — never
  fill a quota with unverified links.
- **Board API beats stale HTML**, always. If only HTML exists, say so in the record's evidence
  and expect the verifier to be the tiebreaker.
- **Every structured field is sourced or null** — the JD input contract's rule; the sweep never
  invents `company_stage` from vibes (see `../recruiting-support/references/company-research-moves.md`).

## Formatting the survivors

One JSON per role per `../recruiting-support/references/jd-input-contract.md` — prose `mandate`
and `context` (rewritten, not bullet salad), structured fields evidence-backed, `retrieved` set
to today, requirements captured as gates when the posting states hard credentials. Validate every
file (`scripts/match.py validate`) before it touches `pool/`; the pool never receives an
unvalidated record.

## After the sweep

Report: how many segments swept, how many candidates found, how many survived verification, how
many conformed — and which bindings served each slot. Then recruiting-support takes over for
matching and judgment.
