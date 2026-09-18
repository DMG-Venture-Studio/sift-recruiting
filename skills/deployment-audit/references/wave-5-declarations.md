# What wave 5 declares here, and what it changes for an audit of the volume

**What wave 5 declares here (#25, #61, #62):** no composed lifespans (nothing on this server holds
state across calls); the scope rule is the `candidate_id` argument, `"bench"` as the session
default; `surfaces.sourcing` → `coverage_report` and `surfaces.bench` → `search_plan` are declared,
`surfaces.targets` deliberately is not, so `list_targets`/`upsert_target` are never on the tool
list to audit; and no served tool writes anything, so `make_judgment` returns a judgment row rather
than appending one. **Do not read `state://contract`'s `targets` entry as that decision being
reversed** — the manifest declares what the AGENT owns and publishes no tool at all, where
`surfaces.targets` in the generator's sense publishes `upsert_target`. Two senses of one word; the
tool list is the one that settles it, and `upsert_target` is not on it. See
`../../recruiting-service/references/tool-contract.md`'s own wave-5 section for the full statement.

**Since 2026-09-17 there is less still to audit.** The judgment ledger is retired: `make_judgment`
and `gaps_report` are gone, the served surface shapes no row at all, and `/data/rankings` no
longer exists — the volume holds the pushed corpus and its embedding caches, nothing else. The
paragraph below describes the trace directory as it was; a `/data/rankings` found on a volume
today is dead weight from before the retirement, evidence of nothing current, safe to delete.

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
