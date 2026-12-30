---
name: so-what
description: Turn one candidate-and-target pair into the card the operator acts on, then the tier the bindings allow. Use when asked "so what do I do with this", who to contact, or to draft the approach. Not for finding pairs → the sourcing motions; not for the buyer brief → candidate-marketing.
capability_slots:
  - name: counterparty-source
    intent: answers who holds a decision title at one named company's domain, at zero credits
    cardinality: many
    required: false
  - name: record-source
    intent: re-reads the employer's own board so a card quotes the posting as it is today, not the cached title
    cardinality: many
    required: false
  - name: outreach-channel
    intent: creates a sequence from an approved draft and, behind the consumer's gate, runs or sends it — the `sequence_create_and_run` and `send_via_email_cc` tiers, both off until turned on in `practice.json`
    cardinality: many
    required: false
  - name: record-enrichment
    intent: reveals the likely right person's email and phone from an already-found counterparty, behind the consumer's gate and `practice.json`'s per-session cap
    cardinality: many
    required: false
generated_from: hand-built
---

# So what — the delivery layer

Every other motion produces a record; this one produces **the thing somebody does next**: one card
per surviving pair, in a fixed order, then as much action as this practice's bindings allow.

**The order does not vary.** *Shown* first — the company, the role, the likely right person — then
*Acted upon*. A card that leads with the outreach has decided who to contact before it has said why
this company. The tools say who holds a title; **you decide** whether this is the right seat, the *why now*
sentence, the uncomfortable fact, and whether
the pair is worth anybody's hour.
`why:` `docs/decisions/2026-09-22-so-what-rulings.md`

## Step 0 — the entry condition, and what this motion spends

**One (candidate, target-or-posting) pair that survived a motion.** One card per pair, never per
company.

**The default tier spends nothing.** Contact lookup is `counterparty-source`, 0 credits: person
ids, titles and employer, no email and no phone. State the cost before and the measured balance after (`../recruiting-support/SKILL.md`'s outreach floors).

**The reveal is the one step that spends, under a gate and a cap, never by default.** A card
acquires an email or phone only after the consumer's gate says go, the actual cost is measured, and
the row lands first. `practice.json`'s `reveal.per_session_cap` refuses further reveals by name.

**Never estimate a company fact to fill a cell**; an unsupported cell is written as the absence.

## The run, in order

1. **The fence** — `scripts/pairs.py pairs` (`--pool pool/<candidate>/` to include postings) before writing a
   word. `references/the-fence.md`.
2. **Shown: render the card** — `references/card-shape.md` for every cell and the three role
   branches; `references/rendering-the-card.md`; then `references/card-self-review.md`.
3. **Acted upon: the tier** — reachable tiers are the connector's declaration; chosen tiers are
   `practice.json`, read fresh, refused by name when missing or off. `references/the-tier.md`,
   `references/card-acted-upon.md`.
4. **The record** — every reveal, draft and float goes in the run report (`references/report.md`)
   with the reveal's estimated and actual cost, and into the practice's pipeline store; nothing
   here records it.

## Honesty rules

- **Never show a target whose every event is `confirmed_by: null`** — except a kind whose
  source-rules row states `none_needed`, where the event is the whole confirmation. Run the fence.
- **Never cite an unconfirmed event**; name it as research.
- **Never present a cached field as current.** Structured fields are as of `retrieved`; the board
  is re-read. A `board: null` posting is shown too, labelled not-API-verifiable.
- **Never infer warmth.** It is read from `relationships.jsonl`; `cannot_check` is not `cold`.
- **Never write an email or phone into a card before a recorded reveal row exists.**
- **Never name the candidate without recorded consent** in `elicitation_notes`; a blind card says
  it is blind.
- **Never estimate a comp number.** The candidate said it or it was not asked.
- **Never enrol and never send.** Creation is not enrolment; drafting is not sending.
- **Say what you did not check** — an empty title pass, a `requirements` gate the profile cannot
  answer, an unreached board.
