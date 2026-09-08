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
3. **Read the code before the data.** What a tool *can* do bounds what any caller can have done.
   `../recruiting-service/references/tool-contract.md` has the served tools — count them live
   (`tools/list`) rather than trusting a number here. **Since #61 no served tool writes anything a
   caller owns**: not the ledger, not a pool record, not a bench record. The only durable writes
   the served surface makes are the corpus's own derived caches — the embedding cache `match.py`
   writes beside the pool or the bench — and one ranking trace per ranking under
   `$RECRUITING_RANKINGS_DIR`.

   Check it in two greps, because this server writes two ways and **either grep alone is blind to
   half of it**:

       # (a) in-process, through a file handle
       grep -nE "write_text|open\(.*['\"]w|copyfile|symlink" mcp/server.py

       # (b) through a subprocess, by handing a rendered script a path to write to
       grep -n "_run(\|--ledger" mcp/server.py

   **(a)** Every hit must write inside a `tempfile.TemporaryDirectory()` — its own, or one handed
   in as a `tmp: Path` from the frame above (`_pool_without` takes one from `_rank_full`; check the
   caller, not just the hit) — or be `_write_trace`, whose destination is `_rankings_dir()`. A hit
   writing anywhere else is the finding.

   **(b)** is the half that matters, and the half a file-handle grep cannot see: every durable
   write this server has ever made to a caller's file went through argv, not through a file
   handle. Of the rendered scripts, only `record.py record` writes, and it writes where `--ledger`
   points. That argument must be a path built inside a `TemporaryDirectory`
   (`_shaped_row`). `gaps.py gaps --ledger` reads and does not write — check the verb, not the
   flag.

   **The negative control, and it is why this check is worth running.** Run (b) against a pre-#61
   `mcp/server.py` (`git show <sha>:mcp/server.py | grep -n -- --ledger`) and it fires:
   `record --ledger str(_ledger())` — the append to `/data/judgments.jsonl` that #61 removed. Run
   (a) against that same tree and it comes back clean, three hits, all inside temporary
   directories. **An auditor running only (a) would have certified "no served write" on the exact
   tree where the write was.** If you ever find yourself reporting this property from one grep,
   you are reporting the shape of the check, not the state of the code.

   The deployed half is static, in this repository: neither `Dockerfile` nor `fly.toml` sets
   `RECRUITING_JUDGMENTS` any more, so nothing served reads or writes `/data/judgments.jsonl`.
   Confirm the image is current (check 2 above) before believing any of it.

   **`reload_inputs` (#62) adds no hit to either grep, and that is the point of running them
   rather than reading its name.** A tool whose whole job is inputs is exactly the one you would
   expect to write, and it does not: it opens every declared input with `read_bytes`/`read_text`
   and returns what it read. `state://contract` is a resource and reads one file. Run both greps
   against this tree and against the pre-#62 tree; the hit lists are identical.

   **It holds nothing between calls either, which is why the clause below still says so.** The
   first draft of #62 kept the previous snapshot in a module-level table; both gate reviewers
   blocked it and it was removed before merge. If you ever find a module-level mutable in this
   file, that is a finding — `mcp/server.py`'s own section banner names the three reasons.
4. **Served skills match the lock.** `resources/list` should carry one `SKILL.md` + one `_manifest`
   pair per directory under `skills/` (nine as of this file's own last edit — count it live, the
   same "trust the walk, not a number" rule as `tools/relock.py`), and each `SKILL.md`'s content
   should match what `skills-lock.json` has stamped. A served skill that disagrees with the lock is
   a deploy running stale content; a lock entry with no served resource is a skill nothing can read
   at all.
5. **Ask the machine what it thinks it has, before you go and look (#62).** Two surfaces answer
   without an SSH session, and either one beats a guess about the volume:

   - Read the **`state://contract`** resource. It is the machine's own statement of what it owns
     (nothing), what it expects the practice to bring, and what it rebuilds. Compare its
     `expected_from_agent` blocks against what the image and the volume actually carry — a block
     declared there and absent on disk is the ordinary state on this deployment, not a finding
     (`.dockerignore` keeps `profiles/` and `judgments.jsonl` out of the image on purpose), but it
     is the state you should be able to *state*, not discover.
   - Call **`reload_inputs()`**. One row per declared input with `present`, `count` and `sha256`
     under `after`, plus a `snapshot` object to carry. This is the cheapest honest answer to "is
     this machine reading what we think it is reading", and it costs one request and no SSH
     session. It is **read-only and pure compute** — it refreshes nothing and remembers nothing.
     Pass a previous call's `snapshot` back as `since` to get `before`/`changed`; with no `since`
     every `changed` is false, which is the absence of a comparison and not the absence of a
     change. **Note for an auditor specifically:** since the baseline is the one YOU carry, two
     calls of your own bracket exactly the window you are auditing, and no other holder of the
     bearer token can consume your comparison out from under you. `changed: false` still never
     means *this machine is current with the repository* — only the served SHA (check 2)
     answers currency.

   Both are new in `contract.json` 2.1.0, and both are read-only — running them is not a
   production write, though `reload_inputs` will wake a stopped machine the same way check 2 does.
6. **Volume last, and only if you must.** `scripts/volume-inventory.sh` starts the machine, reads,
   and stops it. That is a production action — see the contamination warning below.

**What wave 5 declares here (#25, #61, #62):** no composed lifespans (nothing on this server holds
state across calls); the scope rule is the `candidate_id` argument, `"bench"` as the session
default; `surfaces.sourcing` → `coverage_report` and `surfaces.bench` → `search_plan` are declared,
`surfaces.targets` deliberately is not, so `list_targets`/`upsert_target` are never on the tool
list to audit; and no served tool writes anything, so `make_judgment` returns a judgment row rather
than appending one. **Do not read `state://contract`'s `targets` entry as that decision being
reversed** — the manifest declares what the AGENT owns and publishes no tool at all, where
`surfaces.targets` in the generator's sense publishes `upsert_target`. Two senses of one word; the
tool list is the one that settles it, and `upsert_target` is not on it. See
`../recruiting-service/references/tool-contract.md`'s own wave-5 section for the full statement.

**What that changes for an audit of the volume.** The question "who wrote these rows" no longer has
a version this deployment can even be suspected of: no served tool appends to a ledger, so a
judgment row's provenance is a commit in the practice's own repository, where an author and a date
do exist. What the volume holds is the corpus and derived caches — `/data/pool`, `/data/profiles`,
the embedding caches, and `/data/rankings`, one JSON file per ranking. A trace under
`/data/rankings` carries the query record, every ranked row, the `k` the caller was actually shown
and the timestamp it was written — so it is evidence that a ranking happened, what it saw, and how
much of it reached the caller. It is still not evidence of **who** asked, for the same structural
reason everything else here is not. Those four fields exist for this reader: `_write_trace` in
`mcp/server.py` names the audit as their consumer, so a change to them should reach this file. An old `/data/judgments.jsonl` left over from before #61 is inert:
nothing reads it, nothing writes it, and its mtime dates the last write by a surface that no longer
exists.

## What this machine can reach

`deploy.md`'s "egress compromise" section and `fly.toml`'s header comment are the source of truth,
not this skill — read them there before restating a host as reachable or not. As of #95 (the
2026-09-08 ruling): three board hosts (`boards-api.greenhouse.io`, `api.ashbyhq.com`,
`api.lever.co`) by construction, plus `efts.sec.gov`, `globenewswire.com` and `prnewswire.com` when
`$SIFT_RECRUITING_CONTACT` is set. Apollo (`api.apollo.io`, `mcp.apollo.io`) is not one of them and
carries no code path from this server at all — that surface is the consuming agent's own toolset
part, on its own machine, with its own key; `connectors/apollo.connector.json` here is a
declaration, never a mount.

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

- **`references/fly-metadata.md`** — every metadata surface this deployment exposes, what each one
  actually contains, and the four it does not have.
- **`references/worked-audit-2026-09-04.md`** — the audit this skill came from: five questions, the
  commands, and which claims survived.
