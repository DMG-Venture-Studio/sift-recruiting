# The card, acted upon

Continues `references/card-shape.md`: the seam between card and brief, the draft and the talk track, and the reveal's floor and row.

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
`person.reveal_contact` is exposed by `../../../connectors/apollo.connector.json`, `hitl: gate`, and
`practice.json`'s `reveal.per_session_cap` bounds how many a session may take. This is the order and
none of it is optional:

1. **State the estimated cost before**, from the transform's own `cost` tag — `person.reveal_contact`'s
   cost is the connector's own metering at call time; the declaration states no fixed number (the connector's own
   tool schema refuses to quote one), so the estimate is the connector's own honest range, never an
   invented integer.
2. **Check the session's cap first.** Count this session's `reveal:` rows against `practice.json`'s
   `reveal.per_session_cap`; at the cap, refuse by name and say how many were revealed.
3. **The consumer's gate says go.** A reveal is never implied by the card being good, and it is
   never this practice's own call to make — Tower's part holds the tool and asks the person.
4. **Measure the balance after** and write down what the meter did, not what you expected it to do.
5. **The reveal is written down, and only then may the value appear in a card.** The run report
   (`report.md`) states, the day it happens and never reconstructed later: the person's the connector id,
   the domain, the estimated credit cost per `connectors/apollo.connector.json`, the actual cost
   measured (balance before and after), and when the operator confirmed. It lands in whatever the
   practice keeps its pipeline in; nothing in this repository records acts any more (the judgment
   ledger was retired 2026-09-17), and the connector's own credit usage is the second copy.

**No reveal in the report means nothing was revealed** — that absence is the proof.
