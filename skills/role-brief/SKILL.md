---
name: role-brief
description: Turn the practice's data into a role brief — a short document prepared for one named reader making one decision, opening on a cross-record thesis, ending every entry in a named verdict, sourcing every number, and stating what was left out. Use when the user asks for a brief, a write-up, a one-pager, a shortlist to send a candidate or a hiring manager, or says "turn this ranking into something to hand to someone". Don't use for finding or verifying postings (that is posted-demand), for building a profile or reading a ranking (that is recruiting-support), or for layout, typography and rendering — this skill governs framing, and format is a separate concern.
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
practice's data-then-skill split applies (the scripts emit data; the agent draws the page).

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
| Where a pair already stands: floated, passed, days live | your own pipeline (a CRM, or your notes) — nothing in this repository records it since 2026-09-17 |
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

Named for what each earns from the worked example: open with the cross-record thesis; every entry
ends in a named verdict; the uncomfortable fact, unburied; provenance on every number, the method
stated once; name what was left out; write for the reader's next hour. Read every rule and its
quoted evidence before drafting. `references/framing-rules.md`.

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
settle themselves. Any float that follows is recorded wherever you keep your pipeline, never
here — the brief is a document, not a judgment, and the ranking is not changed by what you do
with it.

## Error handling — the refusals a caller meets

- **The audience is unnamed and the session does not imply one** — ask once, naming both the
  reader and the decision, before drafting. Do not draft for "whoever sees it."
- **A ranking is unavailable or stale** — say which, and brief only on what is on file. Never
  reconstruct a score, tier or mark from memory; an unranked entry is written as an unranked entry.
- **A record lacks the structured field a verdict would rest on** (comp, remote posture, stage) —
  write the absence as the finding, in the reader's language ("the board says hybrid and
  remote-eligible at the same time, so remote is genuinely unresolved"), and route it to rule 6
  (`references/framing-rules.md`) as something to settle. Enrich the record afterward per the
  research moves reference; never fill the field to make the brief read better.
- **Every entry earns the same verdict** — the brief has not judged. Re-read `requirements` and the
  marks per entry; if they genuinely are six of a kind, that sameness is the thesis (rule 1), and
  say so explicitly.
- **A fact would need a claim the data cannot support** — state it as one question for the reader.
  Never a hedge, never an invented number.

## What this skill deliberately does not cover

- **Layout and rendering.** Two-column, one-page, PDF, HTML, Slack — a separate concern, chosen per
  delivery. The worked example's format is one instance of these rules, not the rules.
- **Finding and verifying postings** — `../posted-demand/SKILL.md`.
- **Building the profile, ranking, marks, outreach floors** —
  `../recruiting-support/SKILL.md`. This skill consumes their output and adds no verbs of its own.

## Read next

- **`references/framing-rules.md`** — read before Step 3; the authority for every rule above.
- **`references/worked-example-notes.md`** — read before editing this skill, or when a rule needs
  its evidence.
