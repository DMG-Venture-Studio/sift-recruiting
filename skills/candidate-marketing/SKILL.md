---
name: candidate-marketing
description: Run the supply-led motion — read which buyer classes this candidate's plan names, read the targets whose event kind hands off a buyer, build the buyer list through counterparty-source at zero credits, stash it on the target, and deliver a candidate brief written for one named buyer making one decision. Use when a candidate's package is above what any posting will state, when the operator says "nobody is posting this seat", "who would want this person", or "market this candidate", or when coverage reports NOTHING_POSTED. Not for finding seats that already exist — that is posted-demand and hiring-triggers; not for briefing a candidate on roles — that is role-brief, whose six framing rules this motion inverts.
capability_slots:
  - name: counterparty-source
    intent: answers who holds a decision title at one named firm's domain, at zero credits
    cardinality: many
    required: true
  - name: record-enrichment
    intent: resolves a sponsor or firm named in a release to its canonical domain, free
    cardinality: one
    required: false
generated_from: hand-built 2026-09-07 (#21, wave 4). Implements spec §4.5 of the recruiting v2 spec, against the #31 ruling and the live paid Apollo key. The framing rules it inverts are ../role-brief/SKILL.md; the buyer classes are references/buyer-classes.md; the deliverable's shape is references/brief-shape.md.
---

# Candidate marketing — the demand nobody posted

Every other motion asks *which seat exists*. This one asks **who would want this person**, and then
creates the demand by showing them. It is the only motion whose deliverable is a document rather
than a record, and the only one whose reader is outside this practice.

**The motion runs for every category**, and the category configures who the buyers are
(`../recruiting-support/references/categories.md`). For an `ic` the list is short and local — the
hiring manager at a stack-matched discovery target. For an `over_market_executive` it is the whole
sponsor side, because their package is above what any posting will state and no posting will ever
name the seat. Running it is what turns "nobody is posting" from an assumption into a result.

**The division of labor.** The tools find who holds a title at a domain; **you decide** whether that
person is the buyer, what this candidate is worth to them, and what the uncomfortable fact is. A
buyer list is mechanical. A brief is not, and a brief assembled without judgment is a résumé with a
cover note.

## Step 0 — the entry condition, and what this motion spends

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


**Who this runs for.** A profile whose `category` contains `over_market_executive`, or any profile
that **elicited as open to it** — recorded in `elicitation_notes` in the candidate's own words, never
inferred from a title (`../recruiting-support/references/categories.md`). It also runs for the other
three categories with their own, shorter buyer lists. A profile with no `category` has not been
asked: run the playbook's category step first, and say so rather than guessing one.

**This motion spends nothing.** The only vendor call is people-search by title at a named domain —
`counterparty-source`, **0 credits**, `apollo_people_search` per
`connectors/apollo.connector.json`. It returns person ids and the employer, **no email and no
phone**, and last names come back masked. Say the cost before the first call and the balance after,
per the outreach floors (`../recruiting-support/SKILL.md`).

**This motion does not call the reveal.** `apollo_people_enrich` is declared and gated, with the
approval hold, since the owner's ruling of 2026-09-09 (#130) — see
`../recruiting-service/references/apollo-toolset.md`'s per-motion note — but an outreach draft to a
buyer does not need it, and the buyer-facing brief is not the card. Nothing here calls it even by
mistake; only `so-what`'s card step reaches for the reveal, deliberately, under its own gate.

**Blind by default** (spec §4.5). The brief describes the candidate and does **not** name them unless
the candidate has said it may, recorded in `elicitation_notes` in their words. Naming a person to a
buyer they have not agreed to be shown to is the one irreversible act in this motion, and it happens
before any tool is involved.

## The rest of the run, in order

1. **Read the plan** — which buyer classes, and which comp facts. `references/reading-the-plan.md`.
2. **Read the targets** — which ones hand off a buyer, read strictly off `source-rules.md`'s cell for
   the category, never assumed from the kind. When nothing on file is buyer-bearing, write nothing
   and propose `hiring-triggers` by name. `references/reading-the-targets.md`.
3. **Build the buyer list** — resolve the firm's domain, then search by title at zero credits.
   `references/building-the-buyer-list.md`.
4. **Stash the buyers on the target**, then re-stamp the lock (`uv run --script tools/relock.py
   --refresh`) before moving on. `references/stashing-buyers.md`.
5. **Write the brief** — `references/brief-shape.md` is the authority; read it before drafting a
   word. `references/writing-the-brief.md`.

## Honesty rules

- **Never name the candidate to a buyer without recorded consent.** Blind by default; the consent is
  the candidate's own words in `elicitation_notes`.
- **Never write a claim about the candidate that does not trace to their profile or a recorded
  conversation.** An elicited practice that fabricates the elicitation at the deliverable has fabricated
  the whole thing.
- **Never surface a target whose `confirmed_by` is null**, however good its buyer list looks.
- **Never invent a buyer for a target whose row states none.** Report the gap.
- **Never estimate a comp number.** `comp_structure` says which to state; the candidate said it or it
  was not asked, and "not asked" is what you write.
- **Never spend a credit in this motion.** Everything here is free, and a step that would spend is a
  step that belongs somewhere else.
- **Never reveal, never enrol, never send.** The reveal is not exposed; sequences are `so-what`'s
  floors and a separate confirmed act.
- **Say what you did not check** — a firm with no hit, a title set that returned nothing, a plan you
  read stale.

## Read next

- **`references/buyer-classes.md`** — the eight buyer classes, their titles, the operate-vs-govern
  re-weighting, and the `seeded by` gap section. Read before Step 1.
- **`references/reading-the-plan.md`**, **`references/reading-the-targets.md`**,
  **`references/building-the-buyer-list.md`**, **`references/stashing-buyers.md`** — read each in
  order, as its step comes up.
- **`references/brief-shape.md`** and **`references/writing-the-brief.md`** — read before Step 5.
- **`references/report.md`** — what to say after the run, before handing off to `so-what`.
