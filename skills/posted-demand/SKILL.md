---
name: posted-demand
description: Run a posted-demand sweep for the recruiting pool — find live executive postings for each swept profile's own search plan, verify each against its board's own API, divert agency-placed postings instead of pooling them, and log one coverage row per query. Formerly `sourcing-sweep`, kept here as an alias for one round (spec §9) so field reports and links naming the old skill still resolve. Use when the user asks to hunt roles, refresh the pool, source postings for a candidate, or says "go find JDs". Not for matching or judging — that is recruiting-support's job once records exist.
capability_slots:
  - name: record-source
    intent: returns open executive postings matching a profile's search plan
    cardinality: many
    required: true
  - name: record-verifier
    intent: confirms a single posting is still live at its source
    cardinality: one
    required: true
generated_from: hand-built 2026-08-28 (the #405 worked-example reflection; the field runs' third re-improvised brief, made durable); revised 2026-09-01 by the round-5 promotion for the verifier and closes capture (#425, #431) and bench-derived segments (#432); renamed from sourcing-sweep and rebuilt onto each profile's search_plan by #18 (recruiting v2 wave 4, cycle 8, 2026-09-07 — spec §4.2)
---

# Posted demand — hunt, verify, format

One sweep = read each profile's own plan for what to ask, find candidate postings against it,
verify every one against its board's own API, classify who placed it, format the survivors to the
JD input contract, and hand them to validation. The 2026-08-28 field runs measured why verification
is load-bearing: 21% of pooled postings died within one day, and every dead one had looked fine in
stale HTML.

## Step 0 — slot resolution, every sweep, in this order

1. **Operator direction wins outright.** If the operator has said "source from Loxo" or "use
   this MCP for postings", that binding takes the `record-source` slot — no second-guessing.
2. **A plausibly matching operator-attached MCP is offered, never adopted.** If the session has
   an attached MCP whose tools look like a posting source, name it and ask — silence is not
   consent.
3. **The repo's own server, first rung: the board APIs.** List this repo's MCP tools and filter
   on tags containing `capability:record-source` / `capability:record-verifier` — `list_board_openings`
   and `check_posting_still_open` carry them. Match on the tag, never on a tool's name.
4. **The repo's own server, second rung: `vendor_people_search`.** `bindings.json`'s
   `record-source` slot also names `vendor_people_search` — the Apollo `people_search` endpoint,
   proxied under this repository's namespace, free (`cost: free` on its transform in
   `connectors/apollo.connector.json`). See "The second rung" below for when and how it runs.
5. **Web research is the floor**, under the honesty rules below.

**Provenance is mandatory whatever bound:** the binding that produced a record is written into
that record's `source_url`, `verifier` and `evidence` — a Loxo-sourced JD and a web-scraped JD must never be
indistinguishable in the pool.

## What to sweep — read from each profile's `search_plan`

Titles and boards are no longer a hand-kept section in this file — they come from each profile's
own `search_plan.posted_demand` (`../recruiting-support/references/candidate-profile-contract.md`),
derived by `search-init` from the candidate's category and elicited preferences:

```json
"search_plan": {"posted_demand": {"titles": ["CIO", "Chief Information Officer", "SVP Technology"], "boards": "all"}}
```

- **Read every profile the sweep is being run for** (`profiles/*.json` when the operator means the
  whole bench; the named candidate's file when the sweep is for one person) and pull its
  `search_plan.posted_demand` block. `titles` is the query vocabulary; `boards` is either `"all"`
  (no board restriction — hunt broadly) or a stated list to restrict to.
- **A profile with no `search_plan` refuses this sweep by name.** Say exactly what is missing and
  point the operator at `search-init` (#24) to derive one — do not invent titles or boards from the
  profile's `market` or from this skill's own judgment. `search-init` is what turns a category and
  elicited preferences into a plan; this skill only reads one.
- **A `search_plan.written` date that predates the profile's `elicited` date is stale**, per the
  same contract — the plan was derived from answers that have since changed. Say so and refuse the
  same way, pointing at `search-init` to re-derive it, rather than sweeping on a plan that no longer
  reflects what the candidate said.
- **Sweeping for more than one profile at once unions their titles** and reports per-profile
  `scope` on every `sourcing.jsonl` row (see below), so a query's origin is never lost even when
  two candidates share a title.

## The board APIs — always beat stale HTML

Verified the hard way (the Ashby lesson: HTML said open, the API said closed):

| Board | Endpoint |
|---|---|
| Greenhouse | `https://boards-api.greenhouse.io/v1/boards/<slug>/jobs` (add `?content=true` for descriptions) |
| Ashby | `https://api.ashbyhq.com/posting-api/job-board/<slug>` |
| Lever | `https://api.lever.co/v0/postings/<slug>?mode=json` |
| Workday | the tenant's CXS endpoint: `https://<tenant>.wd<N>.myworkdayjobs.com/wday/cxs/<tenant>/<site>/jobs` (POST, JSON body) |

A posting found anywhere else gets its company's board slug hunted and re-verified through the
API before it enters a sweep's results.

## The second rung — Apollo people-search, zero credits

`vendor_people_search` finds employers **currently posting** a swept title even when the sweep has
no board slug for them yet — a different failure mode than the first rung, which needs a slug to
start from. Filter on `q_organization_job_titles` (the profile's `search_plan.posted_demand.titles`)
and `organization_job_posted_at_range` (a recent window — days, not months, since a stale posted-at
range returns employers who are no longer hiring). It is the same endpoint `counterparty-source`
uses for "who holds this title at this domain" — here it is asked "which employers are posting this
title" instead, and it costs nothing either way.

**This rung only ever names an employer — it never itself becomes a pool record.** Every company it
surfaces goes through the same board-slug hunt and ATS re-verification as any other lead: find the
employer's own board, call the board API, and only a record that survives that call (or is honestly
marked HTML-only per the honesty rules) reaches formatting. A `vendor_people_search` hit with no
discoverable employer board is exactly the `poster: agency` or unidentifiable-employer case below —
it is evidence a title is being hired for, not evidence of who to pool.

## Honesty rules

- **Only report postings you actually fetched.** A short honest list beats a padded one — never
  fill a quota with unverified links.
- **Board API beats stale HTML**, always. If only HTML exists, say so in the record's evidence
  and expect the verifier to be the tiebreaker.
- **Every structured field is sourced or null** — the JD input contract's rule; the sweep never
  invents `company_stage` from vibes (see `../recruiting-support/references/company-research-moves.md`).

## `poster` — who placed this posting, and the agency diversion

Every survivor gets `poster` before it can enter `pool/` — the full rule and value table are
`../recruiting-support/references/jd-input-contract.md`'s; this is how a sweep applies it:

- **By construction:** a posting verified through the employer's own board API (`list_board_openings`
  / `check_posting_still_open`) is `poster: employer` at the same moment `verifier` is written — no
  separate classification step.
- **Everything else is classified from evidence.** Check `references/agency-domains.md` first — a
  domain already classified there is the fast path, but **re-read the posting anyway**; the file is
  never the verdict. Otherwise apply the tells in the JD contract (agency ATS domain, "our client"
  language, the `company` field naming a staffing firm, no discoverable employer board) or the
  platform tells in `agency-domains.md`. The moment a domain is freshly classified, append a row to
  `agency-domains.md` with its evidence — that is what makes the second encounter fast.
- **`poster: agency` never enters `pool/`.** If the employer can be identified from the posting,
  write it instead as an `agency_posting` event onto that employer's target in `targets/`, per
  `../hiring-triggers/references/target-contract.md` and the `posted-demand` row in
  `../hiring-triggers/references/source-rules.md` (entity = the employer; `implied_seats` read off
  the posting itself, not the source-rule row; no confirmation move needed — the posting is the
  evidence; `decays` is the posting's own stated closing date, or `null`, never inferred). If the
  employer cannot be identified, drop the record and say so as **one line in the sweep report** —
  never a silent drop.
- **`confidential` and `aggregator`** follow the JD contract's table exactly — an aggregator that
  can be traced to its origin is re-classified as whatever the origin is, never left as `aggregator`.
- **Nobody has established it yet is `null`**, said honestly in the sweep report — never defaulted
  to `employer`.
- **Either disposition is counted**, whether it became a target event or was dropped: one `excluded`
  on that query's `sourcing.jsonl` row (below).

## `sourcing.jsonl` — one row per query

Every query this sweep runs — a board slug hit, an Apollo `vendor_people_search` call, a web-search
fallback — appends one line to `sourcing.jsonl` (repository root) with **exactly** these nine keys,
the shape `references/agency-domains.md` states and the merged `coverage.py` module reads (the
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
| `query` | The literal title string or slug asked — not a summary. |
| `returned` | How many records that source handed back. |
| `new_to_pool` | How many were new to `pool/`. |
| `dead_on_verify` | How many were already closed when the ATS API was asked. |
| `excluded` | How many this sweep's own rules kept out — the agency diversions, both the ones written as `agency_posting` events and the ones dropped with a report line. |
| `scope` | The candidate id(s) this query was run for. |

**`coverage.py`'s validated writer is not rendered into this repository yet** — see
`references/agency-domains.md` for why. Until it lands, append the JSON line by hand: one query, one
line, sorted keys, and never a tenth key or a renamed one of these nine. Hold its arithmetic by hand
too: no disposition (`new_to_pool`, `dead_on_verify`, `excluded`) may exceed `returned`.

## Formatting the survivors

One JSON per role per `../recruiting-support/references/jd-input-contract.md` — prose `mandate`
and `context` (rewritten, not bullet salad), structured fields evidence-backed, `retrieved` set
to today, requirements captured as gates when the posting states hard credentials.

Four fields the sweep is uniquely able to fill, because it is the step that actually fetched the
posting. Nothing downstream can recover any of them:

- **`narrative`** — `"<title>. <mandate> <context>"`, verbatim. This is the field the ranking
  embeds; a record without it is refused by `match.py rank`, and one out of step with its three
  sources ranks on text that is no longer in the file.
- **`verifier`** — `{"endpoint": "<the board API URL you actually called>", "locator": "<the
  posting id that appeared in its response>"}`. Write it from the verification you already did:
  `check_posting_still_open` returns exactly this block. With it, `verify.py` settles liveness in
  one API call against the source of truth; without it, `verify.py` falls back to fetching the
  page, which is how ten of thirty-five records came back UNVERIFIABLE in the 2026-08-28 runs. A
  record verified only through HTML gets **no** `verifier` — a fabricated endpoint is worse than
  none, because the fallback is honest and a wrong endpoint is not.
- **`closes`** — an ISO date, **only when the posting states one**. Absent otherwise. Never
  inferred from a posting date plus a typical window; `verify.py` reports roles closing within 14
  days off this field, and an inferred deadline is an alarm nobody set.
- **`evidence`** — as before: the URL and note behind every structured claim.

Check every file against the input contract **by reading it** before it touches `pool/`. The
enum vocabulary, the required narrative fields and the requirements shape are no longer machine
checked (the hand-built `validate` verb retired with the promotion; dmg-sift #465); the MCP
server's
`validate_record` checks what the rendered scripts require and names what it did not check. The
pool never receives a record nobody read.

## After the sweep

Report: which profiles' plans this sweep read, how many queries ran across both rungs, how many
candidates found, how many survived verification, how many conformed, how many carry a `verifier`
and how many state a `closes`, how `poster` broke down (including every agency diversion and
whether it became a target event or was dropped), and which bindings served each slot. Then
recruiting-support takes over for matching and judgment.
