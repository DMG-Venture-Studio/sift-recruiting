# `company_stage`: corporate is the miss, not the rung

**Date:** 2026-09-17
**Why:** the operator, who is the candidate, corrected the preference reading in his own words:
*"Don't over index on stage. Corporate vs startup is a miss, startups vary intensity and
excitement at any stage."* The 2026-09-16 reading, "early stage through growth", had been recorded
as three funding rungs (`pre_seed_seed`, `series_a`, `series_b_c`) and marked every Series D+
startup **missed** — Gravie, Komodo and Strive, all venture-backed — while the thing the candidate
actually rules out is a corporate.

## The recording

`company_stage` becomes an **exclusion of `established`** — the one value in the vocabulary that
means *not on the venture ladder at all*: public, PE-controlled, a subsidiary, a nonprofit
(`docs/decisions/2026-09-17-company-stage-vocabulary.md`). Any venture rung satisfies; corporate is
the miss. The contract's dimension kind flips from `membership` to `exclusion` in the same commit
as the profile (rule 1), because the contract kind, not the profile's annotation, decides the rule
— the first measurement of this change had the marks inverted for exactly that reason.

## What changed on the pool, 2026-09-17

| | three rungs (before) | not `established` (after) |
|---|---|---|
| satisfied | 2 (Adonis, ConcertAI) | **5** (+ Gravie, Komodo, Strive) |
| missed | 10 | 7 (CVS/Omnicare, Highmark, IQVIA, Planned Parenthood, PSG, RayzeBio, Veeva) |
| cannot_check | 3 | 3 (Pivotal, Tebra, Trella — rung unsourced) |
| pool-shape verdict | **fired**: 2 of 15, below the 20% floor | none: 33%, inside the band |

The verdict that read "this pool is the wrong shape for that preference" was an artefact of the
rung reading. Against what the candidate meant, the pool is a third venture-backed and the order
can show it.

## The residual, stated

Tebra and Trella are venture-backed by `company_type` and read `cannot_check` here, because their
rung is unsourced (a mislabelled credit-fund "Series A"; a 2017 seed with unnamed rounds since —
*a round with no letter is not a rung*). The stage field cannot say "startup" without a rung. Two
honest fixes, either the operator's one-line call: source a named round for each, or move this
preference to `company_type` (exclude `public_company`, `nonprofit`, `government`, the two labs and
`consulting_firm`), which reads ownership rather than rung and would mark both satisfied — at the
cost of reading `pe_backed` and `private_company` as startups by default, which PSG is not.
Left on `company_stage` for now: it marks nothing wrong, and it names its own gap.
