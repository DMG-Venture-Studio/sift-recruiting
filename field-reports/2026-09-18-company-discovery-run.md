# 2026-09-18 — company-discovery run, `segment` key, scoped to `matt-fili`

**The motion's first run ever.** Before today it had zero rows in `sourcing.jsonl` and had produced
no target, because a stack-only entry refused every leadership candidate
(`2026-09-18-company-discovery-generalization-audit.md`). This is the run the generalization bought.
Credits spent: **0**.

## Step 0 — the plan, the bindings, the key

- **Redeployed first.** Served contract **5.2.0**, served SHA matches `origin/main`
  (`5015a0c`), 17 skills on the index. The Fly token in Doppler is **revoked** — the deploy ran on
  the operator's local `fly auth` login instead. Worth fixing before a headless deploy is needed.
- **`resolve_bindings` over 16 tool names: all nine capabilities resolved, none ambiguous.** First
  time that has been true. `org.search_by_attribute` resolves to the free organization lookup.
- **The key**: `search_plan.company_discovery.keys` is `["segment", "enterprise_system"]`.
  This run used **`segment`**, value *healthcare data & analytics*, read from the profile's own
  `market`. The `enterprise_system` key was **not run**: nothing in the profile names a system of
  record, and the playbook's new question has not been asked. Said rather than guessed.

## What was read, in surface order

| surface | class | result |
|---|---|---|
| this practice's own `pool/`, `staged/`, `archive/` | 7 | 39 distinct companies, every one hiring into this segment — the segment confirmed, and the dedupe list |
| the free Apollo organization lookup | the free confirmation rung | 25 companies on the plan's own headcount bands (`200,1000`, `1000,5000`, `5000,10000`), US |
| each company's own site | 4 | 16 fetched for the segment claim and the board hunt |
| Lever and Greenhouse board APIs | — | 4 boards read, 25 postings |

**Four of the 25 were already on file** — Innovaccer, Norstella, Cotiviti and Komodo Health, all
found by surface 7 before a single outside call. Reading the archive first is what kept them from
being written twice.

## Targets written: 12, all `origin: discovery`

| target | board | postings read |
|---|---|---|
| Arcadia | Lever `arcadia` | 17 |
| Clarify Health Solutions | Lever `clarifyhealth` | 5 |
| MedeAnalytics | Greenhouse `medeanalytics` | 2 |
| Inovalon | Greenhouse `inovalon` | 1 — and it is a "join our talent community" placeholder, not a seat |
| Veradigm · NextGen Healthcare · Honest Health | Workday, found but unreadable | `board: null`, hunt recorded |
| HealthEdge · Edifecs | iCIMS, found but unreadable | `board: null`, hunt recorded |
| Datavant · Health Catalyst · CitiusTech · Integra Connect | no board surface found | `board: null` |

Every one carries `discovery_key.kind: segment` with a dated citation of the company's own site.
`events: []`, `decays: null`, `implied_seats` four empty keys — a discovery target implies no seat
until a real event lands on it.

**Arcadia is the row to look at first.** Seventeen open roles, remote-first, and three of them sit
on the candidate's own titles: *Director, Analytics*, *Principal Product Manager, AI Product*, and
*Staff Applied AI Engineer*. `posted-demand` is the motion that graduates one into `pool/`; this one
stops at the evidence.

**Edifecs is a finding in itself**: its careers path resolves to **Cotiviti's** iCIMS tenant, so
Edifecs is inside Cotiviti — which is already in `staged/`. Recorded on the target rather than
merged, because the ownership relation is a claim this run did not confirm on Cotiviti's own surface.

## Dropped, each with its reason

Never silently. Nine of the 25:

- **Centers for Medicare & Medicaid Services**, **Gates Foundation**, **United Nations Population
  Fund** — a federal agency, a grantmaker and a UN body. Not companies in this segment.
- **Snowflake** — a general-purpose data platform. It appears because healthcare is a vertical it
  sells into, which is the keyword filter's own limitation, not a fact about the company.
- **Medasource** — healthcare IT staffing. The agency case.
- **Indegene**, **EVERSANA** — life-sciences commercialization services. The candidate's stated
  exclusion is explicit: *"I don't want to work in biotech or LS."*
- **Aledade**, **Honest Health** — value-based primary-care enablement, against his stated
  exclusion of `provider`. **Honest Health was written anyway**, because its business is the data
  and analytics layer rather than the care delivery; the boundary is named here rather than settled
  silently, and the mark will state it on any ranking.

## Two prose-versus-checker contradictions, found by running it

Both are the same class as the audit's own finding, and both existed only because this motion had
never run. `tools/check_targets.py` is right in each case and the prose now agrees with it:

1. **`implied_seats: {}`** — the skill and `target-contract.md` both said a discovery target carries
   an empty object. The checker requires all four category keys, which is what makes the fan-out a
   lookup. "No seats" is four empty lists.
2. **`board` named with `postings_seen` empty** — the skill said to leave the list empty when the
   board already carries a matching posting. The checker reds it, correctly: a board you read should
   record what it showed. What discovery does *not* do is graduate a posting into `pool/` — that is
   `posted-demand`'s motion, and `pool_id` stays null here.

## Ledger

Four `company-discovery` rows, `sweep: 2026-09-18T21:40Z`, `scope: ["matt-fili"]`, one per surface
read. `new_to_pool` counts **targets written**, not pool records: this motion writes no pool record
by design.

## Next

`posted-demand` over Arcadia's three matching titles; ask the candidate the systems-of-record
question so the `enterprise_system` key can run; `so-what` over the confirmed targets and the bench.
