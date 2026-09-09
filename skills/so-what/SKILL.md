---
name: so-what
description: Turn one (candidate, target-or-posting) pair into the thing the operator actually acts on — a card that shows the company, the role and the likely right person at zero credits, then the tier the practice's bindings allow (a draft plus a talk track by default). Use when the operator says "so what do I do with this", "who do I contact at this company", "write the outreach", "draft the approach", or when hiring-triggers, company-discovery or candidate-marketing hands over a pair that survived. Not for finding pairs (that is posted-demand, hiring-triggers and company-discovery), not for the buyer-facing brief (that is candidate-marketing), not for framing rules (those are role-brief's, consumed here and never rewritten).
capability_slots:
  - name: counterparty-source
    intent: answers who holds a decision title at one named company's domain, at zero credits
    cardinality: many
    required: true
  - name: record-source
    intent: re-reads the employer's own board so a card quotes the posting as it is today, not the cached title
    cardinality: many
    required: false
  - name: outreach-channel
    intent: creates a sequence inactive from an approved draft — the opt-in `sequence_inactive` tier only
    cardinality: many
    required: false
generated_from: hand-built 2026-09-08 (#23, wave 4). Implements spec §4.7 and §0 step 5 of the recruiting v2 spec, against the #31 ruling and the live paid Apollo key. The card's cells are references/card-shape.md; the fence and the branch table are scripts/pairs.py; the framing rules are ../role-brief/SKILL.md, inverted for a buyer by ../candidate-marketing/references/brief-shape.md, and neither is rewritten here.
---

# So what — the delivery layer

Every other motion produces a record. This one produces **the thing somebody does next**: one card
per surviving pair, in a fixed order, and then exactly as much action as this practice's bindings
already allow.

**The order is the design and it does not vary.** *Shown* first — the company, the role, the likely
right person — then *Acted upon*. A card that leads with the outreach has decided who to contact
before it has said why this company, which is how a practice ends up with a well-written email
about the wrong pair.

**The division of labor.** The tools say who holds a title at a domain and whether a posting is
still up. **You decide** whether this is the right seat for this person, what the *why now* sentence
is, what the uncomfortable fact is, and whether the pair is worth anybody's hour. A contact lookup
is mechanical. A card is not.

## Step 0 — the entry condition, and what this motion spends

**Who this runs for.** One (candidate, target-or-posting) pair that survived a motion — the fan-out
in spec §0 step 4. One card per pair, never one card per company: the same target in front of two
candidates is two cards, because the *why this company, for this candidate* sentence is the card.

**The default tier spends nothing.** Contact lookup is `counterparty-source`
(`vendor_people_search`), **0 credits**, per `connectors/apollo.connector.json`. It returns person
ids, titles and the employer, **no email and no phone**, with last names masked. Say the cost before
the first call and the measured balance after, per the outreach floors
(`../recruiting-support/SKILL.md`).

**The reveal is the one step that spends, and it is not reachable from here.**
`apollo_people_match` is not exposed by the connector declaration at all, so a card cannot acquire
an email or a phone even by mistake. This skill therefore states the reveal as **the recorded
judgment it would be** — the floor it runs under and the row it writes — and performs none. Opening
it is a deliberate change to `connectors/apollo.connector.json` and `bindings.json`, reviewed as its
own, never a config edit in passing.

**Never estimate a company fact to fill a cell.** `vendor_enrich` is 1 credit and exists; the
default card does not call it. A cell the target cannot support is written as the absence, which is
a research task and says so.

## The rest of the run, in order

1. **Which pairs may be shown at all** — run the fence (`scripts/pairs.py pairs`) before writing a
   word; it is the fence, not the judgment. `references/the-fence.md`.
2. **Shown: render the card** — `references/card-shape.md` is the authority for every cell and the
   three role branches. `references/rendering-the-card.md`.
3. **Acted upon: the tier** — which tiers are reachable is declared on disk; which are *chosen* is
   this skill's own statement of the owner's ruling, reported as a gap until it has a home.
   `references/the-tier.md`.
4. **The ledger** — every reveal, draft and float is one row, the day it happens, through
   `record.py` directly (`float.py` does not compose here). `references/the-ledger.md`.

## Honesty rules

- **Never show a target whose every event is `confirmed_by: null`**, however good the card would
  look — **except a kind whose `source-rules.md` row states no confirmation move is needed**
  (`agency_posting`'s `none_needed` token, #101): the event itself is the whole confirmation, and
  the fence names the row as the reason rather than hiding the strongest signal on file. Run the
  fence; do not carry either half of the rule in your head.
- **Never cite an unconfirmed event on a target that is otherwise eligible.** Name it as research.
- **Never present a cached field as current.** The target's structured fields are a snapshot as of
  `retrieved`; the board is re-read. **A `board: null` posting is shown too, labelled
  not-API-verifiable** (#102) — its `posting_id` is a stable URL, never a board id, and
  `check_posting_still_open` cannot re-read it.
- **Never infer warmth.** It is read from `relationships.jsonl` at render time; no bound tool's
  output is a warmth reading, and `cannot_check` is not `cold`.
- **Never write an email or a phone into a card before a recorded reveal row exists** — and today
  none can be acquired at all, because the reveal is not exposed.
- **Never name the candidate to anyone outside this practice without recorded consent**, in their
  own words, in `elicitation_notes`. Blind by default; a blind card says it is blind, so a reader
  cannot mistake the omission for a shortcoming.
- **Never estimate a comp number.** The plan's `comp_structure` says which facts the outreach must
  state; the candidate said it or it was **not asked**, and "not asked" is what gets written.
- **Never enrol and never send.** Creation is not enrolment; drafting is not sending.
- **Say what you did not check** — a title pass that returned nobody, a `requirements` gate the
  profile cannot answer, a category never elicited, a board you could not reach.

## Read next

- **`references/the-fence.md`** — read at step 1, before writing a word.
- **`references/card-shape.md`**, **`references/rendering-the-card.md`** — read at step 2.
- **`references/the-tier.md`** — read at step 3, before drafting or opening a tier.
- **`references/the-ledger.md`** — read at step 4, before the first `record.py` call.
- **`references/report.md`** — what to say after the run, before handing off to `coverage` and
  `search-init`.
