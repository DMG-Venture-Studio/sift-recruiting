# Worked audit — 2026-09-04

A peer session asked five questions about whether an agent on a remote sandbox had reached
`sift-recruiting.fly.dev/mcp` and written to it. One claim was refuted, two confirmed, and the
central question turned out to be unanswerable by design. Reproduced here because the *shape* of
the answer is the reusable part.

## The claim under audit

An agent leg wrote **3 pool records, 1 bench profile (naming "Dana"), and 3 floated judgments.**

## What each question actually needed

| # | Asked | Needed | Cost |
|---|---|---|---|
| 1 | Request log for 72h, with source IPs | `flyctl logs --no-tail` | free |
| 2 | Write attribution and timestamps | volume read + the row schema in `record.py` | machine start |
| 3 | Is `list_board_openings` a real tool | `grep "@mcp.tool" mcp/server.py` | free |
| 4 | Pool contents and sectors | volume read | machine start |
| 5 | Can you tell a Fly machine from a laptop | read `BearerGate` and the middleware list | free |

**Three of five were answerable from the repo and free surfaces.** Read the code before starting
anything.

## What was found

**Refuted — the bench profile.** `/data/profiles/` held exactly one file, `matt-fili.json`, mtime
`Sep 1 17:27`. No Dana profile, and the directory had not been written since deploy. The claim was
invented by the reporting session.

**Predates the event — the pool records.** All three `Sep 1 17:27`, and all three were the repo's
seeded *example* JDs — every `company` field literally contained `(example)`. They were not written
by any Sep-4 caller.

**Confirmed — the judgments.** `judgments.jsonl`, 3 lines, mtime `Sep 4 01:42`, every row
`{"candidate": "dana-okonkwo-reyes-001", "judgment": "floated", "machine": null, "unlisted": true}`.

**The mechanism that explains the whole thing.** `record_judgment`'s `unlisted` path never looks the
candidate up in the bench, so an id with no profile behind it writes cleanly and returns a valid
row. "Dana" existed as a string in three ledger rows and nowhere else. Nothing was corrupted and
nothing was faked by the service — the caller used the one door it had.

**Unanswerable — who called.** Established from the code, not from failed searching: one shared
token, no logging middleware, proxy-only IPs, no row provenance. Reported as the finding rather than
as a gap in the investigation.

## The two corrections that mattered more than the answers

1. **"A real candidate ranked against three fixtures"** was wrong in both halves — the candidate was
   also invented (a model wrote it, the operator pasted it into an email body). Synthetic against
   synthetic. Worth checking who *sourced* each side before characterising a run.
2. **A file mtime is corroboration, not attribution.** `Sep 4 01:42` sits inside the leg's reported
   window, which is consistent with the leg. It is one number for the last of three appends, and
   nothing on the server distinguishes callers, so it cannot attribute. The reporting session was
   about to write "proven"; the evidence supports "consistent with".

## Disclosed contamination

Machine `83e220f77d6668` was started twice and stopped twice, and two SSH sessions were opened. All
four actions are in the machine's log and are the auditor's, not a caller's. None was an HTTP
request to `/mcp`.

## The reusable order

Read the code → free metadata → volume only if the question survives → state the absences as
findings → disclose what you did → phrase timestamps as corroboration.
