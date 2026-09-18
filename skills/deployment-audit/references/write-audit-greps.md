# Read the code before the data — the write audit

What a tool *can* do bounds what any caller can have done.
`../../recruiting-service/references/tool-contract.md` has the served tools — count them live
(`tools/list`) rather than trusting a number here. **Since #61 no served tool writes anything a
caller owns**: not the ledger, not a pool record, not a bench record. The only durable writes
the served surface makes are derived caches a caller can rebuild by calling the same tool
again — the embedding cache `match.py` writes beside a materialized corpus directory and, since
#157, the corpus cache itself under `$RECRUITING_CORPUS_CACHE_DIR` (until 2026-09-17 also one
ranking trace per ranking under `$RECRUITING_RANKINGS_DIR`; that went with the judgment ledger): `load_corpus(records)` is the one tool whose whole
job is to write durably, and it writes back exactly the records the caller just handed it, keyed
by their own content digest — a cache of the call's own argument, not a file anyone owns.

Check it in two greps, because this server writes two ways and **either grep alone is blind to
half of it**:

    # (a) in-process, through a file handle
    grep -nE "write_text|open\(.*['\"]w|copyfile|symlink" mcp/server.py

    # (b) through a subprocess, by handing a rendered script a path to write to
    grep -n "_run(\|--ledger" mcp/server.py

**(a)** Every hit must write inside a `tempfile.TemporaryDirectory()` — its own, or one handed
in as a `tmp: Path` from the frame above (`_pool_without` takes one from `_rank_full`; check the
caller, not just the hit) — or be `_write_trace`, whose destination is `_rankings_dir()`, or be
`_materialize_records`'s one write_text line, whose destination is whatever `directory` its
CALLER passed in. That last one needs one more step than the others (#157): `_materialize_records`
is a shared helper with four call sites — `grep -n "_materialize_records(" mcp/server.py` — and
three of them pass a `tmp / "..."` path from a `TemporaryDirectory()` (scratch, gone when the call
returns). The fourth, in `load_corpus`, passes `_corpus_dir(digest)` — a PERSISTENT path under
`_corpus_cache_root()`, and the one genuinely durable write this server makes. Confirm `_corpus_dir`
only ever resolves under `_corpus_cache_root()` (never a path built from caller input beyond the
digest itself, which is a hex string this server computed, never taken from the caller as a path)
— that is what makes the one durable write safe rather than an arbitrary-path write in disguise.

**(b)** is the half that matters, and the half a file-handle grep cannot see: every durable
write this server has ever made to a caller's file went through argv, not through a file
handle. Of the rendered scripts, only `record.py record` writes, and it writes where `--ledger`
points. That argument must be a path built inside a `TemporaryDirectory`
(`_shaped_row`). `gaps.py gaps --ledger` reads and does not write — check the verb, not the
flag.

**Since 2026-09-17, (b) should find `_run(` hits and no `--ledger` at all.** The judgment ledger
is retired, and `record.py` and `gaps.py` are no longer rendered into this practice — the four
scripts it keeps (`match`, `calibrate`, `verify`, `coverage`) write only derived caches. A
`--ledger` hit on a current tree means a write path came back; that is the finding.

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

**`reload_inputs` is gone (#157) — there is no clone left for it to pull and nothing left for it
to re-read.** It used to add no hit to either grep, which was the point of running them rather
than reading its name: a tool whose whole job was inputs looked exactly like the one you would
expect to write, and it did not. `load_corpus` is the opposite case, worth naming explicitly so
an auditor does not mistake the pattern: its whole job **is** to write, and the grep above is
what confirms that write lands only in the corpus cache, never in a caller's own file.
`state://contract` is a resource and reads one file — run (a) against this tree and check that
its only new hit is the one `_materialize_records` line.

**It holds nothing between calls either, which is why the clause below still says so.** The
first draft of #62 kept the previous snapshot in a module-level table; both gate reviewers
blocked it and it was removed before merge. If you ever find a module-level mutable in this
file, that is a finding — `mcp/server.py`'s own section banner names the three reasons.
