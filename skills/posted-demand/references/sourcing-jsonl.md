# `sourcing.jsonl` — one row per query

Every query this sweep runs — a board slug hit, an Apollo `vendor_people_search` call, a web-search
fallback — appends one line to `sourcing.jsonl` (repository root) with **exactly** these nine keys,
the shape `agency-domains.md` states and the merged `coverage.py` module reads (the
field names are the corrected ones — `excluded` and `scope`, not the v2 spec's worked example, which
used `agency` and `candidate_scope`; `agency-domains.md` explains why the code, not the spec
illustration, is authoritative):

```json
{"sweep": "2026-09-07T14:00Z", "motion": "posted-demand", "source": "greenhouse",
 "query": "CIO healthcare", "returned": 14, "new_to_pool": 2, "dead_on_verify": 3,
 "excluded": 1, "scope": ["cio-candidate"]}
```

| key | what this sweep writes |
|---|---|
| `sweep` | This sweep's own ISO timestamp — the same value on every row of one sweep. |
| `motion` | Always `"posted-demand"` for this skill. |
| `source` | What was actually asked: a board slug's own name (`greenhouse`, `ashby`, `lever`, `workday`) or `apollo-people-search` for the second rung. |
| `query` | What was actually asked or matched — not a summary. A board slug hit is the title string or slug asked; a board read that matched on the plan's `company_discovery.stack` instead of a title is `stack:<the term>` (`what-to-sweep.md`), so a reader can tell the two apart without a tenth key. |
| `returned` | How many records that source handed back. |
| `new_to_pool` | How many were new to `pool/`. |
| `dead_on_verify` | How many were already closed when the ATS API was asked. |
| `excluded` | How many this sweep's own rules kept out — the agency diversions, both the ones written as `agency_posting` events and the ones dropped with a report line. |
| `scope` | The candidate id(s) this query was run for. |

**`coverage.py`'s validated writer is rendered into this repository**, at
`skills/recruiting-support/scripts/coverage.py` — see `agency-domains.md`. Append through its
`record` verb, one query, one call: sorted keys, and never a tenth key or a renamed one of these
nine. Its own validation holds the arithmetic: no disposition (`new_to_pool`, `dead_on_verify`,
`excluded`) may exceed `returned`.
