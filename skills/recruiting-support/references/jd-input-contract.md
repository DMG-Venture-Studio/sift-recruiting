# The JD input contract

One role, one JSON file, in the pool directory. File name: `<company-slug>--<role-slug>.json`.
This document is the authority on what each field means and how to fill it honestly — and, since
the round-5 promotion retired the hand-built `validate` verb, it is also the only authority on the
structured vocabulary (dmg-sift #465). **Read a record against this file before it enters the
pool.** The MCP
server's `validate_record` checks what the rendered scripts require (a `narrative` to rank on that
matches its own three sources; the living-pool contract's `id`/`source_url`/`retrieved`/`verifier`/
`closes` shapes) and names what it did not check.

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

## Structured (fill what the source supports; null what it does not)

| Field | Values | Notes |
|---|---|---|
| `company_type` | `pe_vc_portfolio` \| `corporate` \| `consulting` \| `other` | The ownership/operating shape, not the industry. |
| `company_stage` | `hypergrowth` \| `growth` \| `established` \| `turnaround` \| null | For portfolio companies especially — back it with evidence (funding round, PE press release), not vibes. |
| `sector` | string \| null | Broad domain, e.g. `life_sciences`, `healthcare`, `industrial`. Use snake_case; keep the vocabulary consistent across the pool (`stats` shows what is in use). |
| `functional_focus` | string \| null | The functional territory, e.g. `enterprise_systems`, `data_platform`, `commercial_technology`. |
| `seniority` | `c_suite` \| `evp_svp` \| `vp` \| null | As the role reports, not as the title flatters. |
| `remote_posture` | `remote_friendly` \| `hybrid` \| `onsite` \| null | |
| `location` | string \| null | City/region if stated. |
| `comp_notes` | string \| null | Whatever the source states — never inferred. |
| `evidence` | array of `{url, note}` | Research trail: the PE press release, the funding announcement, the acquisition article that supports `company_type`/`company_stage`. See the research-moves reference. |

## Liveness fields — what `verify.py` reads

| Field | Type | What it holds |
|---|---|---|
| `verifier` | `{endpoint, locator}` \| null | The authoritative source that can state whether this posting is still listed: the board API URL the sweep actually called, and the substring (usually the posting id) that appears in that endpoint's response if and only if this role is still listed. `verify.py` settles liveness through it first and falls back to fetching `source_url` when it is absent or unreachable — **never** guessing CLOSED from a fetch failure. Absent on a record verified only through HTML; a fabricated endpoint is worse than none. |
| `closes` | ISO date \| null | The closing date **the posting itself states**. Absent otherwise, and never inferred from a posting date plus a typical window. `verify.py` reports roles closing within 14 days off this field, and the board shows it beside each row. |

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
