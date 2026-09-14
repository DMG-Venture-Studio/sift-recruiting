---
name: deployment-audit
description: Audit the deployed sift-recruiting service on Fly — what is on the volume, what changed and when, what the machine did, and what the deployment structurally cannot tell you. Use when someone asks "did an agent really call this", "who wrote these rows", "what is actually in the pool right now", or when reconciling a claim about the hosted service against evidence. Read before answering any question about the live deployment from memory.
generated_from: hand-built 2026-09-04 from a live access audit that refuted one claim, confirmed two, and established that caller attribution is impossible on this deployment
---

# Auditing the deployed service

Answer with measured output or do not answer. This skill exists because a question was asked about
the hosted service — *did an agent reach it and write?* — and every plausible answer from memory was
wrong in a different direction.

## The one thing to know before you start

**This deployment cannot tell you who called it.** Not "has poor logging" — cannot, structurally:

- One shared bearer token, no scopes, no expiry, no issuer. Every holder is the same principal.
- No logging middleware. Uvicorn's default access log is all there is, and its peer address is
  always the Fly proxy — never the caller.
- No author, session or client field on any stored row. `recorded` is a caller-supplied ISO **date**.
- Log retention is one boot window. There is no sink and no archive.

So an audit here can establish **what** is on the volume and **when** a file last changed. It can
never establish **who**. Say that plainly at the top of any finding; it is usually the finding.

## The order that works

1. **Metadata first, without touching the machine.** `scripts/machine-metadata.sh` — app state,
   machine state and `LAST UPDATED`, the retrievable log window, volume snapshots. Costs nothing,
   starts nothing, and often answers the question.
2. **Is the served code even current?** `scripts/served-sha.sh` — `/health` reports the SHA and
   branch its image was built from (#26); this compares that against `origin/main`. Needs
   `$SIFT_RECRUITING_MCP_TOKEN` and wakes a stopped machine, same as any real caller's request —
   no SSH session, nothing to disclose beyond the one request. Run this before trusting any other
   finding: an audit of a drifted image is an audit of the wrong code.
3. **Read the code before the data.** What a tool *can* do bounds what any caller can have done —
   the served tools are `../recruiting-service/references/tool-contract.md`; two greps over
   `mcp/server.py`, a negative control against a pre-#61 tree, and how `load_corpus` (#157) is the
   one tool that IS meant to write durably, and where that write is confirmed to land.
   `references/write-audit-greps.md`.
4. **Served skills match the lock.** `resources/list` should carry one `SKILL.md` + one `_manifest`
   pair per directory under `skills/` (count it live, the same "trust the walk, not a number" rule
   as `tools/relock.py`), and each `SKILL.md`'s content should match what `skills-lock.json` has
   stamped. A served skill that disagrees with the lock is a deploy running stale content; a lock
   entry with no served resource is a skill nothing can read at all.
5. **Ask the machine what it thinks it has, before you go and look (#62).** `state://contract`
   beats a guess about the volume; reading it is not a production write. `reload_inputs()` used to
   sit beside it here — it is gone (#157), and there is no read-only replacement for what it
   answered. `references/reading-the-machine-state.md`.
6. **Volume last, and only if you must.** `scripts/volume-inventory.sh` starts the machine, reads,
   and stops it. That is a production action — see the contamination warning below.

**What wave 5 declares here, and what it changes for an audit of the volume** — no composed
lifespans, the scope rule, which surfaces are and are not on the tool list, and why "who wrote these
rows" now traces to a commit rather than the deployment. `references/wave-5-declarations.md`.

## What this machine can reach

`deploy.md`'s "egress compromise" section and `fly.toml`'s header comment are the source of truth,
not this skill. `references/reachable-hosts.md`.

## Contamination — you are in the evidence now

Starting the machine and opening an SSH session writes lines into the same log you are reading.
They are yours, not a caller's, and they are *not* `/mcp` requests. **Disclose every action you took
when you report**, with timestamps, so the next reader can subtract you. An audit that quietly
alters what it measures is worse than no audit.

## Reading a timestamp honestly

A file mtime is one number for the **last** write to that file. If three rows were appended, the
mtime is the third append and says nothing about the first two. It can be *consistent with* a
window; it cannot attribute anything to a caller, because nothing on this server distinguishes
callers at all. The correct phrasing is "consistent with, and nothing on the server contradicts it"
— never "proves".

## Read next

- **`references/write-audit-greps.md`** — read at step 3, before trusting any claim of "no served
  write".
- **`references/reading-the-machine-state.md`** — read at step 5, before touching the volume.
- **`references/wave-5-declarations.md`** — what the served surface does and does not own; read
  once, before writing up a finding about who wrote what.
- **`references/reachable-hosts.md`** — read before naming a host as reachable or not.
- **`references/fly-metadata.md`** — every metadata surface this deployment exposes, what each one
  actually contains, and the four it does not have.
- **`references/worked-audit-2026-09-04.md`** — the audit this skill came from: five questions, the
  commands, and which claims survived.
