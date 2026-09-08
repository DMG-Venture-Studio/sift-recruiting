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

**Who this runs for.** A profile whose `category` contains `over_market_executive`, or any profile
that **elicited as open to it** — recorded in `elicitation_notes` in the candidate's own words, never
inferred from a title (`../recruiting-support/references/categories.md`). It also runs for the other
three categories with their own, shorter buyer lists. A profile with no `category` has not been
asked: run the playbook's category step first, and say so rather than guessing one.

**This motion spends nothing.** The only vendor call is people-search by title at a named domain —
`counterparty-source`, **0 credits**, per `connectors/apollo.connector.json`'s
`apollo_mixed_people_api_search` transform. It returns person ids and the employer, **no email and no
phone**, and last names come back masked. Say the cost before the first call and the balance after,
per the outreach floors (`../recruiting-support/SKILL.md`).

**The reveal is not reachable from here at all.** `apollo_people_match` is not exposed by the
connector declaration, so an enrichment that would turn a person into a contact cannot be called even
by mistake. When `so-what`'s tier ruling opens it, it is added there deliberately and reviewed as its
own change — not worked around here.

**Blind by default** (spec §4.5). The brief describes the candidate and does **not** name them unless
the candidate has said it may, recorded in `elicitation_notes` in their words. Naming a person to a
buyer they have not agreed to be shown to is the one irreversible act in this motion, and it happens
before any tool is involved.

## Step 1 — read the plan: which buyer classes, and which comp facts

Two blocks off the candidate's `search_plan.candidate_marketing`
(`../recruiting-support/references/candidate-profile-contract.md`):

| Block | What it decides |
|---|---|
| `buyers` | Which of the eight classes this candidate's brief is aimed at. The vocabulary and what each class decides: `references/buyer-classes.md`. |
| `comp_structure` | Which comp facts the brief **must state** — `cash_floor_stated`, `equity_appetite_stated`. |

And one answer that is not on the plan at all: the playbook asks every executive whether they want to
**run it or govern it**, and records it in `elicitation_notes`. It re-weights which classes lead — the
table is in `references/buyer-classes.md`. Read it before ordering the list, and where the answer was
not asked, say so rather than assuming they want to operate.

**`comp_structure` is not decoration and it is not optional.** An over-market executive's whole
problem is that the number is above the market's posted range, so a brief that omits it wastes the
buyer's hour and the candidate's. Each flag it sets true is a fact the brief states with its
provenance — the candidate's own words — or explicitly reports as **not asked**, which is a research
task and says so. Never estimate one.

A profile marked `elicited` with no `search_plan` is what makes `search-init` run; a plan whose
`written` predates the `elicited` date is stale by name. Say which you got.

## Step 2 — read the targets: which ones hand off a buyer

Read `targets/*.json` and keep the ones whose events name a buyer for **this candidate's category**.

**Where the hand-off is stated, and why it is not `implied_seats`.** A `growth_round` target's
`implied_seats.over_market_executive` is `[]` — and that empty list is this motion's entry point, not
a gap. The row states a *buyer* in that cell rather than a seat, so the target carries the hand-off in
`buyers[].why` instead (`../hiring-triggers/references/target-contract.md`). A reader that built a
card from `implied_seats[category]` alone would silently drop the pair; you read `buyers` and the
row's cell together.

**Buyer-bearing is read off `source-rules.md`'s cell for the category, never assumed from the kind** —
and which kinds carry a cell, which carry none, and what to do in each case is the `seeded by` column
and the gap section of `references/buyer-classes.md`. Read them there. Where the two tables disagree
this skill reads what each says and resolves nothing, and every crossing is named in that section
rather than settled here.

**An unconfirmed target's buyers may be filled and may never be named in a brief.** `confirmed_by:
null` is a research state (`../hiring-triggers/SKILL.md`'s honesty rules): filling `buyers` is
research and costs nothing; showing that buyer to anyone is what the rule forbids. Both halves hold at
once — fill it, and keep it out of the brief.

**When nothing on file is buyer-bearing** (AC-2): say so plainly, **write nothing**, and propose the
trigger motion by name — `hiring-triggers` over the financing feeds and Form D
(`newswire_fetch(['globenewswire/financing','prn/financing','prn/vc'])`, `edgar_search(query="form_d")`).
A bench holding only an `exec_departure` target and a `discovery` target is exactly this case. Do not
manufacture a buyer from a target that names none.

## Step 3 — build the buyer list

For each buyer-bearing target, resolve the firm and ask who holds the deciding title there.

1. **Resolve the firm's domain.** From the release itself first — it is free and it is the surface
   the event already cites. Only when the release does not yield one, `vendor_org_lookup` (free).
   Never `vendor_enrich` for this: 1 credit to learn a domain the press already printed.
2. **Search by title at that domain**, `counterparty-source`, 0 credits. The title set per class is
   `references/buyer-classes.md` — read it there, do not improvise titles at the keyboard.
3. **Widen by seniority when the title pass is thin.** A title pass at a small firm returns one or
   two people; the same domain by seniority returns the bench. Both are the same free endpoint. Say
   which pass produced each row.

**Read what comes back honestly.** The free surface returns `first_name`, a masked
`last_name_obfuscated`, `title`, an `id`, and **availability flags** — `has_email`, `has_direct_phone`.
Those flags say a reveal *could* return a value. **They are not values and they are not permission**:
nothing here has an email or a phone, and this connector cannot get one.

**A firm with no hit is a finding, not a blank.** Say the firm, the titles tried, and the domain — a
sponsor whose talent lead is not in the vendor's index still exists, and that is a research task, not
an absence of a buyer.

## Step 4 — stash the buyers on the target

Write `buyers[]` per `../hiring-triggers/references/target-contract.md`: `{name, title, apollo_id,
why}`, and re-read the record against that contract by eye before saving.

- **`name` is written verbatim as the free surface returned it, masking included** — `"Dan Wi***s"`.
  A masked name is not a resolved one, and writing it unmasked-looking is the kind of quiet
  fabrication this practice does not do. `apollo_id` is the durable locator; resolving the name is a
  reveal, which is not exposed.
- **`why` is this record's own judgment and it is owned.** Which class this person is, which event
  seeded them, and what makes them the decider — not re-fetchable, so it is written once and
  carefully.
- **`name`, `title` and `apollo_id` are a dated cache.** Delete them and the same free search at the
  same domain returns them; people change seats, so writing them refreshes `retrieved` on the target
  and nothing presents them as current afterwards.
- **Where that line is drawn is the contract's call, not this skill's**
  (`../hiring-triggers/references/target-contract.md` — a writer inherits the line rather than
  re-deciding it). **And the contract is currently silent about two of these three fields**: its
  owned/cached table places `buyers[].why` under Owned and places `name`, `title` and `apollo_id` in
  neither column. The reading above is what this motion applies in the meantime; **the silence is a
  gap in the contract and is reported as one**, never resolved from inside a writer.
- **A target that already carries a seeded `buyers` row is filled, never duplicated.** The seed is
  `{name: null, title: "talent or operating partner, <firm>", apollo_id: null, why: "..."}` — match on
  the firm named in `title`, fill `name` and `apollo_id`, and **keep the seed's `why`**, extending it
  rather than replacing it. Two rows for one person splits the reasoning in half.
- **No contact detail ever reaches this file.** `tools/check_targets.py` walks every string leaf for
  an email or phone shape and reds by name; that check is the floor, not the standard.

Then re-stamp the lock: `uv run --script tools/relock.py --refresh`, which also runs the target
checker. Both must exit 0.

## Step 5 — write the brief

**`references/brief-shape.md` is the authority** — `role-brief`'s six framing rules inverted, element
by element, with the provenance rule per claim and the self-review pass to run before delivering.
Read it before drafting a word.

**No brief has been written from these rules yet, and that file says so in its closing section.**
`role-brief` earns its rules from one real document; this skill has none, because the fixture profile
its acceptance run needs is elicited by the owner and does not exist. The rules are stated against the
profile contract and the parent skill's real example. Know that going in — you are the first reader,
not the second. The four things it will not let you skip:

1. **One named reader and one decision.** Sean Im, Operating Partner at Delta-v Capital — not "the
   sponsor". The decision is always the same one and it is small on purpose: *take a call about this
   person.* Not hire, not interview, not open a search.
2. **A thesis about the candidate, not the market.** The one fact no line of their history shows,
   converted into the buyer's first move.
3. **The uncomfortable fact, unburied** — and for an over-market executive it is usually the number.
   State it in the same paragraph and the same register as the recommendation.
4. **Provenance on every claim** (AC-3). A claim about the candidate cites their profile field or the
   conversation that produced it; a claim about the buyer's side cites the target's own evidence. A
   claim that can source neither is not written — it becomes an explicit question for the reader.

**The brief is a document, not a record.** Nothing writes it into a store, the same way `role-brief`
writes nothing: layout and delivery are a separate concern, chosen per hand-off. What persists from
this motion is `buyers[]` on the target and, once the buyer answers, a row in the ledger through
`record.py`.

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

## After the run — the report

1. **Who this ran for**: the candidate, their category, whether `over_market_executive` was elicited
   or read off the plan, and whether naming is permitted.
2. **The buyer classes the plan named**, and which of them any target on file could seat.
3. **Targets read, and which were buyer-bearing** — with the ones excluded for stating no buyer for
   this category named, so `source-rules.md` gains a cell or an explicit decision not to have one.
4. **The buyer list**: per firm, the titles searched, the pass that found each row, and the firms that
   returned nothing.
5. **Targets whose `confirmed_by` is null**, named — filled, and deliberately absent from the brief.
6. **Credits: stated before, measured after.** This motion's number is zero, and it is reported as a
   measurement, not as a claim.
7. **The brief**, plus one line of what it rests on: the elicitation date, the target evidence behind
   the buyer's own side, and anything the reader was asked to settle themselves.

Then `so-what` takes the pair and the floors decide what may be sent; `coverage` reads whether the
window turned up what this practice expected.
