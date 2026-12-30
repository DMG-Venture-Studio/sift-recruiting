---
name: candidate-marketing
description: Run the supply-led motion — build the buyer list free, stash it on the target, write a blind brief for one buyer. Use when a package is above any posting, nobody posts the seat, or coverage reads NOTHING_POSTED. Not for existing seats → posted-demand; not for a candidate brief → role-brief.
capability_slots:
  - name: counterparty-source
    intent: answers who holds a decision title at one named firm's domain, at zero credits
    cardinality: many
    required: false
  - name: record-enrichment
    intent: resolves a sponsor or firm named in a release to its canonical domain, free
    cardinality: one
    required: false
generated_from: hand-built
---

# Candidate marketing — the demand nobody posted

Every other motion asks *which seat exists*. This one asks **who would want this person**, and
creates the demand by showing them.

**It runs for every category**, and the category configures the buyers
(`../recruiting-support/references/categories.md`): short and local for an `ic`, the whole sponsor
side for an `over_market_executive`. Running it turns "nobody is posting" from an assumption into a
result. The tools find who holds a title at a domain; **you decide** whether that person is the
buyer, what this candidate is worth to them, and what the uncomfortable fact is.
`why:` `docs/decisions/2026-09-22-candidate-marketing-rulings.md`

## Step 0 — the entry condition, and what this motion spends

Call `resolve_bindings(tools=<your own tool list>)` before any call that sources or enriches, show
the operator its table, and confirm any row that spends.

**Who this runs for.** A profile whose `category` contains `over_market_executive`, or that
elicited as open to it in the candidate's own words in `elicitation_notes`, never inferred from a
title; and the other three categories with their shorter lists. No `category` means not asked: run
the playbook's category step.

**This motion spends nothing.** Its only vendor call is `counterparty-source`, people-search by
title at a named domain, 0 credits: person ids and employer, no email or phone. State the cost
before and the balance after. **It never calls the reveal**, which is gated and
belongs to `so-what`'s card step alone.

**Blind by default.** The brief describes the candidate and does not name them unless the
candidate said it may, recorded in `elicitation_notes` in their words.

## The run, in order

1. **Read the plan** — which buyer classes, which comp facts. `references/reading-the-plan.md`;
   the classes are `references/buyer-classes.md`.
2. **Read the targets** — which hand off a buyer, read strictly off the source-rules cell for the
   category. When nothing on file is buyer-bearing, write nothing and propose `hiring-triggers` by
   name. `references/reading-the-targets.md`.
3. **Build the buyer list** — resolve the firm's domain, search by title at zero credits.
   `references/building-the-buyer-list.md`, `references/buyer-search.md`.
4. **Stash the buyers on the target**, then re-stamp the lock. `references/stashing-buyers.md`.
5. **Write the brief** — `references/brief-shape.md` and `references/brief-shape-rules-4-6.md`
   are the authority; `references/writing-the-brief.md`; `references/brief-self-review.md` before
   it goes out.

## Honesty rules

- **Never name the candidate to a buyer without recorded consent.**
- **Never write a claim about the candidate that does not trace to their profile or a recorded
  conversation.**
- **Never surface a target whose `confirmed_by` is null**, however good its buyer list looks.
- **Never invent a buyer for a target whose row states none.** Report the gap.
- **Never estimate a comp number.** The candidate said it or it was not asked.
- **Never spend a credit here.** A step that would spend belongs somewhere else.
- **Never reveal, never enrol, never send.**
- **Say what you did not check** — a firm with no hit, a title set that returned nothing, a stale
  plan.

`references/report.md` is what to say after the run, before handing off to `so-what`.
