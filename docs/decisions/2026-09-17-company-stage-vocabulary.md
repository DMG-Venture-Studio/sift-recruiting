# `company_stage`: a funding stage where a round is cited, and nothing where one is not

**Date:** 2026-09-17
**Why:** `rank` reports `stated_weights_ignored: ['company_stage']`. The operator stated the
preference on 2026-09-16 — "early stage through growth", recorded as
`["pre_seed_seed", "series_a", "series_b_c"]` — and the records still carry the old vocabulary
(`established` 18, `growth` 15, `hypergrowth` 3, `turnaround` 1, null 4 across 41), so nothing
checks it. That is the machine correctly naming an unfinished migration, not a regression.

## The vocabulary (5)

`pre_seed_seed` · `series_a` · `series_b_c` · `late_stage_private` · `established`

**Four rungs and a terminus.** The first three are the operator's stated range.
`late_stage_private` is Series D+ and still private — deliberately *outside* the stated range,
because its own name puts it past growth, and it exists as a separate value precisely so that
boundary is visible and one edit away if it reads wrong. `established` means the company is not on
the venture funding ladder at all: publicly traded, PE-controlled, a subsidiary of a larger
operating company, or a nonprofit.

`pre_seed_seed` and `series_a` carry **zero records** and are declared anyway, because the
operator's profile names them as wanted values and a vocabulary that omitted them would refuse the
profile. A value with no records is a statement about what this corpus does *not* contain, which is
worth being able to read.

## Null is a result, not a gap

**A record gets a rung only where its own text cites a round.** Everything else is null, which
marks `cannot_check`.

This is the load-bearing decision in the migration, so it is worth being exact about why the
obvious alternative is wrong. Carrying `growth` forward as "venture-backed, rung unknown" would
mark **unsatisfied** against the operator's stated range — asserting *this company is not early
stage*, which is a claim the record does not support. Null marks `cannot_check`, which says
"unknown". The two look similar in a report and mean opposite things: one is a finding, the other
is an absence. Eleven records take the absence.

`tools/migrate_vocabulary.py` gained a `null` target for this migration; null is deliberately **not**
a vocabulary value, because a value is something a record asserts.

## What the sourcing rule admits

A rung is written only where the record names the round. A **round with no letter** is not a rung:
Gravie's posting cites "a funding round led by General Atlantic" and Kipu's cites a "TCV strategic
investment", and neither says which rung, so both are null rather than a guess dressed as a
measurement.

`established` is written where the record states the company is public (IQVIA, "NYSE-listed"),
PE-backed (Premise Health, "OMERS Private Equity-owned"; PointClickCare, "private, PE-backed";
Swoop, "New Mountain Capital established Swoop as an independent PE-backed company"), a subsidiary
(RayzeBio, "acquired by BMS in 2024"; Medidata, "acquired by Dassault Systèmes in 2019"; Clario,
"part of Thermo Fisher Scientific"; SCA Health, "part of Optum"), or a nonprofit (PPFA, "a
501(c)(3)"). Where a record already said `established`, that label was assigned from the posting at
sourcing time and carries over — the rule against inventing applies to inventing a Series *letter*,
not to discarding a judgment already sourced.

`turnaround` is retired. It held one record (CVS/Omnicare's $2B carve-out) and it was never a
stage — the turnaround character is a fact about the *mandate*, which `mandate` already carries.
A one-record value in a five-value vocabulary is a vocabulary smell.

## Distribution across the 41

`established` 22 · `series_b_c` 4 · `late_stage_private` 4 · `pre_seed_seed` 0 · `series_a` 0 ·
**null 11**

## What this does to the ranking, stated before anyone reads it as a surprise

On the 15-record pool: **1 row satisfies** (Adonis, `series_b_c`), 6 mark `cannot_check`, 8 mark
unsatisfied. That is 60% of rows carrying a non-`cannot_check` mark, **below the 70% the plan's
Phase 4 acceptance criterion asks for** — which is the measurement saying the enrichment in Phase 4
is load-bearing for this dimension rather than an improvement to it.

It also means `pool_shape`, once built, will fire on `company_stage` at ~7% satisfied against its
20% floor. **Two notes on how that should read, because the obvious reading is wrong.**

The pool was swept before this preference was stated, so a low rate is expected rather than
alarming. But the important correction is to the plan, not to the number.

**Plan §2.3 says that when `pool_shape` fires, the ordering should not be presented as
recommendations and company-first sourcing should run instead. That is an either/or, and it should
be a both-and decided by a human.** Present the slate *and* offer to source more — and offer to
source more **regardless of how the slate marks**, because ten strong options can still be worth
adding to when the next trigger-sourced company might beat all ten, which nothing inside the
current pool can reveal.

So `pool_shape` must **switch nothing**. It may not suppress the ordering and it may not trigger
sourcing on its own; it is one more input to a standing human question. Withholding the ordering is
the specific failure the operator named: a verdict meant to help would make the practice return
less exactly when the market is thin, which is when returning something matters most. Whoever
builds it should read this before writing it. Operator guidance, 2026-09-17;
`references/reading-a-ranking.md` rule 6 carries the operating version.

## `contract.json`'s `version` is deliberately not bumped

The approved plan says to bump the contract major when declaring dimensions. **The repository's own
precedent says otherwise and it wins**, because that version means something narrower than the plan
assumed: `skills/recruiting-service/references/tool-contract.md` explains `4.0.0` as "#157's major:
the corpus arrives by value now, not by a clone" and `4.1.0` as "two tools added, `list_guidance`
and `read_guidance`". It versions the **served MCP tool surface** — what a caller must change to
keep working — not the matching vocabulary.

Declaring a dimension changes no tool's input or output shape. And the two commits that declared
`functional_focus` and `vertical` on 2026-09-16 (`d9fcb44`, `023e949`) both left the version
untouched, so bumping here would make this the odd one out *and* make `tool-contract.md` and
`.claude-plugin/plugin.json` wrong, since both quote `4.1.0` with its tool-level reasoning attached.

A vocabulary change is recorded by a decision record — this file — which is the mechanism that
already exists for it.

## The mapping

| record | old | new |
|---|---|---|
| `9amhealth--vp-data` | growth | null |
| `abridge--head-of-data-science` | hypergrowth | late_stage_private |
| `adonis--director-data-science-ml` | growth | series_b_c |
| `candid-health--engineering-leader-infrastructure-platform` | hypergrowth | series_b_c |
| `clario--head-of-rd-ai-integrations` | established | established |
| `clover-health--head-of-engineering-data-platform` | None | null |
| `concertai--vp-imaging-workflow-products` | growth | null |
| `cotiviti--vp-engineering` | established | established |
| `cvs-omnicare--cido` | turnaround | established |
| `gravie--vp-data` | hypergrowth | null |
| `guidewell--vp-ai-factory` | established | established |
| `healthverity--svp-product` | growth | null |
| `highmark--vp-reserving-forecasting-trend-analytics` | established | established |
| `ingram-content--vp-application-services` | established | established |
| `innovaccer--head-of-product-population-health` | growth | late_stage_private |
| `iqvia--head-of-product-media-os` | established | established |
| `kipu-health--vp-sales-engineering-solution-architecture` | growth | null |
| `komodo-health--group-vp-sales` | growth | late_stage_private |
| `komodo-health--vp-revenue-intelligence` | growth | late_stage_private |
| `medidata--svp-product` | established | established |
| `medidata--vp-professional-services-data` | established | established |
| `norstella--vp-strategic-accounts-rwd` | established | established |
| `overjet--head-of-product-rcm` | growth | series_b_c |
| `pivotal-health--head-of-data-engineering` | growth | null |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | None | established |
| `pointclickcare--svp-gm-acute-payer` | growth | established |
| `premise-health--vp-business-applications` | established | established |
| `psg--svp-gm-artemetrx` | established | established |
| `rayzebio--vp-data-analytics-ai-technology` | established | established |
| `revance--head-of-enterprise-applications` | None | null |
| `sca-health--vp-data-ai` | established | established |
| `strive-health--vp-data-platform` | None | null |
| `surescripts--vp-product-innovation-pa` | established | established |
| `swoop--vp-data-myhealthteam` | growth | established |
| `tebra--head-of-ai-engineering` | growth | null |
| `trella-health--vp-data-strategy` | growth | null |
| `unitedhealth--vp-ai-ml-engineering-medicare` | established | established |
| `unitedhealth--vp-people-analytics-data-strategy` | established | established |
| `unitedhealth--vp-product-clinical-analytics` | established | established |
| `unlearn--vp-product` | growth | series_b_c |
| `veeva--senior-director-data-cloud-solution-consulting` | established | established |

## The rows where the obvious reading is wrong

- **`komodo-health--vp-revenue-intelligence`** cites "$220M led by Tiger Global" without a letter.
  Its sibling record for the same company at the same date names that round as the Series E, so the
  rung is sourced from the corpus rather than guessed. Both rows say `late_stage_private`.
- **`pointclickcare--svp-gm-acute-payer`** and **`swoop--vp-data-myhealthteam`** were `growth` and
  become `established`, which looks like a demotion. Both records state PE ownership outright, and
  PE-controlled is not a rung on the venture ladder. The `growth` label was describing the
  *trajectory*, not the funding structure.
- **`kipu-health--...`** stays null despite naming TCV, because the record's own note classifies it
  as "PE/VC portfolio" — ambiguous between two answers that map to different values here. An
  ambiguous source is not a source.
- **`planned-parenthood-...`** becomes `established` from null. A 501(c)(3) has no funding stage,
  and `established` is the value for "not on the venture ladder" — which is true of a nonprofit in
  the sense the operator's preference cares about.
