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

## Step 1 — which pairs may be shown at all

Run the fence before writing a word:

```
uv run --script skills/so-what/scripts/pairs.py pairs --profile profiles/<id>.json \
  --targets targets/ --relationships relationships.jsonl --contract contract.json
```

It answers three things and nothing else, and you read all three:

1. **May this target be shown.** A target whose every event is `confirmed_by: null` is **not
   shown** — written, kept, and a research task (`../hiring-triggers/references/target-contract.md`).
   A target past its `decays` date is **not** excluded outright: the decay suppresses the two
   branches whose claim is the event (`implied_seat`, `buyer_led`) and leaves `posting` alone,
   because a live board's freshness is answerable by re-reading it. **The contract states no decay
   fence at all** — `target-contract.md` states one hard fence (`confirmed_by: null`), and for
   `decays` it states value rules and a `verify.py` report. The scoping above is the reading this
   skill applies in the meantime; **the silence is a gap in the contract and is reported as one**,
   never resolved from inside a reader.
2. **Which events a card may cite.** The confirmed ones. An unconfirmed event on an otherwise
   eligible target comes back separately, and it is **named as research and never quoted as fact**.
3. **Which role branch serves this pair**, per category — see Step 2.

**The script is the fence; it is not the judgment.** It cannot tell you whether `confirmed_by` is
really the company's own surface, whether the entity is the right one, or whether the seat fits this
person. Read its verdict, then do that work yourself.

**A profile with no `category` has not been asked.** The script says so and reports every category's
branch rather than picking one — inferring a category from a title is the exact mistake
`../recruiting-support/references/categories.md` forbids. Say it on the card, name `search-init` as
what writes it, and render from every branch the target offers rather than guessing which one is his.

## Step 2 — Shown: render the card

**`references/card-shape.md` is the authority** — every cell, where it comes from, and the three
role branches. Read it before drafting. In one paragraph:

- **The company** — from the target's structured fields, each of them a **cache as of `retrieved`**
  and never presented as current — `target-contract.md`'s **Cached** row. **`warmth` is read from
  `relationships.jsonl` at render time and never stored** — its **Read, never stored** row; an empty file reads `cannot_check`, which is **not** `cold`.
- **The role**, off whichever branches the script returned:
  - **`posting`** — a live board. **Re-read it.** `postings_seen[].title` is a copy taken on
    `first_seen`; quote the board as it is today, with the date you read it.
  - **`implied_seat`** — no posting, so the hypothesised seat from `implied_seats[category]`
    verbatim, plus the sentence *why this company, for this candidate, given this trigger*.
  - **`buyer_led`** — the cell is empty and `buyers` is filled: the source rule stated a **buyer**
    where another category gets a seat. The reader is the buyer, not the company. Hand the longer
    document to `../candidate-marketing/SKILL.md`; this card carries the outreach and the talk track.
- **The likely right person, at 0 credits** — the title pass at the company's own domain, then the
  seniority widening pass when the title pass is thin. Say which pass produced each row. Where the
  target already carries `buyers[]`, that list is a **dated cache** filled at 0 credits — read it
  and say when it was taken, rather than re-searching for the sake of it.
- **Names verbatim, availability flags are not values.** Write `last_name_obfuscated` exactly as the
  surface returned it — `Christian He***m`. `has_email: true` and `has_direct_phone: "Yes"` say a
  reveal *could* return something. They are not values and they are not permission.

## Step 3 — Acted upon: the tier

**Which tiers are open is already declared** — read it off `bindings.json` and
`connectors/apollo.connector.json`, not off a config file this repository does not have:

| Tier | Default | What happens | How you know it is *reachable* |
|---|---|---|---|
| `draft` | **on** | a reasonable outreach draft about the candidate and *why now*, plus a phone talk track, plus the contacts above | needs no bound tool at all, which is why it is the default |
| `sequence_inactive` | off, opt-in | the approved draft becomes an Apollo sequence, **created inactive**; enrolment stays a separate confirmed act | `vendor_sequence_create` is `enabled: true`, free, and creates inactive |
| `send_as_operator` | off, deferred | a one-off email as the operator | `apollo_emailer_messages_send_now` carries `enabled: false` **with the reason on it** |

**Reachability is not the same as the practice's choice, and only one of the two is on disk.**
`bindings.json` and the connector declaration record what this practice *can* reach; §4.7 put the
tiers' on/off in `config.yaml`'s `so_what.tiers`, which this repository does not have. So **nothing
on disk records that `sequence_inactive` is off** — the Default column above is this skill's own
statement of the owner's §9 ruling, and it is the only place that ruling is written. Until it has a
home, treat `sequence_inactive` and `send_as_operator` as off unless the operator opens one in the
session and says so; **the missing home is reported as a gap**, never invented here.

**`draft` is the bar, in the owner's words: "a reasonable draft about the candidate and why now,
based on the right context."** Right context means the card above it — this company, this trigger,
this person, this reader. A draft that would serve any candidate at any company has failed before
anyone reads it.

**Refuse `send_as_operator` with the reason, never with a shrug.** It is *declared and off*, which
is a different fact from "this practice cannot send": the tier is opt-in and deferred to the
headless inbox/outbox work, and it needs a voice profile on file that does not exist (spec §9,
rulings 2 and 3). Say that. A caller is owed the difference.

**`sequence_inactive` is opt-in and stops where the floors stop.** Create inactive, never activate,
never enrol. Enrolment is `vendor_sequence_add_contacts`, it is irreversible once the first emails
dispatch, and it is confirmed by the operator every single time.

### The floors this tier sits on

The five outreach steps in `../recruiting-support/SKILL.md` are **floors on the act, not on the
tool**, and this skill adds tiers above them and never a floor of its own. In order, and none is
optional: draft first · inactive on creation · confirm before enrolling or activating · cost stated
before and measured after · **warmth stated, never inferred**.

### The reveal — declared here, performed nowhere

When the tier ruling opens it, a reveal runs under the cost floor and is a ledger row before it is
anything else:

- **Estimated cost stated before**, from the transform's own `cost` tag, and **actual measured
  after** — the meter's reading, not the number you expected.
- **No email and no phone appears in a card before that row exists.** That is the order: the row,
  then the value. Not the value, then the paperwork.
- The row's note carries both numbers. `references/card-shape.md` holds its exact shape.

## Step 4 — the ledger

**Every reveal, draft and float is one row in `judgments.jsonl`, through
`../recruiting-support/scripts/record.py`, the day it happens.** Never by hand, never later from
memory.

```
uv run --script skills/recruiting-support/scripts/record.py record \
  --ledger judgments.jsonl --candidate <profile id> --role <role side, below> \
  --judgment floated --unlisted --note "<act>: <what happened, and what did not>"
```

- **`--unlisted` is the honest state for a target-side pair**, and spec §4.7 calls for `--unlisted`-*style*
  honesty here: there is no role record to rank against, so the machine has **no** opinion, and the row
  records that rather than implying one.
- **The role side, read off the target — never re-derived.** Posting-led:
  `postings_seen[].pool_id` once the posting has graduated, and while it is still `null`, the
  board's own `postings_seen[].posting_id` with the note saying the pool id is not knowable yet.
  **Do not derive a pool id from the slug rule**: applying it is `posted-demand`'s job, a second
  unchecked implementation produces a join key that silently never joins, and `pool_id` is the
  field the contract declares for exactly this. Buyer-led: the target id, because the pair judged
  is (candidate, target) and there is no seat at that company.
- **`float.py float` is the practice's existing packager and it does not compose here.** It requires
  `--roles` and `--ranking`, and a target-side pair has neither — there is no pool record and
  nothing ranked it. That is why this motion records through `record.py` directly, which is the
  same write path `float.py` itself uses.
- **The note opens with the act** — `reveal:`, `draft:`, `float:` — and a reveal's note carries the
  estimated and the actual cost. `record.py`'s judgment vocabulary is closed at four words and none
  of them is "revealed" or "drafted", so the note is what tells the three apart.
- **A row is written for what happened, not for what the tier could have done.** A run that drafted
  and sent nothing writes a `draft:` row and no others, and the absence of a `reveal:` row is the
  proof that nothing was revealed.

## Honesty rules

- **Never show a target whose every event is `confirmed_by: null`**, however good the card would
  look. Run the fence; do not carry the rule in your head.
- **Never cite an unconfirmed event on a target that is otherwise eligible.** Name it as research.
- **Never present a cached field as current.** The target's structured fields are a snapshot as of
  `retrieved`; the board is re-read.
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

## After the run — the report

1. **The pair**: candidate, target, and which motion handed it over.
2. **The fence**: how many targets were eligible of how many on file, and **every exclusion by
   name** with its reason.
3. **The branch** the role cell came off, and for a `posting` the date you re-read the board.
4. **The contact passes**: the titles tried, which pass found each row, and the firms or domains
   that returned nothing — an empty result is a finding, not a blank.
5. **Credits: stated before, measured after.** The default tier's number is zero, and it is
   reported as a measurement rather than a claim.
6. **The tier that ran**, what it produced, and what it deliberately did not — including
   `send_as_operator` refused with its reason where the operator asked for it.
7. **The ledger rows written**, quoted, and the rows *not* written and why.

Then `coverage` reads whether the window turned up what this practice expected, and `search-init`
re-plans.
