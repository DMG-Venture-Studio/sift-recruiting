# What a JD record owns, its requirements, and query-relative values

Continues `references/jd-input-contract.md`: owned versus cached fields, `requirements`, query-relative values, honest filling, and the worked examples.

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
