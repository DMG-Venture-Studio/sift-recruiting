---
name: recruiting-service
description: How to drive the sift-recruiting MCP service correctly from outside it — what it accepts, what it returns, what it will silently accept and never use, and what it cannot do at all. Use BEFORE calling any tool this server registers (`references/tool-contract.md` is the live list — count the served protocol's own tools, never a number typed here), and whenever a call "worked" but you are not certain anything downstream will read the result. Not for running a sweep or writing a brief — those are the posted-demand and role-brief skills, on the inside.
generated_from: hand-built 2026-09-04, from the access audit that found three judgment rows written for a candidate with no profile — a call that succeeded, returned a row, and produced nothing any reader will ever join
---

# Driving this service from outside

Treat this repository as a **microservice**: an input contract, an output contract, and a set of
refusals. It has no memory of you, no session, and no view of your tools. It will do exactly what
you ask and it will not tell you what you should have asked instead.

**The one failure this skill exists to stop.** On 2026-09-04 an agent recorded three judgments
through this service. Every call returned a valid row. No profile for that candidate existed, no
ranking backed any row, and all three were invisible to every downstream reader by design. Nothing
in the response said so. That was not a bug in the service — each call did what it was told — it
is what happens when a caller drives a surface without its contract. (The judgment surface itself
was retired on 2026-09-17; the lesson outlives it: read the contract before the first call.)

## Starting from empty

**Your working files are yours, wherever you keep them** — profiles, roles, targets, sourcing
rows. This server reads no repository of its own (#157: the clone and `reload_inputs`
are both gone) — you push a corpus by value with `load_corpus` and it hands back a digest. **On an
empty practice the first act is one candidate or one role**: elicit a candidate with
`../recruiting-support/references/elicitation-playbook.md` and keep the answers as a candidate
record, or take a job description — a posting swept yourself (per
`connectors/boards.declaration.json` and `skill://posted-demand`), one handed to you, one you read
on the web — check it with `validate_record`, and keep it as a role record. **Without a way to
keep a candidate or role record between calls you cannot start a run from here at all**: say so
and ask whoever is driving you for that, rather than hunting this server for a file tool it does
not have.

The loop, in order:

    pool_stats()                        -> read its `next` block; it says this in the state you are actually in
    elicit or load                      -> a candidate record, or a role checked with validate_record()
    load_corpus(records)                -> pushes the corpus by value; returns corpus_digest
    match_roles(corpus_digest, ...) / match_bench(corpus_digest, ...)

`search-init` (`skill://search-init/SKILL.md`) is what reads an elicited profile and derives the
`search_plan` every sourcing motion needs; it starts *after* elicitation and never elicits.

## Step 0 — before your first call, answer these three

Answer them from **your own** tool list, not from this document. This service cannot see what you
hold, and this skill will not guess.

1. **Can you write files into this repository?** If yes, the bench (`profiles/`) and the pool
   (`pool/`) are directories you can author, and the service is a *reader* of what you wrote. If no
   — you are a remote MCP client and the filesystem is not yours — then read §"What you cannot do
   from here" before you plan anything that ends in "and then it will be saved."
2. **Where is your candidate and role material coming from?** An email body, a PDF you cannot parse,
   an ATS, your own search tools. Whatever it is, *this service did not fetch it and cannot vouch
   for it.* If a candidate was described to you in prose rather than sourced from a résumé, that
   fact belongs in the record you write, not in your head.
3. **What is actually in the corpus right now?** Call `pool_stats()` **first, every session.** A
   ranking over an empty or three-record pool is not a market read, and the number of records is the
   denominator on every claim you are about to make.

## The contract, in one screen

**Input.** Every tool takes plain JSON strings, scalars, or (`load_corpus`, the bulk-record
arguments on `pool_stats`) a list of JSON objects. The two ranking tools take
`corpus_digest` — from `load_corpus`, naming the corpus this server cached — plus the whole query
record as a JSON string (`profile_json`, `jd_json`); the record is *not* fetched from the corpus,
it is the thing you hand in. Records must conform to
`../recruiting-support/references/jd-input-contract.md` (roles) and
`../recruiting-support/references/candidate-profile-contract.md` (candidates).

**Output.** `match_roles` / `match_bench` return `match.py rank --json` verbatim: rows with score,
tier, marks, `gated_out`, the model, `ranked_from`, and a `provenance_note`. **Surface the
provenance note to your user every time.** It says, in the service's own words, that rank 1 of N is
the closest of the N *on file*, not the best in the market, and that tiers compare only within one
model configuration. It is there because that sentence is the single easiest thing for a caller to
imply and not mean.

**Refusals.** A refused call returns `{"refused": "<reason naming what was wrong>"}` — a value, not
an exception. **A dict with a `refused` key is a failure.** Check for it. It is easy to hand a
`refused` payload to a summarizer and get a confident paragraph out of it.

**Honest failures worth trusting.** These already work; do not route around them:

| Situation | What you get |
|---|---|
| `corpus_digest` names no corpus this server holds (never loaded, or its TTL expired) | `refused: corpus '<digest>' not loaded on this machine — call load_corpus(records) again` |
| An empty corpus loaded and ranked | `refused: <dir> holds no readable record to rank` — verified live 2026-09-04 |
| Candidate id not in the bench (listed path) | `refused: candidate '<id>' is not in <dir> — fix the id, or pass unlisted=True` |
| No bearer token | `401 {"error": "a bearer token is required"}` — the server refuses to start without one |

## Where roles come from — say this plainly to your user

This service **does not source roles.** It does not scour the web, it does not search job boards,
it has no crawler, and since #156 it holds no outward-facing tool at all. The pool is a directory
of JD files that a human or a sweep put there. `connectors/boards.declaration.json` is what a sweep
reads **one** employer's ATS board from, by name **you** supply — it discovers nothing, and neither
does the agent building the call from it.

So: if the pool is thin, your ranking is thin, and the honest sentence is "there are N roles on
file and here is the closest of those," never "here is what is out there." If the pool is empty you
are matching on nothing, and the service will say so rather than let you.

## Read next

- **`references/silent-success.md`** — the three calls that succeed and produce nothing usable, each
  with the code path and the live instance. **Read this before any write.**
- **`references/tool-contract.md`** — every served tool: what each takes, returns, refuses, and will
  never tell you.
