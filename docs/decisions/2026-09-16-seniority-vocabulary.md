# `seniority`: three values were too few, and the squeeze mislabelled a third of the corpus

**Date:** 2026-09-16
**Why:** the vocabulary was `c_suite | evp_svp | vp`. There was no `director`, no `head_of` and
nothing between. Every role that was none of the three had to be recorded as one of them anyway, so
the field records what the vocabulary could express rather than what the role is.

**Scale of it:** the directive named three mislabels. Checking all 41 records against their own
titles and reporting lines found **13**. That is the finding — not three slips, but a vocabulary
narrow enough that a third of the corpus had to be squeezed into it.

## The vocabulary (6)

`c_suite` · `evp_svp` · `vp` · `head_of` · `senior_director` · `director`

Kept deliberately as a flat **membership** vocabulary, not an ordinal scale. `head_of` does not sit
cleanly on a ladder — a Head of Data reporting to the CEO of a 60-person company outranks a VP three
levels down at a 90,000-person one. Ordering them would force a false comparison; `first_of_function`
(separately) is what carries the "builds the function" sense that `head_of` is often reaching for.

**The rule is unchanged: as the role reports, not as the title flatters.** Applied in both
directions — a flattering title is recorded down, and, as the CVS row below shows, an understating
one is recorded up.

## The judgment calls, and what settled them

Ten of the thirteen are literal: the title says "Head of", "Senior Director" or "Director of" and
there was previously no value for it. Three needed the record's own `context`, not its title.

| Record | Was | Now | What settled it |
|---|---|---|---|
| `cvs-omnicare--cido` | `vp` | `c_suite` | The title is "VP, Omnicare, Chief Information and Digital Officer". The context: *"Omnicare is being carved out of CVS Health and needs its own technology chief; the role reports directly to the President of Omnicare."* Reports to the president of the entity, as its technology chief. Here the title **understates** — the `VP,` prefix is CVS's internal banding, not the seat. |
| `revance--head-of-enterprise-applications` | `vp` | `head_of` | Posted as "Executive Director, Head of Enterprise Applications". Executive Director in biotech is not an EVP/SVP seat, which is what a title-based reading gives. The record already said so honestly: *"Title as posted is Executive Director (VP-equivalent head-of-function)"*, and it *"Reports to the CTO."* |
| `candid-health--engineering-leader-infrastructure-platform` | `vp` | `director` | Title carries no level at all ("Engineering Leader — Infrastructure & Platform"). The posting states it *"reports directly to the Head of Engineering"* and owns three teams. Below a `head_of`, above an IC. Recorded as `director` on the reporting line, which is the only level fact the source states. |

## The table — every record whose value changes

| Record | Old | New (ordered) |
|---|---|---|
| `adonis--director-data-science-ml` | `vp` | `director` |
| `candid-health--engineering-leader-infrastructure-platform` | `vp` | `director` |
| `clario--head-of-rd-ai-integrations` | `evp_svp` | `head_of` |
| `clover-health--head-of-engineering-data-platform` | `None` | `head_of` |
| `cvs-omnicare--cido` | `vp` | `c_suite` |
| `innovaccer--head-of-product-population-health` | `vp` | `head_of` |
| `iqvia--head-of-product-media-os` | `vp` | `head_of` |
| `overjet--head-of-product-rcm` | `vp` | `head_of` |
| `pivotal-health--head-of-data-engineering` | `vp` | `head_of` |
| `revance--head-of-enterprise-applications` | `vp` | `head_of` |
| `tebra--head-of-ai-engineering` | `vp` | `head_of` |
| `abridge--head-of-data-science` | `vp` | `head_of` |
| `veeva--senior-director-data-cloud-solution-consulting` | `vp` | `senior_director` |

The other 28 records keep the value they have: 23 `vp` and 5 `evp_svp`, each agreeing with its own
title and reporting line. (Of the 13 that change, 11 were `vp`, one was `evp_svp` and one was null.)

## What this changes about the corpus

Before: `vp` 34, `evp_svp` 6, null 1 — one value on 83% of records.
After: `vp` 23, `head_of` 9, `evp_svp` 5, `director` 2, `senior_director` 1, `c_suite` 1.

Still `vp`-heavy, because the corpus was swept on VP-level titles. But `head_of` at 9 is a real
group that did not exist before, and it is the group most likely to matter to a candidate looking
for a build-then-run seat — which is exactly what the 2026-09-16 elicitation said he wants.

## What this does not do

`seniority` is not yet a declared dimension, so none of this marks anything. Declaring it is a
separate, atomic change (contract vocabulary and records must land together, or every record still
carrying a retired value is refused). And it does not encode the "first leader of this function"
sense at all — that is `first_of_function`, which no record carries yet.
