---
name: recruiting-service
description: How to drive the served MCP correctly from outside — what each tool takes, returns, refuses and silently accepts. Use when about to call any served tool, or when a call worked and nothing read the result. Not for running a sweep → posted-demand; not for writing a brief → role-brief.
generated_from: hand-built
---

# Driving this service from outside

Treat this repository as a **microservice**: an input contract, an output contract, refusals. It has no memory of you, no session, and no view of your tools. It does exactly what you ask and never says what you should have asked. Read the contract first.
`why:` `docs/decisions/2026-09-22-recruiting-service-rulings.md`

## Starting from empty

**Your working files are yours, wherever you keep them.** This server reads no repository of its
own; you push a corpus by value with `load_corpus` and it hands back a digest. On an empty practice
the first act is one candidate (elicit with
`../recruiting-support/references/elicitation-playbook.md`) or one role (a posting checked with
`validate_record`). **Without a way to keep a record between calls you cannot start a run from here**; say so.

    pool_stats()                        -> read its `next` block
    elicit or load                      -> a candidate record, or a role checked with validate_record()
    load_corpus(records)                -> returns corpus_digest
    match_roles(corpus_digest, ...) / match_bench(corpus_digest, ...)


## Step 0 — answer these from your own tool list

1. **Can you write files into this repository?** If not, read
   `references/tool-contract-boundaries.md` before planning anything that ends in "and then it will
   be saved."
2. **Where is your candidate and role material from?** This service did not fetch it and cannot
   vouch for it; a candidate described in prose rather than from a résumé is a fact for
   the record.
3. **What is in the corpus right now?** `pool_stats()` first, every session; the record count is
   the denominator on every claim you make.

## The contract, in one screen

**Input.** Plain JSON. The ranking tools take `corpus_digest` plus the whole query record as a JSON
string; the record is handed in, not fetched. Records conform to
`../recruiting-support/references/jd-input-contract.md` and
`../recruiting-support/references/candidate-profile-contract.md`.

**Output.** `match_roles` / `match_bench` return `match.py rank --json` verbatim: rows with score,
tier, marks, `gated_out`, the model, `ranked_from`, and a `provenance_note`. **Surface the
provenance note every time**: rank 1 of N is the closest of the N on file, not the best in the
market.

**Refusals.** A refused call returns `{"refused": "<reason>"}` — a value, not an exception. **A
dict with a `refused` key is a failure.** Check before summarizing.

| Situation | What you get |
|---|---|
| `corpus_digest` names no loaded corpus | `refused: corpus '<digest>' not loaded — call load_corpus(records) again` |
| An empty corpus ranked | `refused: <dir> holds no readable record to rank` |
| Candidate id not in the bench | `refused: candidate '<id>' is not in <dir>` |
| No bearer token | `401 {"error": "a bearer token is required"}` |

## Where roles come from — say this plainly

This service **does not source roles**; the pool is what a human or a sweep put there. If it is
thin, the honest sentence is "N roles on file, here is the
closest," never "here is what is out there."

## Read next

`references/silent-success.md` — the calls that succeed and produce nothing usable; read before
any write. `references/tool-contract.md` — every served tool, with its continuations.
