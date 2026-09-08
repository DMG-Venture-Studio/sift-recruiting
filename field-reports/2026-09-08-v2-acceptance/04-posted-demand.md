# `posted-demand` — the sweep record, 2026-09-08

Run for all three fixture plans at once, per `search-init`'s sweep order. Every call free.

## Step 0 — slot resolution, and the rung that is missing

1. **Operator direction:** none given.
2. **A plausibly matching attached MCP:** none offered; nothing adopted.
3. **Rung 1 — the repo's own board APIs.** Tools filtered on tags, not names:
   `list_board_openings` carries `capability:record-source` and `check_posting_still_open` carries
   `capability:record-verifier`. **This rung reads one named employer's board and discovers
   nothing** — it needs a slug to start from.
4. **Rung 2 — `vendor_people_search`.** `bindings.json` names it in the `record-source` slot, and it
   is the rung that finds employers *currently posting* a swept title **without** a slug. **It is
   not reachable from this repository.** The owner's ruling of 2026-09-08 (#95) makes Apollo the
   consuming agent's toolset part; `connectors/apollo.connector.json` stays as the declaration and
   nothing here mounts, proxies or reaches it. That part is not built yet.
5. **Rung 5 — web research**, used once, for the planted fixture below.

**The consequence, stated plainly, because it is this condition's real finding.** With rung 2 gone,
rung 1 can only read boards whose slugs the practice already holds. The practice holds two
(`greenhouse/betterhelpcom`, `greenhouse/hiddenlayer`) and gained a third self-hosted board from
this morning's `hiring-triggers` run (BrightPlan). A title-led sweep across a market is not a thing
this repository can do today, and no amount of careful reporting turns three boards into one.

## What was swept, and what came back

The nine swept titles are the three plans' own `search_plan.posted_demand.titles`, unioned:
CIO · Chief Information Officer · SVP Technology · COO · Chief Operating Officer · EVP Operations ·
Senior Laravel Engineer · Staff Backend Engineer · Senior PHP Engineer. `boards` is `"all"` on all
three plans, so nothing restricted the hunt except what could be reached.

| source | query | returned | matched a swept title | new to pool |
|---|---|---|---|---|
| greenhouse | `betterhelpcom` | 15 | **0** | **1** |
| greenhouse | `hiddenlayer` | 12 | 0 | 0 |
| employer-careers-page | `brightplan.com/current-openings` | 3 | 0 | 0 |
| planted-fixture | `Senior Laravel Engineer` | 1 | 1 | 0 (diverted) |

**Zero of thirty real postings matched a swept title, and one of them was still the right seat.**
BetterHelp's *Full Stack Software Engineer* (Greenhouse req `5395576008`) is not in the title
vocabulary — and its own posting states *"Backend: Linux, nginx, **Laravel (PHP)**, MySQL, Redis"*,
which is exactly `priya-backend-ic`'s stack. **A title-only sweep would have missed it.** It was
found by reading the board the sweep had already fetched, which is what the honesty rule *"only
report postings you actually fetched"* buys you when you actually read them. Filed as a finding for
the orchestrator, not fixed here: the sweep's matching step is title-string equality against a plan
whose titles come from a category row, and the stack the plan also carries
(`company_discovery.stack`) is not consulted when reading a board.

## The one new pool record, and its `poster`

`pool/betterhelp--full-stack-software-engineer.json`.

- **`poster: employer`, BY CONSTRUCTION** — the record was verified through BetterHelp's own
  Greenhouse board API, and `poster` was written at the same moment as `verifier`. That is the only
  free case in the JD contract's table; every other value is classified from evidence.
- **`verifier`** is real, not fabricated:
  `{"endpoint": "https://boards-api.greenhouse.io/v1/boards/betterhelpcom/jobs?content=true",
  "locator": "5395576008"}` — the block `check_posting_still_open` itself returned, which came back
  **OPEN** on 2026-09-08.
- **`closes: null`** — the posting states no closing date, and one is never inferred from a posting
  date plus a typical window.
- **`narrative`** is exactly `"<title>. <mandate> <context>"`, rebuilt from the three fields it
  derives from.
- **`seniority: null` and `comp_notes: null`** — the posting states no level, no reporting line and
  no band. Research tasks, not guesses.
- **Read against the input contract by eye before it entered the pool**, and `validate_record`
  returned `conforms: true` with its own honest caveat: it did **not** check the JD field
  vocabulary, the required narrative fields, the query-relative object form or the requirements
  shape (the hand-built `validate` verb retired with the round-5 promotion). Both halves are stated
  because a caller is owed the difference.
- **Graduated onto its target**: `targets/betterhelp.json`'s `postings_seen` row for `5395576008`
  now carries `pool_id: "betterhelp--full-stack-software-engineer"`. Its `first_seen` stayed
  **2026-09-07** — the day it was first seen, which is the one field on that row that cannot be
  recovered if it is overwritten.

`pool/` was gitignored on the day (it is tracked since #118), so the record is committed here as
`pool-record--betterhelp--full-stack-software-engineer.json` beside this file.

## The agency diversion — planted, and said out loud

**The week had none, and the reason is structural rather than seasonal.** A posting read through an
employer's own board API is `poster: employer` by construction, so rung 1 cannot produce an agency
posting *by definition*; the rung that would have (rung 2) is the one that is missing. §11's
condition 4 permits planting one — *"plant one if the week has none"* — and this run did, with the
honesty price paid in full.

Everything about it is in `planted-agency-diversion/`: a README that opens by saying nothing in the
directory is real, the planted posting with `planted: true` on it, and the target the diversion
wrote. Three tells fired (a Bullhorn host — an ATS sold to staffing firms; *"our client"* in the
description; the `company` field naming the staffing firm), so `poster: agency`; the record **never
entered `pool/`**; the employer **was** identifiable from the description, so this is the divertible
case rather than the dropped one; and it became an `agency_posting` event with `implied_seats` read
**off the posting itself** and `decays` set to the posting's **own stated closing date**, never
inferred.

**It is written to a `targets/` directory inside the artifacts folder, not to the practice's own.**
A synthetic company in `targets/` is indistinguishable from a captured one three weeks later, and
`so-what`, `tools/check_targets.py` and the next lane all read that directory. The same checker was
run against it anyway, by importing `tools/check_targets.py` unchanged and pointing it at the one
file:

```
$ uv run --script field-reports/2026-09-08-v2-acceptance/planted-agency-diversion/check_planted.py \
      "$PWD" field-reports/2026-09-08-v2-acceptance/planted-agency-diversion/planted-target/northwind-health-systems.json
field-reports/2026-09-08-v2-acceptance/planted-agency-diversion/planted-target/northwind-health-systems.json: clean
```

`agency-domains.md` was **not** appended to. The rule says a freshly classified domain gets a row —
and a synthetic domain in the practice's own memory of real classifications is exactly the stale
line that file warns silently diverts a real employer later. Named here instead.

## `sourcing.jsonl`

Four `posted-demand` rows, appended through the rendered `coverage.py record` verb, which validates
before it writes. `source: planted-fixture` on the planted row, so no reading can mistake it for a
live source. One `excluded` on that row, for the one diversion.

**One row's `source` is outside the vocabulary the references illustrate**: `employer-careers-page`,
for BrightPlan's self-hosted board. The field is free text and the reference's rule is *"whatever
the report should be able to name when it says one went quiet"*; a self-hosted careers page is not
`greenhouse`/`ashby`/`lever`/`workday` and calling it one would be a lie about which API answered.
Named here so the next reader does not think a fifth ATS appeared.
