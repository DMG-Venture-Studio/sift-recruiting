# The card — every cell, where it comes from, and what may not be in it

Spec §4.7 fixes the order and this file fixes the cells. Read it before rendering a word.

`../../role-brief/SKILL.md` holds the six framing rules and
`../../candidate-marketing/references/brief-shape.md` holds their inversion for a buyer. **Neither
is rewritten here.** What this file adds is the cell table, the three role branches, and the
reveal's floor.

## Two documents, two readers — the seam that keeps the card honest

| | reader | the one decision | length |
|---|---|---|---|
| **the card** | **the operator** — the recruiter holding the bench | *act on this pair, or not* | short enough to read in a minute |
| **the draft + talk track** | **the counterparty** — the hiring manager or the buyer | *take a call about this person* | the draft is an email; the track is 90 seconds |

They are written in one pass and they are not the same document. The card may say "the title reads
a level under his last seat"; the draft says it to the person who wrote the title. Collapsing them
is how a practice sends the operator's private read to the counterparty.

**The longer buyer-facing brief is not this skill's** — it is `candidate-marketing`'s, and a
buyer-led card hands off to it rather than duplicating it.

## Shown — the cells, in order

### 1. The company

| Cell | Source | Rule |
|---|---|---|
| what it is | the target's own `evidence[].note` and the company's surface | Never a sentence about the company that no evidence row supports. |
| size, stage, sector, type | `company_stage`, `sector`, `company_type` | A **cache as of `retrieved`** — `target-contract.md`'s **Cached** row. Print the date beside it; never present it as current. A null field is written as the absence and is a research task. |
| funding | the confirmed event, or the company's own surface | A company with no round says so — "no round; a segment of its parent" is a cell, not a blank. **`apollo_enrich` is not in the consumer's part today** and would not fill it on the default tier regardless: that is 1 credit for a cell the target already carries or honestly lacks. |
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

**Never a name lifted from the target's own events** — a filing's officers or a release's departing
executive are that event's context, not this cell's source (ruled 2026-09-09, #131). The person here
always comes from the Apollo lookup `../../hiring-triggers/references/apollo-fit.md` states, scoped
by the profile's category: an `ic` seat searches for the hiring manager or the function's VP, a
`functional_leader` seat searches for the executive it reports to, an `executive` seat searches for
the CEO or the board.

| Cell | Rule |
|---|---|
| name | **`last_name_obfuscated` verbatim, masking included** — `Christian He***m`. A masked name is not a resolved one, and writing it unmasked-looking is quiet fabrication. |
| title, seniority | as returned. |
| `apollo_id` | the durable locator, and the only thing that survives someone changing seats. |
| which pass found them | the **title pass** at the domain, or the **seniority widening pass** when the title pass came back thin. Both are the same free endpoint; say which, because a row from the widening pass is a candidate for being the decider and a row from the title pass is closer to being one. |
| `has_email` / `has_direct_phone` | **availability flags. Not values, and not permission.** They say a reveal *could* return something — the reveal itself is `apollo_people_enrich`, gated and capped, below. |

**A domain with no hit is a finding, not a blank.** Say the domain, the titles tried, and the pass —
a company whose analytics lead is not in Apollo's index still has one.

**Where the target already carries `buyers[]`**, that list was filled at 0 credits and is a **dated
cache**: read it, say when it was taken, and do not re-search for the sake of it.

## Acted upon — the draft and the talk track

`role-brief`'s six rules, pointed at this reader, **one to one and in its order** — the mapping
`brief-shape.md` uses, for the same reason: a rule that quietly loses its slot stops being audited.

| `role-brief` rule | pointed at this reader |
|---|---|
| **1. Open with the thesis** — the fact no single row shows | **Open on the reader's situation, not the candidate's résumé.** The req they wrote, the round they led, the seat they have not filled. The candidate arrives in sentence two, as the thesis about *them* that answers it. |
| **2. Every entry ends in a named verdict** | **One claim, one verdict, aimed at this reader.** A judgment (`BUILT THE FUNCTION TWICE, BOTH THROUGH A TRANSACTION`), never a category (`SENIOR LEADER`), never a score. |
| **3. The uncomfortable part, unburied** | **In the draft, in the same register as the ask.** If the level or the band is wrong, the draft says so — it is the fastest way to a real answer and it is what makes the rest credible. |
| **4. Every number carries its provenance; the method stated once** | **Provenance holds even though the draft carries no citations.** Every claim must be one you *could* cite; write it, then check each sentence against the profile field or the target evidence. A sentence with neither comes out. The card, not the draft, is where the method is stated once. |
| **5. Name what was left out, and why** | **Say what this approach is not claiming** — the other seats at this company you are not pitching them for, and the part of the history deliberately left off. An exclusion earns its place when it carries what the surviving claims cannot. |
| **6. Write for the named reader's next hour** | **The ask is a call.** Not an interview, not a submission, not a search. A reader who cannot approve a budget in the next hour will do nothing at all. |

**And one rule that is not `role-brief`'s** — it is spec §4.5's, inherited through
`brief-shape.md`'s rule 5, and it is named separately rather than taking a slot in the six:
**blind unless consent is recorded.** The candidate is described, not named, and the draft **says**
it is blind — "they have not agreed to be shown to a specific company, and that consent is theirs
to give" — so the omission cannot read as a shortcoming.

**The talk track is the phone version of the same argument, and it carries one thing the draft
cannot**: a *do not say* line. Comp the candidate never stated, a name they never consented to, a
claim the profile cannot support — written down, because the moment to remember them is not
mid-call.

## The reveal — its floor, and its row

Declared, gated and capped as of the owner's ruling of 2026-09-09 (#130):
`apollo_people_enrich` is exposed by `../../../connectors/apollo.connector.json`, `hitl: gate`, and
`practice.json`'s `reveal.per_session_cap` bounds how many a session may take. This is the order and
none of it is optional:

1. **State the estimated cost before**, from the transform's own `cost` tag — `apollo_people_enrich`'s
   cost is Apollo's own metering at call time; the declaration states no fixed number (Apollo's own
   tool schema refuses to quote one), so the estimate is the connector's own honest range, never an
   invented integer.
2. **Check the session's cap first.** Count this session's `reveal:` rows against `practice.json`'s
   `reveal.per_session_cap`; at the cap, refuse by name and say how many were revealed.
3. **The consumer's gate says go.** A reveal is never implied by the card being good, and it is
   never this practice's own call to make — Tower's part holds the tool and asks the person.
4. **Measure the balance after** and write down what the meter did, not what you expected it to do.
5. **The reveal is written down, and only then may the value appear in a card.** The run report
   (`report.md`) states, the day it happens and never reconstructed later: the person's Apollo id,
   the domain, the estimated credit cost per `connectors/apollo.connector.json`, the actual cost
   measured (balance before and after), and when the operator confirmed. It lands in whatever the
   practice keeps its pipeline in; nothing in this repository records acts any more (the judgment
   ledger was retired 2026-09-17), and Apollo's own credit usage is the second copy.

**No reveal in the report means nothing was revealed** — that absence is the proof.

## The self-review pass — over the actual card, out loud, in order

Any "no" is a rewrite, not a caveat.

1. Did the fence run, and is every exclusion named with its reason?
2. Is the order right — company, role, person, *then* the tier?
3. Does the *why this company, for this candidate, given this trigger* sentence cite both sides?
4. Is the uncomfortable fact in the card **and** in the draft, unburied and unsoftened?
5. Is every cached field dated, and is `warmth` read rather than assumed?
6. Is there an email or a phone anywhere in the card? If so, does its `reveal:` row exist, with the
   estimated and actual cost both in the note, and did the operator's gate say go?
7. Is the candidate named, and if so is the consent recorded in their own words?
8. Could the operator act on this in a minute, and the counterparty in an hour?

## Error handling

- **Every event on the target is `confirmed_by: null`** — no card. Report it as the research task it
  is and name the confirmation move the source rule states.
- **The target is past `decays`** — the **event-backed branches are suppressed** (`implied_seat`,
  `buyer_led`): the decay is this practice's own stated claim about the event's shelf life, and
  outliving it makes that claim research. **The `posting` branch survives**, because a live board
  answers its own freshness. `target-contract.md` states no decay fence at all — that silence is a
  gap this skill reports rather than resolves, and the scoping here is what it applies meanwhile.
- **The profile has no `category`** — say so, name `search-init` as what writes it, and render from
  every branch the target offers. Never infer a category from a title.
- **The board cannot be reached** — say the branch you could not re-read and quote nothing from the
  cache as though it were live. A stale title presented as current is worse than no title.
- **The title pass returns nobody** — widen by seniority, then report the firm, the titles and the
  domain. Do not draft to "the hiring manager".
- **A `requirements` gate the profile cannot answer** — write it as a question on the card. Nothing
  marks a per-record gate, and a gate that reads `cannot_check` means *could not verify*, never
  *cleared*.
- **The operator asks to send with no trace, impersonating rather than copied** — refuse: #129
  superseded the spec's deferred `send_as_operator` with `send_via_email_cc`, and the operator is
  always in copy, never impersonated. Say so rather than sending silently on their behalf.
- **`practice.json` has a tier off, or is missing entirely** — refuse by name, citing the file and
  the tier (`references/the-tier.md`). Never guess a default in either direction.

## There is no worked example in this file yet, and that is deliberate

The rules above were written against, and first exercised on, the four targets and the one elicited
profile on `main` — the run record is `field-reports/audits/2026-09-08-so-what-run.md`, and it is
evidence, not a template. The §11 acceptance run needs three fixture profiles the owner elicits;
**writing a card from a profile nobody elicited would fabricate the elicitation**, which is the
mistake the elicited-never-inferred rule exists to stop, and a fabricated example teaches every
later reader the wrong thing. When those profiles exist, the first card written from one becomes
this file's worked example and every rule above should be re-quoted from it.
