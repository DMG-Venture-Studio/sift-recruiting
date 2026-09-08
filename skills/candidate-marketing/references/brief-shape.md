# The candidate brief — `role-brief`'s six rules, inverted

`../../role-brief/SKILL.md` prepares a document for **one recruiter deciding which of six roles to
send one candidate**. This one prepares a document for **one buyer deciding whether to take a call
about one person**. Same six rules, every one of them pointed the other way.

Read this before drafting a word. `role-brief`'s own SKILL.md is the parent text and its rules hold
except where inverted here; where the two could be read as disagreeing, the inversion in this file is
the one that governs a candidate brief.

## The inversion, in one table

| | `role-brief` (demand-led) | this brief (supply-led) |
|---|---|---|
| **reader** | a recruiter or hiring manager | **a buyer** — an operating partner, a talent partner, a post-round CEO (`buyer-classes.md`) |
| **decision** | which role to send this candidate, and in what order | **"take a call about this person"** — and nothing larger |
| **the set** | six roles, one candidate | one candidate, one buyer |
| **thesis** | the cross-record fact about the *market* | the cross-record fact about **the person** |
| **entries** | one per role, each ending in a verdict | one per load-bearing fact about the person, each ending in a verdict **aimed at this buyer** |
| **provenance** | the board, the API, the verification date | **the profile field or the conversation**, plus the target's evidence for the buyer's own side |
| **exclusions** | roles found and deliberately left off | the seats at this buyer this brief does **not** claim, and the history left off |

**What does not invert: every honesty rule.** No invented number, no padded length, no buried
awkwardness, no verdict that is really a category. Those are the same rules in both directions.

## Rule 1 — open with a thesis about the candidate

The one fact that is true across their history and invisible in any single line of it. Not a summary
of the résumé — the résumé is the rows; the thesis is what the rows add up to.

Three moves, the same three the parent skill's example makes, pointed at a person:

1. **Name the cross-record fact.** "Stood up the function from nothing twice, and handed it over
   intact both times."
2. **Say why it matters to this reader**, in their own situation — the round they just led, the
   platform they just bought, the seat their portfolio company has not filled.
3. **Convert it into their first action.** Which is always the small one: a call.

Carry one checkable figure beside it, the way the parent carries `$85K–$200K · POSTED RANGE, 6 ROLES`
— here it is about the person and it is sourced: `15 YEARS · 2 FUNCTIONS BUILT FROM ZERO · ELICITED
2026-09-07`.

**A brief that opens with the candidate's job history has no thesis and is a résumé.** If no
cross-record fact presents itself, that absence is the finding — say what the history has in common
and why that is the story, or say plainly that this person's record is a set of good seats with no
pattern, which is itself a thing a buyer can act on.

## Rule 2 — every claim ends in a verdict aimed at this buyer's decision

The parent's entries are roles. Here they are **the load-bearing facts about the person** — the three
to six things that would make this buyer take the call — and each ends in a named judgment about what
that fact means *for them*.

Labels are open; invent the one the claim needs. What is closed is the shape:

- **One label per claim, and it is a judgment.** Not a category ("fifteen years' experience",
  "healthcare background") and not a score. `BUILT THE FUNCTION, NOT JUST THE MODEL` is a judgment.
  `SENIOR LEADER` is a category wearing bold type.
- **The verdict is about this buyer's situation, not about the candidate in the abstract.** The same
  fact earns a different label in front of a different reader, and that is correct: the brief is
  prepared for one person, so writing one that would serve any buyer means it was written for none.
- **Where the verdict is conditional, state the condition, not the hedge.** "Worth the call only if
  the platform seat is really standalone — if the parent is still providing the function, this is the
  wrong door."

## Rule 3 — the uncomfortable fact, unburied, and usually the number

For an over-market executive the uncomfortable fact is almost always **comp**: their package is above
what any posted role in this market states, which is the entire reason this document exists rather
than an application. Say it in the same paragraph and the same register as the recommendation. Do not
apologise for it, do not bury it below the fold, and do not drop the claim it sits on.

**`comp_structure` on the plan decides which comp facts must appear**
(`../../recruiting-support/references/candidate-profile-contract.md`):

| flag | what the brief must state |
|---|---|
| `cash_floor_stated` | The cash number below which this person does not move, in their own words. |
| `equity_appetite_stated` | What they will and will not trade cash for, in their own words. |

Each is elicited or it is **not asked**, and "not asked" is what the brief writes — a research task,
named, never an estimate. A number this practice guessed and a buyer repeated back is the one error
that cannot be walked back.

Two more uncomfortable facts a buyer will ask about, so the brief answers them first:

- **Why this person is available at all.** A brief that leaves it to the reader's imagination has
  invited the least charitable version.
- **Where the mandate they want and the mandate this buyer has do not line up.** State the gap; it is
  frequently the most useful sentence in the document.

**A brief with no uncomfortable fact in it has probably buried one.** Before delivering, name the
weakest thing about the strongest claim. If that sentence is not in the draft, put it there.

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

## The self-review pass — run it over the actual draft, out loud, in order

Any "no" is a rewrite, not a caveat.

1. Is there exactly one named reader and one decision, and is the decision "take a call"?
2. Does it open with a thesis about the **person**, not a summary of their jobs?
3. Does every claim end in a verdict label that is a judgment aimed at **this** buyer — not a category,
   not a score, not one that would fit any buyer?
4. Does **every** claim about the candidate trace to a profile field or a recorded conversation, and
   every claim about the buyer's side to the target's own evidence? Is the method stated once, with the
   three dates distinguished?
5. Is the uncomfortable fact stated plainly and unburied — and does every `comp_structure` flag the
   plan sets appear, either as the candidate's own words or as "not asked"?
6. Are the exclusions named, on both sides, and is the blindness named if the brief is blind?
7. Could this buyer act in their next hour without asking who this person is or looking anything up?

## Error handling

- **The buyer is unnamed** — the counterparty search returned nobody at that domain. **Do not draft
  for "the sponsor".** Report the firm, the titles tried and the domain, and treat it as the research
  task it is. A brief with no named reader has failed rule 1 before it is written.
- **The profile lacks the field a claim would rest on** — write the absence as the finding in the
  reader's language and route it to rule 6 as something to settle on the call. Never fill a field to
  make the brief read better.
- **The target's `confirmed_by` is null** — no brief. The buyer list may be filled as research; the
  document may not name that buyer (`../../hiring-triggers/SKILL.md`'s honesty rules).
- **Every claim earns the same verdict** — the brief has not judged. Re-read the profile; if the
  history genuinely is one thing said five ways, that sameness is the thesis and rule 1 should say so.
- **The candidate has not consented to be named** — write it blind and say so, per rule 5. Do not delay
  the brief to chase consent, and do not name them while chasing it.

## There is no worked example yet, and that is deliberate

`role-brief` earns its rules from one real document the practice's owner judged right
(`../../role-brief/assets/`). This skill has no equivalent, because the §11 over-market-executive
fixture profile does not exist yet — the owner elicits it for the acceptance run. **Writing one to
have an example would fabricate an elicitation**, which is precisely the mistake the
elicited-never-inferred rule exists to stop, and a fabricated worked example teaches every future
reader the wrong thing.

So the rules above are stated against the profile contract and against the parent skill's real
example, and the buyer's side is drawn from a real target — `targets/hiddenlayer.json`'s `growth_round`
event and the Delta-v buyer list built from it at zero credits. **When the fixture is elicited, the
first brief written from it becomes this file's worked example** and every rule above should be
re-quoted from it, the way `role-brief`'s are.
