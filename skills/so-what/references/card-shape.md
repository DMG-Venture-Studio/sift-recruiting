# The card — every cell, where it comes from, and what may not be in it

Spec §4.7 fixes the order and this file fixes the cells. Read it before rendering a word.

`../../role-brief/SKILL.md` holds the six framing rules and
`../../candidate-marketing/references/brief-shape.md` holds their inversion for a buyer. **Neither
is rewritten here.** What this file adds is the cell table, the three role branches, and the
reveal's floor.

## Shown — the cells, in order

### 1. The company

| Cell | Source | Rule |
|---|---|---|
| what it is | the target's own `evidence[].note` and the company's surface | Never a sentence about the company that no evidence row supports. |
| size, stage, sector, type | `company_stage`, `sector`, `company_type` | A **cache as of `retrieved`** — `target-contract.md`'s **Cached** row. Print the date beside it; never present it as current. A null field is written as the absence and is a research task. |
| funding | the confirmed event, or the company's own surface | A company with no round says so — "no round; a segment of its parent" is a cell, not a blank. **`org.enrich_by_domain` is not in the consumer's part today** and would not fill it on the default tier regardless: that is 1 credit for a cell the target already carries or honestly lacks. |
| URL | `domain` | |
| **warmth** | **`relationships.jsonl`, read at render time** — `target-contract.md`'s **Read, never stored** row | **Never stored, never inferred, never read off a bound tool's output.** An entity with no line reads `cannot_check` — which is *not* `cold`. A `warm` reading always carries the `basis` the person wrote. **Later lines win**, so a re-stated relationship is the current one. |
| | a buyer row's warmth is looked up by the buyer's `firm` — the entity ↔ company join `../../recruiting-support/references/relationships-contract.md` states — never by parsing the title (#73, #77) | |
| | **and floor 5 is about the *audience*, not this company** | On a `posting` branch they are the same entity. On **`buyer_led` they are not**: the audience is the buyer's *firm*, so read that firm's warmth by name. The target contract carries no structured firm field on a `buyers` row — the firm sits inside `title` — so `pairs.py` will not guess one, and neither may you. |

### 2. The role — four branches, and a target can serve more than one

`scripts/pairs.py` returns every branch that applies rather than the first that matches, because
`target-contract.md` says in as many words that a reader building the card from
`implied_seats[category]` alone would silently drop the buyer-led pair.

| Branch | Fires when | The role cell is |
|---|---|---|
| **`posting`** | the target has a `board` and `postings_seen` | **The JD, re-read.** `postings_seen[].title` is a copy taken on `first_seen` and may be stale — quote the board as of the date you read it, with the req id, and say that date. Its `mandate` and `context` are the cell; its `requirements` are the gates nothing marks, read off the record and stated. |
| **`posting`** with `board: null` | postings seen on the company's own page | **Shown, labelled `unverifiable_url`** — the locator is the posting's URL, no API re-verifies it, and the operator re-reads the page before the card goes out (#102) |
| **`implied_seat`** | `implied_seats[category]` is non-empty | **The hypothesised seat, in the source rule's own words, verbatim** — plus the *why* sentence below. Never paraphrase the cell into something more confident than the rule said. |
| **`buyer_led`** | `implied_seats[category]` is **empty** and `buyers[]` is filled | **No seat at this company.** The source rule stated a *buyer* where another category gets a seat, and the hand-off is in `buyers[].why`. The reader becomes the buyer; the document becomes `candidate-marketing`'s brief, and this card carries the outreach to that buyer. |
| **`pool_record`** | the pair is `(candidate, pool record)` rather than `(candidate, target)` — spec §4.7's other input, `scripts/pairs.py --pool` (#74) | **The job's own `mandate` and `context`, verbatim**, in place of a hypothesised seat — there is nothing to hypothesise, the pool record already is the posting. The company cell comes from the posting's own employer (the record's `company`, `company_type`, `company_stage`, `sector` — a cache as of `retrieved`, `jd-input-contract.md`'s **Cached** row now that #123 declares it, same rule as every company cell). No `confirmed_by` fence applies: `poster: agency` never reaches `pool/` at all (`jd-input-contract.md`), so a record on file already cleared that gate. The ledger row's role side is the record's own `id`. |

**Neither, and no buyers** — no card. Say the pair produced none and why: that sentence is the
finding, and it is what `coverage` reads.

### 3. *Why this company, for this candidate, given this trigger* — the sentence the card exists for

Three clauses, and each one cites (rule 4 of both parent skills, and it does not soften here):

1. **Why this company** — whichever the branch rests on, and they are not interchangeable. On
   `implied_seat` / `buyer_led`: the confirmed event, citing `events[].url` and its `confirmed_by`.
   On `posting`: **the live posting itself**, citing the req and the date you re-read the board —
   the posting *is* the evidence, which is why the branch needs no event. Where the target is
   `origin: discovery`, `discovery_key.evidence[].url` is what put it on file, and it supports that
   key's claim only — never a claim about timing. Name the `kind` in the sentence: "they run this
   stack" and "they operate in this segment" are different strengths of claim, and a reader who is
   not told which one cannot weigh it.
2. **For this candidate** — cites `profiles/<id>.json#narrative`, a `preferences[n].answer_literal`
   (their own words), or `elicitation_notes.<key>`, with the `elicited` date.
3. **Given this trigger** — what the event implies about *timing*. A round funds seats within
   months; a departure opens one now; a discovery target implies nothing about timing and the
   sentence says so rather than manufacturing urgency.

**A clause that can cite neither side is not written.** It becomes an explicit question on the
card — the parent skills turn their gaps into instructions, and so does this one.

**The uncomfortable fact goes in this paragraph**, same voice, unburied. Not a footnote, not a
"considerations" block, not softened. A card with none has probably buried one: name the weakest
thing about the strongest claim before you deliver.

### 4. The likely right person — at 0 credits, and only ever at 0 credits

**No tool fills `counterparty-source`? The card still ships.** Write the title that would decide and
"person not looked up — no counterparty lookup connected", and address the draft to that title.
Never guess a name, and never lift one from the event.

**Never a name lifted from the target's own events** — a filing's officers or a release's departing
executive are that event's context, not this cell's source (ruled 2026-09-09, #131). The person here
always comes from the counterparty lookup the connector note states, scoped
by the profile's category: an `ic` seat searches for the hiring manager or the function's VP, a
`functional_leader` seat searches for the executive it reports to, an `executive` seat searches for
the CEO or the board.

| Cell | Rule |
|---|---|
| name | **`last_name_obfuscated` verbatim, masking included** — `Christian He***m`. A masked name is not a resolved one, and writing it unmasked-looking is quiet fabrication. |
| title, seniority | as returned. |
| `counterparty_id` | the durable locator, and the only thing that survives someone changing seats. |
| which pass found them | the **title pass** at the domain, or the **seniority widening pass** when the title pass came back thin. Both are the same free endpoint; say which, because a row from the widening pass is a candidate for being the decider and a row from the title pass is closer to being one. |
| `has_email` / `has_direct_phone` | **availability flags. Not values, and not permission.** They say a reveal *could* return something — the reveal itself is `person.reveal_contact`, gated and capped, below. |

**A domain with no hit is a finding, not a blank.** Say the domain, the titles tried, and the pass —
a company whose analytics lead is not in the connector's index still has one.

**Where the target already carries `buyers[]`**, that list was filled at 0 credits and is a **dated
cache**: read it, say when it was taken, and do not re-search for the sake of it.

## Continued in

- `references/card-acted-upon.md` — the seam between card and brief, the draft and the talk track, and the reveal's floor and row
- `references/card-self-review.md` — the self-review pass, error handling, and why there is no worked example
