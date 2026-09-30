# The target's decay and structured fields

Continues `references/target-contract.md`: `decays` and the sourced-or-null structured fields.

## `decays` — this record's own expiry

`decays` is an ISO date, or `null`. The merged `verify.py` reads this key by name (dmg-sift #509)
and reports every target whose decay date is inside its window — a date already passed shows as a
**negative** number of days rather than being hidden, because an expired target still sitting in
`targets/` is the more urgent case, not a lesser one.

The rules, and they are the same rules `closes` has on a pool record:

- **Stated or absent. Never inferred by anything that reads this record.** `closes` is a deadline the
  outside world set; `decays` is the date this record's own claim stops being worth acting on.
- **The value is stated by the source rule that created the event**, and by nothing else. The row in
  `references/source-rules.md` for that (source × kind) carries a decay window — 180 days for
  `growth_round`, 365 for `pe_platform` — and the writer sets `decays` to the event's `date` plus
  that window. That is a *stated* value: this domain wrote the window down, in one table, where it
  can be argued with. It is not something the machinery guessed, and the machinery may not guess it:
  a generator that decided a growth round is worth six months would be carrying this domain's
  judgment.
- **A row may state a date instead of a window**, and then that date is the value. `agency_posting`
  is the case: its decay is the posting's own life, so `decays` is whatever closing date the posting
  states and `null` when it states none. Still never inferred — a posting with no stated close is a
  target the board check settles, not one a typical window expires.
- **Multiple events: the latest decay wins**, recomputed whenever an event is added — on **every**
  event that carries a ruled decay window, not only ones that add an `implied_seats` entry. `decays`
  tracks the company being in motion, not the specific seat an event implied; a company that raised
  in March and replaced its CEO in September decays from September. A zero-implication event is
  exactly this case, not an exception to it: `exec_departure`'s director-only branch
  (`references/source-rules.md`) adds nothing to `implied_seats`, but it still carries that row's
  180-day window, and a target's `decays` still moves to its date plus that window — Netcapital's
  board departure, eight days after its CEO's, moved the target's `decays` a week even though it
  added no seat. Whether an event added a seat is a question for `implied_seats`; whether it moves
  `decays` is a question for its row's window, and the two are decided separately.
- **No ruled decay means `null`**, which means nothing expires it and a human has to look. An
  `unruled` event is exactly this case.

**What a reader does once `decays` has passed (#72) — stated once here rather than left silent for
two readers to resolve two different ways.** A passed date suppresses the two branches whose claim
*is* the event — `implied_seats`, and the `buyers` a source rule seeded from it — because the event
that grounded them has aged out of its own stated window. It does **not** suppress the
`postings_seen` branch, which has its own life: a live board's freshness is answerable by re-reading
it, decay or no decay. And it never suppresses the record itself — a reader **reports** the decay
rather than hiding it, because an expired target still on file is the more urgent case, not a lesser
one, exactly as the negative-days rule two paragraphs up already treats the date. `verify.py`'s
negative-`days_until_close` reporting and `so-what`'s branch suppression (`../../so-what/scripts/
pairs.py`) are both instances of this one rule, named as such rather than as two readers who happened
to agree.

## Structured fields — sourced or null, never vibes

The JD input contract's discipline **verbatim**, and the same enums, so a target and a pool record
never disagree about what `growth` means:

| Field | Values | Notes |
|---|---|---|
| `domain` | string \| null | The company's own domain, resolved — from the newsroom URL, or by enrichment once the company is named. It is what every later lookup keys on. |
| `sector` | string \| null | Same vocabulary as the JD contract: `healthcare`, `life_sciences`, `industrial`, snake_case, consistent across the pool. |
| `company_type` | `pe_vc_portfolio` \| `corporate` \| `consulting` \| `other` \| null | Ownership/operating shape, not industry. |
| `company_stage` | `hypergrowth` \| `growth` \| `established` \| `turnaround` \| null | Two independent signals before `hypergrowth`; one signal is `growth` (`../../recruiting-support/references/company-research-moves.md`). |
| `discovery_key` | `{kind, value: [...], evidence: [{url, note}]}` \| null | **The company attribute this record was found by**, and the evidence for it. `kind` is `stack`, `enterprise_system`, `segment` or `ownership` (`../../company-discovery/SKILL.md`'s step 0). **The evidence is the field** — a key claimed without it is the guess `company-discovery` exists to avoid, and on `kind: stack` it is the one thing an `ic` fan-out turns on. Replaced the `stack`-only field on 2026-09-18 (`field-reports/2026-09-18-company-discovery-generalization-audit.md`): three of four categories state `stack: null`, so a stack-shaped field described one candidate shape and excluded three. |
| `board` | `{kind, slug}` \| null | `kind` is `greenhouse` \| `ashby` \| `lever` \| `workday`; `slug` is what the ATS API takes. Null when the slug hunt failed — which is itself worth recording, because it means postings here will never be verifiable through an API. |
| `board_hunt` | `{date, tried: [url], found, note}` \| null | **The hunt behind `board`, written whether it found one or not**: `tried` is every careers page or apply link read, `found` the ATS kind they named (`workday`, `workable`, …) or null. A failed hunt recorded here is read next session, not re-run. |
| `evidence` | array of `{url, note}` | The research trail behind every structured claim above, exactly as a JD record carries it. |

A field the source does not support is `null`, and if it matters to a candidate's stated
preferences, that is a research task, not a guess.
