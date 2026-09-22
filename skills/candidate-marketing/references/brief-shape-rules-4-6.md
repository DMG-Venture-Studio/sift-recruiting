# The candidate brief — rules 4 to 6

Continues `references/brief-shape.md`: provenance on every claim, naming what was left out, and writing for the buyer's next hour.

## Rule 4 — provenance on every claim, and the method stated once (AC-3)

**Two sides, two sources, and a claim that has neither is not written.**

| The claim is about | It cites |
|---|---|
| What the candidate has done | `profiles/<id>.json#narrative`, and the résumé at `resume_source` where the narrative rests on it |
| What the candidate wants, will not do, or is worth | `preferences[n].answer_literal` — **their own words** — or `elicitation_notes.<key>`, with the `elicited` date |
| Their credentials, location, remote posture | the flat profile field, which agrees with `preferences[]` by construction |
| The buyer's own situation — the round, the sponsor, the platform | the target's `events[].url`, its `confirmed_by`, and `decays` |
| Anything cached about the buyer's company | the target's field **plus `retrieved`**, and never presented as current (C11) |

**Never invent a claim about a person.** The parent skill's rule is "never invent a number the data
does not carry"; here it is stronger, because the subject is someone's career. A fact the brief wants
and the profile cannot support **is a question for the reader**, stated as one — exactly as the parent
turns its three gaps into instructions.

**State the method once, in a closing block**, in the reader's language:

> Everything above about the candidate comes from a structured elicitation on 7 September 2026 —
> their own words, recorded — not from a résumé read. The round is HiddenLayer's own announcement,
> confirmed against their newsroom the same week; nothing here is a vendor's guess about your
> portfolio.

**And teach the dates in the same breath, because they are not the same kind of date** — the parent
does this and the reason is identical:

- **`elicited`** — when the candidate said it. Preferences move; a six-month-old elicitation is a
  conversation to re-run, not a fact.
- **`retrieved`** — when anything cached about the buyer's company was taken. It is a snapshot.
- **`decays`** — when this practice's own claim about the target stops being worth acting on. A
  decayed target is not a stale brief, it is a brief that should not have been written.

Where a buyer class's window and the target's `decays` disagree — `post_round_ceos` runs three to
twelve months past a round while a `growth_round` target decays at 180 days — **the decay governs**,
because it is the stated field and the window is the spec's prose. A target past its decay is a
research task, never a quietly extended one.

## Rule 5 — name what was left out

Two exclusions, both worth printing, both for the same reason the parent gives: an exclusion earns
its place when it carries information the surviving claims cannot.

1. **The seats at this buyer this brief does not claim.** "Your portfolio has two open CTO seats;
   this brief is not about either of them — one is a platform rebuild and this person has never run
   infrastructure at that scale." That sentence is what makes the claim it *does* make credible.
2. **The parts of the history deliberately left off**, and why. A seat that ended badly, a sector the
   candidate will not return to, a title that would mislead about the scope.

**And name the blindness itself when it applies.** If the candidate has not consented to being named,
the brief says so plainly — "this person is described and not named; they have not agreed to be shown
to a specific firm, and that consent is theirs to give" — rather than leaving a reader to wonder
whether the omission is coyness or a shortcoming.

## Rule 6 — write for this buyer's next hour

Order the document by what they do first, and keep the ask small.

- **First**: the thesis, before any history.
- **The one decision**: take a call. Not hire, not interview, not open a search. A brief that asks for
  a search asks for a budget, and a buyer who cannot approve a budget in the next hour will do nothing
  at all.
- **Settle by conversation, with the question stated**: anything the brief could not resolve becomes
  an explicit "ask about this", never a silence and never a hedge.

Nothing in the document should ask this reader to hold two documents at once, look anything up, or
work out who the candidate is from clues.
