---
name: role-brief
description: Turn the practice's data into a brief for one named reader making one decision — a cross-record thesis, a verdict per entry, every number sourced, exclusions named. Use when asked for a brief or a shortlist to hand to someone. Not for finding postings → posted-demand; not for layout or rendering.
generated_from: hand-built
---

# Role brief — prepared for one reader, making one decision

A brief is a document **prepared for a named person about to spend an hour**: it opens with the
one fact no single row shows, ends every entry in a verdict, sources every number, says the
uncomfortable part out loud, and names what was left off. Strip any and it is a list with a header.

**Format-agnostic on purpose**: layout and rendering are not this skill's business. Every rule is
quoted from one worked example (`references/worked-example-notes.md`).
`why:` `docs/decisions/2026-09-22-role-brief-rulings.md`

## Step 1 — settle the audience first

Two facts, both required: **who reads this** and **what decision they are making**. Take both from
the session when stated; otherwise **ask once, naming both**: asking costs one line, guessing
costs the document.

## Step 2 — gather from the practice's surfaces

| What the brief needs | Where it comes from |
|---|---|
| Ordering, score, tier, marks, model | `match.py rank --json` |
| Liveness today, staleness, roles closing soon | `verify.py verify` |
| Verification method and the honest kills | the sweep's report, each record's `verifier` |
| What a role demands — the gates nothing marks | each record's `requirements` |
| Where a pair stands | your own pipeline, never here |

- **Never invent a number the data does not carry.** A gap is a question for the reader.
- **Read the ranking by recruiting-support's rules.** Tier 2 is "not in the top tied group"; rank 1 is "closest on file"; `cannot_check` is "could not verify", never "cleared".

## Step 3 — the six framing rules

Open with the cross-record thesis; every entry ends in a named verdict; the uncomfortable fact,
unburied; provenance on every number, the method stated once; name what was left out; write for
the reader's next hour. `references/framing-rules.md`, before drafting.

## Step 4 — the self-review pass

Over the actual draft, in order; any "no" is a rewrite:

1. A cross-record thesis first?
2. Every entry ends in a verdict that is a judgment, not a category or a score?
3. Every number sourced, the method stated once?
4. At least one uncomfortable fact, unburied? None means one is buried.
5. Exclusions named, with reasons?
6. Could the reader act in their next hour without a clarifying question?

## Step 5 — deliver

The brief plus one line of what it rests on: records ranked, the model, the verification date and
method, and anything the reader was asked to settle.

## Refusals a caller meets

- **Audience unnamed** — ask once, naming reader and decision.
- **Ranking unavailable or stale** — say which; never reconstruct a score or mark from memory.
- **A record lacks the field a verdict rests on** — write the absence as the finding and route it
  to rule 6; never fill the field to read better.
- **Every entry earns the same verdict** — re-read `requirements` and the marks; if genuinely alike, that sameness is the thesis.

