# The candidate-profile contract

One candidate, one JSON file, in the bench directory (`profiles/` by default). The template is
`assets/candidate-profile.template.json`; `scripts/match.py validate <file>` is the authority on
conformance (it detects a profile by its `narrative` field and says which contract it applied).
The elicitation playbook is the authority on how the *content* gets filled — this document only
fixes the shape.

## Required

| Field | What it holds |
|---|---|
| `id` | Stable slug, same as the file name without `.json`. |
| `narrative` | Flowing prose: their history as it bears on what they want next, the mandate in their framing, the soft signals. The embedding's text for this candidate — on either direction of the match. |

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

A dimension outside the checkable list is refused at validation — a preference nothing can ever
check is a fence post, not a preference.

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
- Marks always read the same direction — the candidate's stated preference against what the
  role's file says — whichever side was the query.

## Advisory

`elicited` (ISO date of the conversation), `elicitation_notes` (dimensions deliberately left
open, in the candidate's words), and `resume_source` are strongly recommended: two months later,
"they said PE felt like a meat grinder" beats any enum.
