# `industry`: splitting what `sector` was carrying, and why `healthcare_adjacent` was never an industry

**Date:** 2026-09-16
**Why:** `sector` marked **satisfied on 17 of 17** pool records. Every sweep pulled healthcare
roles, so the one dimension that was supposed to say what market a role is in said the same thing
about every role in the corpus. It carried no information at all.

`sector` held four values across 41 records: `healthcare` 25, `life_sciences` 11,
`healthcare_adjacent` 4, `distribution` 1. Two of those are industries. One (`healthcare_adjacent`)
is a statement about a company's *customers*, not its industry, and belongs on `vertical`. One
(`distribution`) is an industry this practice does not otherwise sweep.

## The vocabulary (13)

`healthcare` · `life_sciences` · `health_insurance` · `fintech` · `insurance` · `industrial` ·
`energy` · `retail_consumer` · `media` · `public_sector` · `technology` · `professional_services` ·
`other`

## What changed, beyond a rename

**`health_insurance` is a real split that `sector` could not express.** Six records are payers —
UnitedHealth (×2), Highmark, Clover Health, Gravie and GuideWell — and `sector` called all six
`healthcare`, the same word it used for a surgical-centre operator and an oncology data company.
Separating them is most of the discrimination this change buys.

**`healthcare_adjacent` does not become `serves_healthcare`, and that is a departure.** The
directive expected the four records carrying it to take the new `serves_healthcare` vertical,
defined as *a company outside healthcare whose customers are in it*. None of the four is outside
healthcare: Pivotal Health helps providers collect underpaid claims, Tebra sells practice management
to independent practices, Surescripts runs the national e-prescribing network, PointClickCare runs
post-acute EHR. They are health-technology companies, squarely inside healthcare, and
`vertical: health_tech_saas` says exactly what `healthcare_adjacent` was groping for.
`serves_healthcare` is therefore **used by no record in this corpus** — kept in the vocabulary
because the candidate's own stated preference ("serving healthcare counts") may want it, and a real
example would be a payments or logistics company with healthcare customers. Ingram Content is
outside healthcare but does not serve it either, so it takes `other` and no vertical.

Resulting distribution: `healthcare` 24, `life_sciences` 10, `health_insurance` 6, `other` 1.

## The table — all 41 records

`industry` is a new field, so every record's old value is `None`. `sector` is left in place for one
cycle as the directive asks, then removed.

| Record | Old | New |
|---|---|---|
| `9amhealth--vp-data` | `None` | `healthcare` |
| `abridge--head-of-data-science` | `None` | `healthcare` |
| `adonis--director-data-science-ml` | `None` | `healthcare` |
| `candid-health--engineering-leader-infrastructure-platform` | `None` | `healthcare` |
| `clario--head-of-rd-ai-integrations` | `None` | `life_sciences` |
| `clover-health--head-of-engineering-data-platform` | `None` | `health_insurance` |
| `concertai--vp-imaging-workflow-products` | `None` | `life_sciences` |
| `cotiviti--vp-engineering` | `None` | `healthcare` |
| `cvs-omnicare--cido` | `None` | `healthcare` |
| `gravie--vp-data` | `None` | `health_insurance` |
| `guidewell--vp-ai-factory` | `None` | `health_insurance` |
| `healthverity--svp-product` | `None` | `healthcare` |
| `highmark--vp-reserving-forecasting-trend-analytics` | `None` | `health_insurance` |
| `ingram-content--vp-application-services` | `None` | `other` |
| `innovaccer--head-of-product-population-health` | `None` | `healthcare` |
| `iqvia--head-of-product-media-os` | `None` | `life_sciences` |
| `kipu-health--vp-sales-engineering-solution-architecture` | `None` | `healthcare` |
| `komodo-health--group-vp-sales` | `None` | `healthcare` |
| `komodo-health--vp-revenue-intelligence` | `None` | `healthcare` |
| `medidata--svp-product` | `None` | `life_sciences` |
| `medidata--vp-professional-services-data` | `None` | `life_sciences` |
| `norstella--vp-strategic-accounts-rwd` | `None` | `life_sciences` |
| `overjet--head-of-product-rcm` | `None` | `healthcare` |
| `pivotal-health--head-of-data-engineering` | `None` | `healthcare` |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | `None` | `healthcare` |
| `pointclickcare--svp-gm-acute-payer` | `None` | `healthcare` |
| `premise-health--vp-business-applications` | `None` | `healthcare` |
| `psg--svp-gm-artemetrx` | `None` | `healthcare` |
| `rayzebio--vp-data-analytics-ai-technology` | `None` | `life_sciences` |
| `revance--head-of-enterprise-applications` | `None` | `life_sciences` |
| `sca-health--vp-data-ai` | `None` | `healthcare` |
| `strive-health--vp-data-platform` | `None` | `healthcare` |
| `surescripts--vp-product-innovation-pa` | `None` | `healthcare` |
| `swoop--vp-data-myhealthteam` | `None` | `healthcare` |
| `tebra--head-of-ai-engineering` | `None` | `healthcare` |
| `trella-health--vp-data-strategy` | `None` | `healthcare` |
| `unitedhealth--vp-ai-ml-engineering-medicare` | `None` | `health_insurance` |
| `unitedhealth--vp-people-analytics-data-strategy` | `None` | `health_insurance` |
| `unitedhealth--vp-product-clinical-analytics` | `None` | `healthcare` |
| `unlearn--vp-product` | `None` | `life_sciences` |
| `veeva--senior-director-data-cloud-solution-consulting` | `None` | `life_sciences` |

## Not declared as a dimension yet, deliberately

The candidate's stated preference is `sector: [healthcare, healthcare_adjacent, life_sciences]`.
Mapping it faithfully gives `[healthcare, life_sciences]` — and would mark **`missed` on all six
payer records**, which he almost certainly wants, because `health_insurance` is a distinction the
old vocabulary could not draw and so he was never asked about it. Adding it would be inferring a
preference from the corpus, which is the move the elicitation rules forbid.

So the records migrate now and the dimension is declared when the answer arrives. It joins the
list already owed: stage appetite, whether founding titles lead, and `vertical`/`company_size`.
