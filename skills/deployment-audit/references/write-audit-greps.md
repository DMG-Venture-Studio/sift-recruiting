# Read the code before the data — the write audit

What a tool *can* do bounds what any caller can have done.
`../../recruiting-service/references/tool-contract.md` has the served tools — count them live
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
