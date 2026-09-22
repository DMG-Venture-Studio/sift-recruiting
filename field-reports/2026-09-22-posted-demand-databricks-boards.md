# 2026-09-22 — posted-demand over the two boards company-discovery found

The Databricks discovery run (`field-reports/2026-09-22-company-discovery-databricks-run.md`)
left two boards with postings near the candidate's lanes. This sweep read both through the board
API and applied the matching rule: a posting matches a plan title when function **and** level
agree; wording never has to (#146).

| board | posting | plan title matched | pooled |
|---|---|---|---|
| Verana Health (greenhouse `veranahealth`) | Senior Director, Data Development — reports to the Chief Data & Science Officer, leads the ML-on-EHR team behind the Qdata products | data-analytics lane: `Head of Data` / `VP Data Products`, same function at senior-director level, a level the pool already holds | **yes** — `pool/verana-health--senior-director-data-development.json` |
| Abacus Insights (greenhouse `abacusinsights`) | Principal Software Architect | none — the posting says "a senior individual-contributor role, not a management track" | no; the judgment is on the target |
| Abacus Insights | Senior AI Engineer | none — a hands-on tech lead, "senior-most technical voice on projects", not the ai lane's `Head of Applied AI` | no; the judgment is on the target |

**The record.** Every structured field is sourced from the posting's own text or null: `vc_backed`
and `late_stage_private` from "a $150 million Series E led by …" (the letter is named); industry
`healthcare` and vertical `rwd_data_analytics` + `digital_health` from "a digital health company …
from an exclusive real-world data network"; `senior_director`; `remote_friendly` with the
twenty-one-state residency list and the fifty-mile hybrid rule in `location`; comp from the stated
national range $209,534–$261,918; `first_of_function` null (nothing says the seat is new);
`company_size` null. One credential gate in `requirements`: a Master's or doctorate in a
quantitative discipline. `first_seen` is the board's own `first_published`, 2026-06-25.

**Verified**: 17 records conform; `check_targets.py` clean; the target's row carries the
`pool_id`. **Credits: 0.** Ledger: two `posted-demand` rows on `greenhouse`, scoped to the
candidate (7 returned / 1 new; 9 returned / 0 new, 2 excluded by level).

## The re-measure

`match.py rank` over the seventeen: **not one row satisfies every stated dimension**; the #1 row
(Pivotal) misses three; no row misses nothing; the closest are **ranks 5, 6 and 13, each missing
one** — and rank 5 is the new Verana row, missing only `functional_focus` (the candidate's stated
want is sales engineering and applied AI; the seat is ML data products). `CLAUDE.md`'s pool line
is updated to these numbers. The pool-shape verdict still fires on `first_of_function`: 3 of 17
satisfy, 13 state no value.

**Two uncomfortable facts for the row**: the stated base range tops out below the candidate's
$250k floor (soft, "trade cash for equity"), and Verana sells real-world data to life-sciences
companies, which his industry exclusion may touch even though the record's own words make it a
digital-health company.

## Next

- `so-what` over `verana-health` × `matt-fili` on the `posting` branch (a live req, re-read today).
- Board hunts on other hosts for the six Databricks targets with none.
