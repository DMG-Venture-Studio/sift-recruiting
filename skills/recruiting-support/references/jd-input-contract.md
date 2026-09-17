# The JD input contract

One role, one JSON file, in the pool directory. File name: `<company-slug>--<role-slug>.json`.
`<company-slug>` is the same derivation `../../hiring-triggers/references/target-contract.md`'s `id`
row states (lowercase, one trailing legal suffix dropped, hyphens between words), so a company's
target and its postings never fork onto two spellings.
This document is the authority on what each field means and how to fill it honestly — and, since
the round-5 promotion retired the hand-built `validate` verb, it is also the only authority on the
structured vocabulary (dmg-sift #465). **Read a record against this file before it enters the
pool.** The MCP
server's `validate_record` checks what the rendered scripts require (a `narrative` to rank on that
matches its own three sources; the living-pool contract's `id`/`source_url`/`retrieved`/`verifier`/
`closes` shapes) and names what it did not check.

**Readers, so an edit here is not a silent break somewhere else** (convention C2, and C12 for the
two that cross a directory boundary):

- `../scripts/match.py` — reads `narrative` off every pool record and nothing else
  (`TEXT_FIELD = 'narrative'`, `:82`); `id` is read only to name a record in a refusal (`:895`),
  because the id a ranking reports comes from the FILE NAME. That is why the file-name rule above
  is load-bearing rather than a convention.
- `../scripts/verify.py` — the living-pool half: `id`, `source_url`, an ISO `retrieved`, and the
  `verifier`/`closes` shapes. The served `validate_record` reaches this through it, so it cannot
  drift from what the script accepts.
- **`mcp/state_contract.json`'s `pool` block (#118, #123) — the one COPY, and the one to check
  first.** It carries this document's `required_fields`, its `id_rule` sentence, and — since #123 —
  the Owned/Cached table above as `fields.owned`/`fields.cached`, so a cold agent reading
  `state://contract` off the wire learns the shape without fetching a skill. It is a copy across a
  boundary the lock cannot see, and worse than the usual case: this file's directory carries a
  180-day staleness window, and `mcp/state_contract.json` lives outside `skills/` and so carries
  **none at all** — `tools/relock.py` never hashes it. Nothing will ever tell you that copy went
  stale. **Edit the required-field list or the Owned/Cached table here and edit that block in the
  same change.**
- `tools/check_targets.py`'s `check_pool_record` (#123) — reads `mcp/state_contract.json`'s `pool`
  block, never this document directly, and refuses a record missing an owned field or carrying an
  undeclared top-level key.
- `../../posted-demand/` — the `poster` rule and the agency diversion, taken as the whole
  authority rather than copied.
- `pool/README.md` — names this file as the contract, and copies nothing from it.

Two families of fields, and the split is the design:

- **Narrative fields** feed the embedding. Write them as prose faithful to the source material —
  they are what similarity ranks.
- **Structured fields** feed preference annotation. They are compared against the candidate's
  stated preferences — a missing one turns that comparison into "cannot be checked," which the
  agent is told to treat as a reason to enrich the file.

## Required

| Field | Type | What it holds |
|---|---|---|
| `id` | string | Stable slug, same as the file name without `.json`. |
| `title` | string | The role title as the company states it. |
| `company` | string | Company name. |
| `mandate` | string | Narrative: what this executive is actually being hired to do — the first-year mission in the company's own framing. The single most important embedding field; 2–6 sentences. |
| `context` | string | Narrative: the situation around the role — why open, what precedes it, reporting line, team shape. 2–6 sentences. |
| `narrative` | string | **Derived, not authored**: exactly `"<title>. <mandate> <context>"`. This is the field the ranking embeds — one field name on both record classes, because a ranking reads one key off the query and the pool alike. Rewrite it whenever you edit any of the three fields it comes from; a record without it is refused by `match.py rank`. |
| `source_url` | string | Where the JD came from. |
| `retrieved` | string | ISO date the JD was captured. Staleness is real in executive search — `verify.py` reads this key by name and reports anything past 60 days. |
| `first_seen` | string | ISO date this posting was first observed on the company's own board — carried over unchanged from the target's `postings_seen[].first_seen` (`target-contract.md`) the day the posting is formatted into this contract and entered into `pool/`. The unrecoverable fact: a board read three weeks from now cannot tell you when a posting first appeared. |

## Structured (fill what the source supports; null what it does not)

| Field | Values | Notes |
|---|---|---|
| `company_type` | `public_company` \| `private_company` \| `pe_backed` \| `vc_backed` \| `bootstrapped` \| `nonprofit` \| `government` \| `academic_research_lab` \| `corporate_research_lab` \| `consulting_firm` \| `other` \| null | Who owns it. **Only where the record's evidence says** — a subsidiary takes its listed parent's value; null otherwise. See `docs/decisions/2026-09-17-company-type-vocabulary.md`. |
| `company_size` | `1_50` \| `51_200` \| `201_1000` \| `1001_5000` \| `5001_10000` \| `10001_plus` \| null | Headcount band, the `search_plan` bands. Sourced (Apollo, board page, LinkedIn) and cited in `evidence`; null otherwise. |
| `company_stage` | `pre_seed_seed` \| `series_a` \| `series_b_c` \| `late_stage_private` \| `established` \| null | **A rung only where the record cites a round.** A round with no letter ("a round led by General Atlantic") is not a rung — write null. `established` means not on the venture ladder at all: public, PE-controlled, a subsidiary, or a nonprofit. **Null is a result, not a gap** — it marks `cannot_check`, where any real value would assert a stage the record does not support. See `docs/decisions/2026-09-17-company-stage-vocabulary.md`. |
| `first_of_function` | `true` \| `false` \| null | **Is this seat the first or founding leader of its function?** `true` only where the record's own text states it — "first dedicated leader", "build the function from scratch", "greenfield seat", a "newly created seat" with a build-the-function mandate — with the sentence quoted in `evidence`. `false` only where the text states a successor or backfill seat. An existing team is not an existing leader, and the capture's own inference ("effectively the first", "reads as newly consolidated") is not a source: both are null. **Null is a result, not a gap** — it marks `cannot_check`, where a guessed `false` would tell the operator the seat is not a build seat on the strength of text that never said so. The record-side field for a build-then-run seat, which title and stage cannot express. See `docs/decisions/2026-09-17-first-of-function.md`. |
| `sector` | string \| null | **Superseded by `industry` + `vertical` (2026-09-16); kept readable for one cycle, then removed.** It marked satisfied on 17 of 17 pool records — every sweep pulled healthcare — so it carried no information. |
| `industry` | enum \| null | The broad market: `healthcare`, `life_sciences`, `health_insurance`, `fintech`, `insurance`, `industrial`, `energy`, `retail_consumer`, `media`, `public_sector`, `technology`, `professional_services`, `other`. `docs/decisions/2026-09-16-industry-vocabulary.md`. |
| `vertical` | list of enum \| null | The sub-segment within that market, up to 3, stated for the **company** and not the seat: `payer`, `provider`, `pharma_biotech`, `medtech_devices`, `pharmacy_pbm`, `health_tech_saas`, `rwd_data_analytics`, `clinical_research_cro`, `digital_health`, `care_delivery_value_based`, `health_services_consulting`, `serves_healthcare` (a company *outside* healthcare whose customers are in it — the honest replacement for the retired `healthcare_adjacent`, which was being used for health-tech companies that are squarely inside it). `docs/decisions/2026-09-16-vertical-vocabulary.md`. |
| `functional_focus` | string \| null | The functional territory, e.g. `enterprise_systems`, `data_platform`, `commercial_technology`. |
| `seniority` | `c_suite` \| `evp_svp` \| `vp` \| null | As the role reports, not as the title flatters. |
| `remote_posture` | `remote_friendly` \| `hybrid` \| `onsite` \| null | |
| `location` | string \| null | City/region if stated. |
| `comp_notes` | string \| null | Whatever the source states — never inferred. |
| `poster` | `employer` \| `agency` \| `confidential` \| `aggregator` \| null | **Who placed this posting**, not who the job is for. Evidence-backed like every other structured field, and the one whose value decides whether the record may enter `pool/` at all — see below. |
| `fixture` | `true` \| absent | **This record is an example, not a live opening.** Set it on anything seeded for demos, tests or worked examples. The served ranking reads it and puts a warning in the payload naming every fixture it ranked, so a caller cannot report one as a real role \u2014 see below. |
| `evidence` | array of `{url, note}` | Research trail: the PE press release, the funding announcement, the acquisition article that supports `company_type`/`company_stage`. See the research-moves reference. |

## `poster` — who placed this posting, and the agency rule

A pool of postings is only as good as the assumption that a posting means an employer is hiring.
Agencies break that assumption in both directions: the same seat appears four times under four
staffing firms, and a "confidential client, Fortune 500" posting is a fishing trip with no seat
behind it. `poster` is what makes the difference sayable.

| Value | What it means | How it is established |
|---|---|---|
| `employer` | The company that will employ the person placed it. | **By construction** when the record was verified through the employer's own ATS API — the sweep writes `poster` at the same moment it writes `verifier`. That is the only free case; every other value is classified from evidence. |
| `agency` | A staffing, contingency or retained firm placed it on someone else's behalf. | The tells, any of which is enough: the posting domain is an agency ATS (Bullhorn, JobDiva, Loxo) or a staffing firm's own careers site; the description says "our client", "a leading provider", "confidential company"; the `company` field is itself a staffing firm; there is no discoverable employer board for the company named. |
| `confidential` | An employer placed it but withheld its own name. | Employer-controlled surface (their own ATS or corporate domain) with the company deliberately unnamed. Different from `agency`: the seat is real and the board is real, the name is not stated. |
| `aggregator` | The posting was found on a site that republishes other people's postings. | The surface is an aggregator and no original could be found. An aggregator record that *can* be traced to its origin is re-classified as whatever the origin is, and its `source_url` becomes the origin. |
| `null` | Nobody has established it. | Honest, and it means the record has not passed the agency check — say so in the sweep report rather than defaulting it to `employer`. |

**The rule: a record whose `poster` is `agency` never enters `pool/`.** Not filtered at read time,
not marked and shown — it is not written there. What happens instead:

- **If the employer can be identified from the posting**, the record is written to `targets/` as an
  event of kind `agency_posting` on **the employer**, per the target contract and the
  `agency_posting` row in `../../hiring-triggers/references/source-rules.md`. Someone is paying a
  third party to fill that seat, which is a stronger hiring signal than most press events — it is a
  trigger, and it should be treated as one.
- **If the employer cannot be identified**, the record is dropped and the drop is **a line in the
  sweep report** — never a silent skip. A posting that vanishes without a sentence is a seat nobody
  will look for again.

Either way the diversion is counted: one `excluded` on the sweep's own `sourcing.jsonl` row. The
row shape and how to count it are in `../../posted-demand/references/agency-domains.md`, beside the
domain list the classifier grows.

**No maintained public list of agency domains exists** — the research behind this rule (2026-09-03)
found a 2012 gist of about forty. So the classifier is the evidence rule above, plus a list this
repository grows itself: `../../posted-demand/references/agency-domains.md`, which the sweep appends
to every time it classifies one.

## `fixture` — an example record must say so

On 2026-09-04 an agent ranked a candidate against three seeded example JDs and reported them to an
operator as live targets. Every one had `(example)` in its `company`, and **nothing in the tool
response said so** — the payload the agent read was indistinguishable from a real ranking.

So a record that is not a live opening declares it: `"fixture": true`. `match_roles` reads it and
returns a `warnings` entry naming every fixture among the ranked rows.

Two tells are honoured, because the field is new and the fixtures already on disk predate it:

- `fixture: true` — the explicit declaration, and what you write from now on.
- `(example)` anywhere in `company` — this repository's existing convention, kept as a fallback so
  the records already written are covered without being edited.

Neither is inferred from anything else: a real company that happens to be small is not a fixture,
and a record with neither tell is treated as live. **The default is "this is real", so the burden is
on whoever seeds an example to say it is one.**

## Liveness fields — what `verify.py` reads

| Field | Type | What it holds |
|---|---|---|
| `verifier` | `{endpoint, locator}` \| null | The authoritative source that can state whether this posting is still listed: the board API URL the sweep actually called, and the substring (usually the posting id) that appears in that endpoint's response if and only if this role is still listed. `verify.py` settles liveness through it first and falls back to fetching `source_url` when it is absent or unreachable — **never** guessing CLOSED from a fetch failure. Absent on a record verified only through HTML; a fabricated endpoint is worse than none. |
| `closes` | ISO date \| null | The closing date **the posting itself states**. Absent otherwise, and never inferred from a posting date plus a typical window. `verify.py` reports roles closing within 14 days off this field, and the board shows it beside each row. |

## What this record owns, and what it merely caches

**A store owns what cannot be re-fetched; everything else is a dated convenience nobody may trust
stale** — convention C11, `docs/architecture/conventions.md`. `target-contract.md` carries this
split for a target; ruled by the owner (2026-09-09, #123), here is its application to a posting.

| | Fields | Why |
|---|---|---|
| **Owned** | `id`; `first_seen`; `source_url`; `poster`; `retrieved` | Never re-fetchable, even while the posting is live. `id` and the file name are chosen once. `first_seen` is the day this posting first appeared on the company's board — carried over from `postings_seen[].first_seen` and gone from the capture surface within weeks, exactly the reasoning `target-contract.md` states for the same fact before a posting graduates. `source_url` and `poster` are findings about where the posting came from and who placed it — not the posting's own words, and not re-derivable by re-reading the posting. `retrieved` is the fetch date that makes every cached field beside it a dated claim instead of an undated guess. |
| **Cached** | `title`; `company`; `mandate`; `context`; `narrative`; every structured field (`company_type`, `company_stage`, `first_of_function`, `sector`, `industry`, `vertical`, `functional_focus`, `seniority`, `remote_posture`, `location`, `comp_notes`, `remote_from_states`); `requirements`; `evidence`; `fixture`; the liveness fields `verifier` and `closes` | A snapshot of the board **while the posting is live** — re-fetchable by reading the posting again, dated by `retrieved`, and never presented as current beyond that date. See the closing-day rule below. |
| **Read, never stored** | None | Unlike a target's `warmth`, nothing about a pool record is read fresh at render time in place of being written — every field here is either owned outright or a dated cache. |

**The closing-day rule.** The day the board stops answering — a re-read of it (per
`connectors/boards.declaration.json`'s `liveness_check`) reports `CLOSED`, or `source_url` 404s —
every cached field above stops being re-fetchable and becomes,
from that day on, the only copy that will ever exist: the practice keeps the last fetched copy
exactly as it read it, and `retrieved` is what records the day that copy was taken. Nothing else
happens to the record on closing day — no field moves, no key is renamed — because the Owned/Cached
split above already states which fields were never re-fetchable in the first place; closing day is
what makes the Cached fields stop being *re*-fetchable too, and a stale copy someone forgot to date
is worse than the loss of a field.

## Requirements — the gates a role states

`requirements` (optional list) carries what the role *demands* of a candidate, as distinct from
what a candidate prefers: `{"name": "<slug>", "field": "<profile field it checks, usually
credentials>", "requires": ["ASA", "MAAA"]}`. A candidate holding any listed value satisfies the
gate; one holding none is **gated_out** — still shown, marked "ranked but not viable"; a profile
with no such field marks **cannot_check**, never clean.

**As of the round-5 promotion, `rank` does not mark these (dmg-sift #464).** The matching contract
(`contract.json`) declares dimensions for the whole corpus, and a requirement belongs to one
record, so a credential gate only one role states has nowhere to live as a dimension. Keep filling
this field — it is the record of what the role demands — and **read it off the record yourself for
every row you present**, saying what it demands and whether the candidate can answer it. This is the fix for the sharpest failure
in the 2026-08-28 field run: a role whose two satisfied preferences made it the most confident
row in the output, while an unrepresentable credential gate made it the one role the candidate
could not have.

## Query-relative values — when a field's truth depends on who is asking

Any structured field may be an object instead of a scalar:
`{"default": "hybrid", "query_relative": [{"query_field": "location_state", "membership_field":
"remote_from_states", "value": "remote_friendly"}]}` — with `remote_from_states` a sibling list
field on the JD. The effective value is computed per candidate at match time and the record is
never edited: hybrid for everyone, remote for a candidate whose state is listed. Never encode a
fact about one candidate into the pool — that corrupts the record for every other query.

## What honest filling looks like

- A field the source does not support is `null`, and if it matters to the candidate's stated
  preferences, that is a research task (see `company-research-moves.md`), not a guess.
- `mandate` and `context` are rewritten prose, not pasted bullet salad — the embedding matches
  meaning, and a pasted list of 40 requirements buries the mission it needs.
- One file per role even when one company has several roles; the `company` field ties them.

## Worked examples

Three conforming files live in `assets/example-jds/` — one PE-portfolio hypergrowth role, one
corporate post-acquisition role, one consulting variant. Copy their shape, not their content.
