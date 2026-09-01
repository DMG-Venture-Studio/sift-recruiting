---
name: role-brief
description: Turn the practice's data into a role brief — a short document prepared for one named reader making one decision, opening on a cross-record thesis, ending every entry in a named verdict, sourcing every number, and stating what was left out. Use when the user asks for a brief, a write-up, a one-pager, a shortlist to send a candidate or a hiring manager, or says "turn this ranking into something to hand to someone". Don't use for finding or verifying postings (that is sourcing-sweep), for building a profile or reading a ranking (that is recruiting-support), or for layout, typography and rendering — this skill governs framing, and format is a separate concern.
generated_from: hand-built 2026-09-01 from one worked example — `assets/Scott_Greenhagen_Role_Brief_2026-09-01.pdf`, the brief the practice's owner judged right — distilled per `field-reports/2026-09-01-role-brief-skill-plan.md`. Every rule below quotes the passage that earned it.
---

# Role brief — prepared for one reader, making one decision

A brief is not a ranked list that has been formatted. It is a document **prepared for a named
person about to spend an hour**: it opens with the one fact no single row shows, ends every entry
in a verdict that person can act on, carries the provenance of every number, says the
uncomfortable part out loud, and names what was deliberately left off. Strip any of those and what
is left is a list with a header.

**Format-agnostic on purpose.** These rules hold whether the output is a page, a PDF, a Slack
message or an email. Layout, typography and rendering are not this skill's business — the
practice's data-then-skill split applies (`board.py` emits data; the agent draws the page).

The single worked example is `assets/Scott_Greenhagen_Role_Brief_2026-09-01.pdf`: six PHP/Laravel
roles prepared for one recruiter about one candidate. Every rule below is quoted from it. Read
`references/worked-example-notes.md` before editing this skill, before writing a brief in an
unfamiliar shape, or whenever a rule below needs its evidence.

## Step 1 — settle the audience before drafting a word

Audience is a required input, not a default. Two facts must be settled first:

1. **Who reads this.** The example says it in four words at the top: `CANDIDATE ROLE BRIEF ·
   PREPARED FOR CHAD`. Not "the client" — Chad.
2. **What decision they are making.** Here: which of these roles to send Scott, and in what order,
   in the next hour.

Take both from the session when the session states them plainly. When it does not, **ask once,
naming both, before drafting** — the cost of asking is one line; the cost of guessing is the whole
document, because rule 6 below is what makes the other five worth anything.

## Step 2 — gather from the practice's own surfaces, by verb

Build the brief only from what the data carries. Each surface answers a different part:

| What the brief needs | Where it comes from |
|---|---|
| The ordering, each score, tier, the marks per contract dimension, and the model that produced them | `match.py rank --json` |
| Liveness as of today, staleness against the 60-day window, roles closing within 14 days | `verify.py verify` |
| The verification method, the board API that settled it, and the honest kills | the sweep's report, plus each record's `verifier` and `evidence` |
| What a role demands of the candidate — the credential gates nothing marks | each record's `requirements`, read off the record |
| Where a pair already stands: floated, passed, days live | `board.py build --json`, `track.py track` |
| Comp, location, posting dates, stated deadline | the record's own fields — `closes` only when the posting stated one |

Three standing rules over all of it:

- **Never invent a number the data does not carry.** A fact the brief wants and the data cannot
  support is not a gap to fill — it is a question for the reader, stated as one. The example turns
  three such gaps into instructions rather than guesses.
- **Read the ranking by recruiting-support's rules before quoting it.** Tier 2 means "not in the
  top tied group," never "second"; rank 1 means "closest of what is on file, not best in the
  market"; a `cannot_check` mark means "could not verify," never "cleared."
- **A short honest brief beats a padded one.** Six well-verdicted roles are a deliverable. Ten
  where four are filler is a list.

## Step 3 — the six framing rules

### 1. Open with the thesis — the one fact no single row shows

Derive the opening from the statistics *across* the records: the spread, the pattern, the thing
that is true of the set and invisible in any one entry. The example:

> The spread is the story. Six roles, one skill set, and a $115K gap between the top and bottom of
> the range. Scott has been at one employer since 2011 — he may not know what the market pays him
> today. That conversation is worth more than any single posting below.

Three moves in four sentences: name the cross-record fact ($115K across six roles), explain why it
matters *for this person* (fifteen years at one employer), and convert it into the reader's first
action (have the comp conversation). The number is carried into the margin as its own figure —
`$85K–$200K · POSTED RANGE, 6 ROLES` — so the thesis is checkable.

**A brief that opens with its first entry has no thesis and is a list.** If no cross-record fact
presents itself, that absence is itself the finding — say what the set has in common and why that
is the story, or say plainly that these six roles have nothing in common but the title.

### 2. Every entry ends in a named verdict a reader can act on

The example's labels: `ASK FIRST`, `STRONGEST FIT`, `CLEAN MATCH`, `DIFFERENT JOB`, `ON-TARGET
SKILLS`, `RIGHT SOUL, WRONG JOB`. Each opens a two-to-four-sentence paragraph that argues it and
lands on an instruction:

> **DIFFERENT JOB** It says expert-level PHP, but this is platform automation tooling, not Laravel
> application work — internal self-service systems, infrastructure-as-code, CI/CD, alongside Go or
> Python and deep Linux. Send it only if Scott wants to move toward platform/infra. If he wants to
> keep building products, it is the wrong door despite the keyword match.

The label set is **open** — invent the label the entry needs. What is closed is the shape:

- Every entry carries exactly one, and it is a **judgment**, never a category ("senior role",
  "remote") and never a score ("0.71", "tier 1"). The score is machine output; the verdict is the
  practice's opinion of it.
- The verdict is the tier and the marks *phrased as a decision*. `RIGHT SOUL, WRONG JOB` is a
  strong narrative match plus a missed stack preference plus a comp miss, said in three words.
- Where the verdict is conditional, state the condition, not the hedge: "Send it only if Scott
  wants to move toward platform/infra."

### 3. Say the uncomfortable part in the same voice, unburied

One plain sentence, in the entry, where the reader will see it — not a footnote, not a softening,
not a separate "considerations" block. The example does it three times:

> …it asks 2–4 years while paying $185–200K, which reads as a floor written carelessly rather than
> a ceiling.

> The catch is money: $115–130K is the bottom of the senior band here, roughly $60K under PactFi
> for comparable work.

> …this listing was created in October 2024, so it has been open a long time. Worth asking whether
> it is a live search or an evergreen req.

Notice what none of them do: apologise, bury the number, or drop the entry. The awkward fact and
the recommendation live in the same paragraph and the same register.

**A brief with no uncomfortable fact in it has probably buried one.** Before delivering, name the
weakest thing about the strongest entry. If that sentence is not in the draft, put it there.

### 4. Every number carries its provenance, and the method is stated once

Per entry: comp, location, posting date and board, each attributable. Once, in a closing block:
how the whole thing was verified, and what that verification cost.

> Every posting above was confirmed live on 1 September 2026 against each employer's own hiring
> system — the Greenhouse, Lever and Ashby APIs behind their careers pages — not against the web
> page. […] Roughly three in four search results were stale.

And the date semantics, taught in one breath because the reader will otherwise misread the entries
above:

> Read the dates carefully — they are not the same kind of date. Ashby and Lever report when a
> posting was created; Greenhouse reports when it was last updated, which can refresh without the
> role being new. Anything past 60 days deserves a "is this still live?" first — here, that means
> NMI and especially Loop.

The practice's data already carries all of this: verifier-first liveness from `verify.py`, the
`retrieved` key, the board behind each `verifier.endpoint`, the model id on every ranking. The
brief's job is to **surface** it, once, in the reader's language — not to re-derive it and not to
omit it. State the denominator in the same breath: `6 roles · all verified live 1 Sep 2026`.

### 5. Name what was left out, and why

Honest kills are part of the deliverable, not internal bookkeeping. The example:

> Two roles were found and deliberately left off. A live PHP role at an adult-content company,
> given fourteen years of ministry and nonprofit work; and two senior PactFi Laravel roles that no
> longer exist — the mid-level posting above is the only survivor of three, worth knowing before
> calling them.

Two exclusions, two different reasons, both stated plainly: one a values conflict named without
euphemism, one a liveness fact that changes how the reader reads an entry that *did* make the cut.
The second is the tell — an exclusion is worth printing when it carries information the surviving
entries cannot. Include the kills the sweep already made (dead postings, stale search results) and
the kills this brief made (the ones judgment dropped), and say which is which.

### 6. Write for the named reader's next hour

The whole document is ordered by what Chad does first:

- **First**: the comp conversation — the thesis, before any posting.
- **Settle by phone**: the two one-call ambiguities. "The board says hybrid and remote-eligible at
  the same time against a New York address, so remote is genuinely unresolved. […] Both are one
  phone call."
- **Send conditionally, with the condition stated**: "Include it as a mission conversation, not as
  a comparable offer."

Nothing in the example asks the reader to hold two documents at once or to look anything up.
Anything the brief could have resolved and did not becomes an explicit "ask about this," never a
silence.

## Step 4 — run the self-review pass over the draft

Before delivering, answer these six over the actual draft, out loud, in order. Any "no" is a
rewrite, not a caveat.

1. Does it open with a cross-record thesis, not the first entry?
2. Does every entry end in a verdict label that is a judgment — not a category, not a score?
3. Is every number sourced, and the verification method stated once?
4. Is at least one uncomfortable fact stated plainly and unburied? (A brief with none has probably
   buried one — find it.)
5. Are the exclusions named, with their reasons?
6. Could the named reader act on this in their next hour without asking a clarifying question?

## Step 5 — deliver

Hand over the brief plus one short line of what it rests on: how many records were ranked, the
model that ranked them, the date and method of verification, and anything the reader was asked to
settle themselves. Then record any float that follows through `record.py` — the brief is a
document, not a judgment, and the ledger only accumulates if captured.

## Error handling

- **The audience is unnamed and the session does not imply one** — ask once, naming both the
  reader and the decision, before drafting. Do not draft for "whoever sees it."
- **A ranking is unavailable or stale** — say which, and brief only on what is on file. Never
  reconstruct a score, tier or mark from memory; an unranked entry is written as an unranked entry.
- **A record lacks the structured field a verdict would rest on** (comp, remote posture, stage) —
  write the absence as the finding, in the reader's language ("the board says hybrid and
  remote-eligible at the same time, so remote is genuinely unresolved"), and route it to Step 3
  rule 6 as something to settle. Enrich the record afterward per the research moves reference;
  never fill the field to make the brief read better.
- **Every entry earns the same verdict** — the brief has not judged. Re-read `requirements` and the
  marks per entry; if they genuinely are six of a kind, that sameness is the thesis (rule 1), and
  say so explicitly.
- **A fact would need a claim the data cannot support** — state it as one question for the reader.
  Never a hedge, never an invented number.

## What this skill deliberately does not cover

- **Layout and rendering.** Two-column, one-page, PDF, HTML, Slack — a separate concern, chosen per
  delivery. The worked example's format is one instance of these rules, not the rules.
- **Finding and verifying postings** — `../sourcing-sweep/SKILL.md`.
- **Building the profile, ranking, marks, the ledger, outreach floors** —
  `../recruiting-support/SKILL.md`. This skill consumes their output and adds no verbs of its own.
