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
| `elicitation_status` | `"elicited"` once the playbook has actually been run, anything else (or absent) until then. **`float.py` refuses to float a candidate this does not mark elicited**, by name; `--unelicited` lifts the refusal and writes the escape into the ledger row's own note. A resume-only profile is a real, useful state — it is just not one you may quietly float. |
| `market` | The market this person is in, in their own framing. The sourcing sweep's segments derive from the practice's standing market plus every value stated here, so a new candidate whose market is not in the sweep's list is what makes that list stale. |

## Preferences (optional, but validated when present)

Each entry: `dimension` (one of the JD contract's structured fields — `company_type`,
`company_stage`, `sector`, `functional_focus`, `seniority`, `remote_posture`, `location`),
`value`, `weight` (`must` or `want`), `answer_literal` (the candidate's actual words), and a
`kind` — the annotation vocabulary hand-adopted from sift's matching contract (dmg-sift #394):

- **`equality`** (the default) — one stated value, exact match.
- **`membership`** — `value` is a list; the JD's value need only be in it. This is how "healthcare
  or healthcare-adjacent (serving healthcare counts)" is recorded *as stated* instead of being
  flattened to one term and mis-marked against the candidate's own words.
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
