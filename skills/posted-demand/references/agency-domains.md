# Agency domains — the list the sweep grows

`poster: agency` records never enter `pool/`
(`../../recruiting-support/references/jd-input-contract.md`). This file is what makes that rule
fast on the second encounter.

**No maintained public list of agency domains exists.** The research behind the rule (2026-09-03)
turned up one gist from 2012 with about forty entries and nothing current. So there is nothing to
import: the classifier is the evidence rule in the JD contract, and this list is the memory of what
that rule has already decided.

**The list is a fast path, never the verdict.** A domain here means "this was classified before,
and here is the evidence" — re-read the posting anyway. Staffing firms are bought, rebranded and
occasionally become employers with real boards of their own, and a stale line here silently diverts
a real seat into `targets/` where nobody ranks it.

## The row

One line per domain, appended by the sweep the moment it classifies one:

| domain | classified | evidence | first seen | last confirmed |
|---|---|---|---|---|
| _(empty — the sweep writes the first entry)_ | | | | |

- **domain** — the posting's own host, not the employer's. Lower-case, no scheme, no path.
- **classified** — `agency` or `aggregator`. Only these two: `employer` and `confidential` are
  properties of one posting, not of a domain, and writing them here would turn a company's own board
  into a list entry that means nothing.
- **evidence** — `{url, note}`, the same shape every structured claim in this repository carries.
  The URL is the posting that made the call and the note is which tell fired ("description says
  'our client'", "company field is the staffing firm itself"). **An entry with no evidence is not an
  entry** — it is a domain someone remembers being suspicious of, which is how a list like this
  starts diverting real employers.
- **first seen** / **last confirmed** — ISO dates. Re-confirm an entry when a sweep hits it again;
  a line whose last confirmation is a year old should be re-read, not trusted.

## Platform tells — a strong signal, not a row

Some applicant-tracking products are sold to staffing firms rather than to employers, so a posting
served off one is almost always agency-placed: **Bullhorn, JobDiva, Loxo, Ceipal, Avionté,
PCRecruiter, Crelate, Recruiterflow.** The employer-side products this repository's sweep already
trusts — Greenhouse, Ashby, Lever, Workday — are the other half of the same signal, and a posting on
one of those with an employer's own slug is `poster: employer` by construction.

Two honest limits on that paragraph. It is a claim about what each vendor sells, **not verified
live in this wave**, so treat a platform hit as the tell that starts the check rather than as the
answer; and a tenant on an agency platform is occasionally an employer running its own recruiting
through it. Confirm on the posting, then write the row.

## How a diversion is counted — the `sourcing.jsonl` row

Every diverted posting is one `excluded` on the sweep's own coverage row. The row is one line of
`sourcing.jsonl` per (sweep, motion, source, query, candidate) — **one candidate, never several**
(#105, `sourcing-jsonl.md`) — and it is the shape the merged `coverage.py` reads (dmg-sift #508) —
nine keys, no others:

```json
{"sweep": "2026-09-03T14:00Z", "motion": "posted-demand", "source": "greenhouse",
 "query": "CIO healthcare", "returned": 14, "new_to_pool": 2, "dead_on_verify": 3,
 "excluded": 1, "scope": ["cio-candidate"]}
```

| key | what this repository writes into it |
|---|---|
| `sweep` | The sweep's own ISO timestamp. Every row of one sweep carries the same one — that is what makes a trend across sweeps computable. |
| `motion` | The motion that produced the row, in this repository's words: `posted-demand`, `hiring-triggers`, `company-discovery`, `candidate-marketing`. |
| `source` | The thing looked at: `greenhouse`, `ashby`, `lever`, `workday`, `hn-algolia`, `apollo-people-search`, `globenewswire/financing`, `edgar/8-k`. Whatever the report should be able to name when it says one went quiet. |
| `query` | What was actually asked or matched — the title string, the board slug, the trigger brief. Not a summary of it. A `posted-demand` board read that matched on the plan's `company_discovery.stack` rather than a title records `stack:<the term>` instead (`what-to-sweep.md`). |
| `returned` | How many of the source's records matched **this row's one candidate** — their own titles or stack terms. A read shared across several candidates writes one row per candidate, each with its own share, never the read's raw total on every row (#105). |
| `new_to_pool` | How many of that candidate's own matches were new. This is the numerator of yield and, summed across a window, the whole thickness number. |
| `dead_on_verify` | How many of that candidate's own matches were already closed when the ATS API was asked. |
| `excluded` | **How many of that candidate's own matches this repository's own rules kept out — which here means the agency diversions**, both the ones that became `agency_posting` events and the ones that were dropped with a line in the report. |
| `scope` | **The one candidate id this row belongs to**, as a one-element array (`[]` for an unscoped sweep run for no particular candidate). A shared board read that served several candidates writes one row per candidate — never one row whose `scope` lists several (#105). |

**Two of those key names differ from the v2 spec's worked row, and the code is right.** The spec
illustrated the third disposition as `agency` and the scope as `candidate_scope`. The merged module
calls them `excluded` and `scope` on purpose: *why* a record was kept out is one domain's concept
and cannot be a field name in a domain-neutral generator, so the field is the neutral one and the
meaning is written down here. Write `excluded`. A row spelling it `agency` is refused by its line
number, and `agency` counted nowhere is a diversion that never happened as far as any reading is
concerned.

The arithmetic the parser enforces: **no disposition may exceed `returned`.** Disjointness is *not*
asserted — whether a posting can be both dead on verify and excluded is this repository's question,
not the module's — so the counts are each checked against the whole and never against each other.

Rows are appended through the rendered verb, which validates before it writes:

```
skills/recruiting-support/scripts/coverage.py record --ledger sourcing.jsonl --motion posted-demand \
    --source greenhouse --query "CIO healthcare" --returned 14 --new-to-pool 2 --dead-on-verify 3 \
    --excluded 1 --scope cio-candidate
```

**`coverage.py` is rendered into this repository**, at `skills/recruiting-support/scripts/coverage.py`
(#65 corrects this paragraph's earlier "not rendered yet" claim) — `tools/render_scripts.py` built it
alongside the other nine. What you must not do is invent a tenth key or a different name for one of
these, because a row nobody can parse is a number silently missing from every window that should
have contained it.
