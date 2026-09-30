# `sourcing.jsonl` — one row per candidate per query

Every query this sweep runs — a board slug hit, the connector `person.search_by_title_at_domain` call, a web-search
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
| `source` | What was actually asked: a board slug's own name (`greenhouse`, `ashby`, `lever`, `workday`) or `people-search` for the second rung. |
| `query` | What was actually asked or matched — not a summary. A board slug hit is the title string or slug asked; a board read that matched on a term-shaped discovery key instead of a title is `<kind>:<the term>` (`what-to-sweep.md`), so a reader can tell the two apart without a tenth key. |
| `returned` | How many of the records this source handed back matched **this row's one candidate** — their own titles or key terms (`what-to-sweep.md`'s union rule). Never the read's raw total copied onto every candidate a shared read served. |
| `new_to_pool` | How many of that candidate's own matches were new to `pool/<candidate>/`. |
| `dead_on_verify` | How many of that candidate's own matches were already closed when the ATS API was asked. |
| `excluded` | How many of that candidate's own matches this sweep's own rules kept out — the agency diversions, both the ones written as `agency_posting` events and the ones dropped with a report line. |
| `scope` | **The one candidate id this row belongs to**, as a one-element array — `coverage.py`'s validated parser requires the JSON type (`_parse_scope`), so a single candidate is still written `["cio-candidate"]`, never a bare string. For a profile carrying `search_plan.lanes` (#153), the one element is `"<candidate>/<lane id>"` instead of the bare candidate id — a sweep run for that lane's own titles and boards, never the whole plan's. |

## One board read, more than one candidate (#105)

Sweeping for several profiles at once unions their titles into one board fetch
(`what-to-sweep.md`), but the row it produces is never shared: **a query that served N candidates
writes N rows** — same `sweep`/`motion`/`source`/`query` across them when the literal query was
the same for each, one `coverage.py record` call per candidate — and every row's four counts are
that candidate's own share of what the read actually matched for them, never the whole read's raw
counts.

Worked example: one Greenhouse read serves `priya-backend-ic` (stack term: Laravel) and
`dana-enterprise-cio` (title: CIO). The board returns 14 postings; one of them — a Laravel backend
seat with no matching title — is new to the pool and matches only priya's stack term. Two rows, not
one:

```json
{"sweep": "2026-09-08T09:00Z", "motion": "posted-demand", "source": "greenhouse",
 "query": "stack:laravel", "returned": 1, "new_to_pool": 1, "dead_on_verify": 0,
 "excluded": 0, "scope": ["priya-backend-ic"]}
{"sweep": "2026-09-08T09:00Z", "motion": "posted-demand", "source": "greenhouse",
 "query": "title:CIO", "returned": 0, "new_to_pool": 0, "dead_on_verify": 0,
 "excluded": 0, "scope": ["dana-enterprise-cio"]}
```

Before this ruling, one row scoped `["priya-backend-ic", "dana-enterprise-cio"]` credited dana's
own coverage reading with the Laravel seat too — a candidate reading `HEALTHY` off a record she
could never take (`field-reports/2026-09-08-v2-acceptance/05-coverage.md`, the finding that
produced this rule).

**`coverage.py`'s validated writer is rendered into this repository**, at
`skills/recruiting-support/scripts/coverage.py` — see `agency-domains.md`. Append through its
`record` verb, one row per candidate, one call each: sorted keys, and never a tenth key or a renamed
one of these nine. Its own validation holds the arithmetic: no disposition (`new_to_pool`,
`dead_on_verify`, `excluded`) may exceed `returned`.
