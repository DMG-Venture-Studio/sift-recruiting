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

## Continued in

- `references/candidate-profile-plan-and-marks.md` — `search_plan` (derived, never hand-edited), the context fields the annotation reads, how the marks behave, and the advisory block
