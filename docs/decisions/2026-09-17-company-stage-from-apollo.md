# `company_stage`: three nulls filled from cited rounds, and two left null on purpose

**Date:** 2026-09-17 (addendum to `2026-09-17-company-stage-vocabulary.md`)
**Why:** the enrichment surfaced named rounds, now cited in each record's `evidence` with the
announcement URL. Same rule as the migration: a rung only where a round with a letter is cited.

## The vocabulary (5)

`pre_seed_seed` · `series_a` · `series_b_c` · `late_stage_private` · `established`

## Filled

- **ConcertAI** — $150M Series C, 2022-03 (Sixth Street) → `series_b_c`. **Satisfies** the stated range.
- **Gravie** — $179M Series F, 2023-03 → `late_stage_private`. A later $463M General Atlantic round
  (2026-08) carries no letter and does not change the rung.
- **Strive Health** — $300M Series D, 2025-09 → `late_stage_private`.

## Deliberately still null

- **Tebra** — the only *named* round is a 2021 "Series A" from Golub Capital, a credit fund, for a
  company formed that year by merging Kareo and PatientPop; the $125M 2025 round is unnamed. The
  label is a source's mislabel, not a rung. Writing `series_a` would be false.
- **Trella Health** — only named round is a 2017 seed; 2019 and 2021 rounds carry no letter.
- **Pivotal Health** — not enriched (no domain in evidence).

## The mapping

| record | old | new |
|---|---|---|
| `concertai--vp-imaging-workflow-products` | None | series_b_c |
| `gravie--vp-data` | None | late_stage_private |
| `strive-health--vp-data-platform` | None | late_stage_private |
