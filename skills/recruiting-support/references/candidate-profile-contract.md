# The candidate-profile contract

One candidate, one JSON file, in the bench directory (`profiles/` by default). The template is
`assets/candidate-profile.template.json`. This document is the authority on the shape, and since
the round-5 promotion retired the hand-built `validate` verb, **read a profile against it by
eye**. The elicitation playbook is the authority on how the *content* gets filled.

## Required

| Field | What it holds |
|---|---|
| `id` | Stable slug, same as the file name without `.json`. |
| `narrative` | Flowing prose: their history as it bears on what they want next, the mandate in their framing, the soft signals. The embedding's text for this candidate — on either direction of the match, and the same field name a role carries for the same reason. |
| `elicitation_status` | `"elicited"` once the playbook has actually been run, anything else (or absent) until then. **Do not float a candidate this does not mark elicited** — the served ranking warns by name, and the retired `float.py` used to refuse outright. A resume-only profile is a real, useful state — it is just not one you may quietly float. |
| `market` | The market this person is in, in their own framing. The sourcing sweep's segments derive from the practice's standing market plus every value stated here, so a new candidate whose market is not in the sweep's list is what makes that list stale. |

## Preferences (optional, but validated when present)

Each entry: `dimension` (one of the JD contract's structured fields — `company_type`,
`company_stage`, `company_size`, `first_of_function`, `sector`, `industry`, `vertical`,
`functional_focus`, `seniority`, `remote_posture`, `location`),
`value`, `weight` (`must` or `want`), `answer_literal` (the candidate's actual words), and a
`kind` — the annotation vocabulary hand-adopted from sift's matching contract (dmg-sift #394):

- **`equality`** (the default) — one stated value, exact match. A boolean field is an equality
  preference (`first_of_function: true`); a record whose value is null marks `cannot_check`, never
  `missed`.
- **`membership`** — `value` is a list; the JD's value need only be in it. This is how "healthcare
  or healthcare-adjacent (serving healthcare counts)" is recorded *as stated* instead of being
  flattened to one term and mis-marked against the candidate's own words.
- **A null `value` is "I don't care yet", and it is honest.** A declared dimension whose
  preference is null marks every row `cannot_check` with the detail *"no preference stated; the
  record is 'vp' — shown, not judged"*: the record's level is stated and no rank is applied. It is
  distinct from the record lacking a value ("the record states no value"), and the two are never
  given the same words. Use it to surface a field before the candidate has decided about it.
- **`exclusion`** — `value` is a list of what the candidate does **not** want; a record is
  satisfied when it holds none of them, missed when it holds any (the mark names which), and
  `cannot_check` when it states no value. `membership`'s mirror, and the honest shape of "not X, not
  Y — everything else is fine": the positive list would be the complement enumerated from the
  corpus, which is the inference rule 3 forbids.
- **`ordinal_within`** — `value` is a `[low, high]` band on an ordered scale (today: `seniority`,
  ordered vp → evp_svp → c_suite); the mark reports distance when outside the band.

A dimension outside the checkable list is a preference nothing can ever check — a fence post, not
a preference. Nothing refuses it any more; you are the check.

## The flat statement of each preference

A ranking reads the wanted value at `query[<field>]` — the same key it reads on the role — so a
profile states each preference **twice, in agreement**: once in `preferences[]` (the elicitation
record: the candidate's own words, the weight, the kind) and once as a flat top-level field
(`"sector": ["healthcare", "healthcare_adjacent", "life_sciences"]`, `"remote_posture":
"remote_friendly"`). `contract.json` names which fields are compared and how.

The duplication is a promotion cost, not a design (dmg-sift #472): the two must not drift, and
nothing checks that they agree. When you edit an elicited preference, edit both, and check the flat value against
`preferences[]` before you rank.

## `category` — which kind of talent this person is

`category` is a **list**, and it is written **only** by the playbook's category step —
elicited, never read off a resume. Its values are the four in
`categories.md`: `ic`, `functional_leader`, `executive`, `over_market_executive`. A person can be
two: a CIO who elicits as open to a founder-adjacent growth-stage seat carries
`["executive", "over_market_executive"]` and gets both configurations.

Like every other elicited value it carries the candidate's own words in `elicitation_notes`
(`"category": {"answer_literal": "..."}`) — the enum is the filing, the sentence is the reason.

A profile with no `category` is a real state, not a broken record: a resume-only profile has not
been asked yet. `contract.json` therefore declares `category` **not required** — the gate is
`search-init`'s, which refuses to write a plan without one and says "run the playbook's category
step", rather than the record writer's.

## `titles` and `stack` — elicited, read by name in `categories.md`'s table

Two flat fields, written **only** by the playbook's category step (they are asked right after
`category`, because the category decides whether `stack` is asked at all) — elicited, never lifted
from a résumé, like every other field on this page:

- **`titles`** — the seat names this person would be posted under, a list of strings, with
  `elicitation_notes.titles.answer_literal` carrying what they actually said. `posted-demand` reads
  it (`categories.md`'s `posted-demand` column, every row: "from the profile"); `search-init`
  derives it into `search_plan.posted_demand.titles`.
- **`stack`** — the named technologies, a list of strings, `null` for a category `categories.md`
  marks with no stack (`functional_leader`, `executive`, `over_market_executive`), with
  `elicitation_notes.stack.answer_literal` carrying what they actually said. `search-init` derives
  it into `search_plan.company_discovery.stack`, and it is the one cell the `ic` row marks
  **required**.

  **A null `stack` is an answer, not a gap** (2026-09-18,
  `field-reports/2026-09-18-company-discovery-generalization-audit.md`). It is one of four
  *discovery keys* — the company attribute `company-discovery` inverts from — and
  `search_plan.company_discovery.keys` names which kinds a category uses. A leader's keys are
  `segment` (from this profile's own `market` and `sector`) and `enterprise_system` (their own
  words about the system of record they have run). Asking a leader for a technology stack to fill
  the field manufactures a preference they do not hold, which is rule 4's inferred-preference
  failure; the category table already answered it.

Both are declared under `contract.json`'s `query_fields` beside `category`, so `validate_record`
sees a wrong shape by name rather than silently accepting one. A profile with a `category` and no
`titles`/`stack` is the same real, un-asked state `category` alone can be — `search-init` is what
refuses on the gap, naming the playbook step, not the record writer.

## `search_plan` — derived by `search-init`, never hand-edited

The per-candidate configuration of the motions: the category's three properties, and what each
motion asks for **this** person.

```json
"search_plan": {
  "written": "2026-09-03",
  "demand_visibility": ["trigger_inferred", "candidate_created"],
  "market_thickness": "thin",
  "buyer": ["ceo_board", "investor"],
  "posted_demand":      {"titles": ["CIO", "Chief Information Officer", "SVP Technology"], "boards": "all"},
  "hiring_triggers":    {"kinds": ["new_ceo", "exec_departure", "pe_platform", "carve_out", "growth_round"], "sectors": ["healthcare", "healthcare_adjacent", "life_sciences"]},
  "company_discovery":  {"keys": ["segment", "enterprise_system"], "stack": null, "stage": ["growth", "hypergrowth"], "headcount": ["200,1000", "1000,5000"]},
  "candidate_marketing":{"buyers": ["pe_operating_partners", "vc_talent_partners", "post_round_ceos"], "comp_structure": {"cash_floor_stated": true}},
  "coverage":           {"window_days": 30, "expected_thickness": 1},
  "lanes": [
    {"id": "data-analytics", "label": "Data & Analytics", "narrative": "...", "titles": ["CIO", "Chief Information Officer"], "boards": "all", "expected_thickness": 1, "derived_from": ["functional_focus: '...'"], "status": "kept", "judged": "2026-09-11", "judged_note": "..."}
  ]
}
```

**`lanes` — one per function, agent-judged before any sweep reads it** (ruled 2026-09-11, #153).
`search-init` clusters `posted_demand.titles` by shared content words and proposes one lane per
cluster, `status: "proposed"`, `derived_from` quoting the exact `answer_literal` it was built from —
never hand-written, never composed. The agent judges each proposed lane (`kept`/`merged`/`dropped`,
`judged`, `judged_note`) before `coverage_report`, `match_roles` or a sweep may read it; a lane still
`proposed` blocks a sweep by name. A one-lane profile (the common case) behaves exactly as a
lane-less practice always has — `lanes` changes nothing a one-lane practice sees.

Rules:

- **Derived, and re-derived — never hand-edited.** Same posture as `narrative`. It comes from
  `category` plus the elicited preferences, through the defaults in `categories.md`. Editing it by
  hand produces a plan that disagrees with the category it claims to come from, and nothing will
  ever tell you.
- **A profile marked `elicitation_status: elicited` with no `search_plan` is what makes
  `search-init` run.** A profile whose `written` predates its `elicited` date is **stale by name** —
  the plan was derived from answers that have since changed.
- Every block is the parameters for the motion it names. The defaults per category are one table in
  `categories.md`; `search-init` starts from that row and overrides from what the candidate actually
  said.

**The `coverage` block is the two arguments `coverage.py report` takes, by their own names and in
their own units.** `window_days` is the window; `expected_thickness` is **a count — how many
distinct new-to-pool records this bench expects that window to turn up — never the word.** The
rendered script refuses a word and refuses a count below 1; the word is `market_thickness` above,
and the map from one to the other is the table in `categories.md`, which is the only place it lives.
Stating the number on the plan rather than deriving it at each call is what makes it auditable: the
number a reading was decided against is on the file that asked for the reading.

### What is machine-checked, and what is not

`contract.json` declares both fields under **`query_fields`** — the block that says what the record
a pool is ranked *for* must look like, beside `fields` for the pool records themselves
(dmg-sift #510). `category` is declared with a `vocabulary`; `search_plan` with a `shape`, one rule
per block it carries, nested to the leaf. A list is checked member by member and a nested violation
is reported by dotted path, so a bad plan reads:

```
category[1] is 'principal', not one of ['executive', 'functional_leader', 'ic', 'over_market_executive']
search_plan.market_thickness is 'thinnish', not one of ['moderate', 'thick', 'thin']
missing required field 'search_plan.coverage.expected_thickness'
```

**Nothing in this repository runs that check today, and this file will say so until it does.** The
nine scripts under `scripts/` were rendered before #510 merged. Concretely: this repo's
`match.py validate` takes `--pool` and `--record` and has **no `--query`**, and its contract reader
knows only the `fields` block — so `query_fields` is inert here and authoritative in the generator,
where `match.py validate --query <profile> --contract contract.json` is the verb that runs it. It
becomes live at the **wave-5 server rebuild**, which renders everything in one pass
(`tools/render_scripts.py --write`) — the sift session has ruled against an earlier bump, so
`decays` and `coverage.py` arrive with it rather than in three separate renders. Until then the check is the same
one this document has always been: **read the profile against this file by eye.**

## Context fields the annotation reads

`location_state` (two-letter) lets query-relative JD fields resolve for THIS candidate — the
posted-hybrid role that permits remote from listed states reads `remote_friendly` for a candidate
in one of them, without the JD file ever being edited. `credentials` (a list: licenses,
designations, certifications) is what JD requirement gates check against — a missing list means
every gate marks `cannot_check`, shown as unverified rather than clean.

## How the marks behave — read this before trusting a result

- A **stated** preference is marked on every result: `satisfied`, `missed`, or `cannot_check`
  (the JD file lacks that field — enrich it, see company-research-moves.md).
- An **unstated** preference produces **no mark at all**. Absence means "never asked", not
  "checked and fine". A profile with two preferences yields exactly two marks per role — the
  ranking beyond those marks is narrative similarity, and results should be read accordingly.
- Marks are computed **record against query**, so which side you rank from matters. Ranking roles
  for a candidate compares each role's field against the candidate's stated value, and the
  query-relative override (`location_state` against a role's `remote_from_states`) can fire.
  Ranking the bench for a role compares each candidate's stated value against the role's field,
  and that override cannot fire — the state it reads is on the candidate, who is now the record.
  Read remote eligibility from the candidate direction, or off the role's own file
  (dmg-sift #466).

## Advisory

`elicited` (ISO date of the conversation), `elicitation_notes` (dimensions deliberately left
open, in the candidate's words), and `resume_source` are strongly recommended: two months later,
"they said PE felt like a meat grinder" beats any enum. `elicited` is the date; `elicitation_status`
above is the gate — a profile can carry a date and still be marked unelicited, and the gate reads
the status, never the date.
