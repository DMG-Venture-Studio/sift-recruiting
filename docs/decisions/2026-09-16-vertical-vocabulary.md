# `vertical`: the axis that actually varies in a single-industry corpus

**Date:** 2026-09-16
**Why:** see `2026-09-16-industry-vocabulary.md`. Once `industry` is separated out, 24 of 41 records
still say `healthcare` — so industry alone cannot separate a payer analytics seat from an oncology
RWD seat from an ambulatory surgery provider. `vertical` is the sub-segment, and it is where the
discrimination in a single-industry corpus comes from.

## The vocabulary (12)

`payer` · `provider` · `pharma_biotech` · `medtech_devices` · `pharmacy_pbm` · `health_tech_saas` ·
`rwd_data_analytics` · `clinical_research_cro` · `digital_health` · `care_delivery_value_based` ·
`health_services_consulting` · `serves_healthcare`

A record carries **a list of up to 3**, because a company can genuinely serve two — PointClickCare
sells post-acute EHR *and* runs a payer-facing unit; Surescripts is infrastructure *and* pharmacy.
Membership marks on any overlap, so keep the list to what the company actually is.

Values are stated for the **company**, not for the seat. The seat's shape is `functional_focus`.

## Distribution across the 41

`health_tech_saas` 18 · `provider` 11 · `rwd_data_analytics` 10 · `payer` 8 ·
`clinical_research_cro` 5 · `pharma_biotech` 5 · `care_delivery_value_based` 4 · `pharmacy_pbm` 3 ·
`digital_health` 2 · `medtech_devices` 1 · `health_services_consulting` 1 · `serves_healthcare` 0

Compare `sector`, which put 25 of 41 under one value and marked satisfied on 17 of 17. No vertical
covers more than 44% of the corpus, and the modal one is not the one the candidate's history points
at — which is the property that lets this dimension separate rows rather than bless them.

`serves_healthcare` is unused here and the industry record says why.

## The table — the 40 records that take a vertical

Ingram Content takes none: it is outside healthcare and does not serve it.

| Record | Old | New (ordered) |
|---|---|---|
| `9amhealth--vp-data` | `None` | `digital_health`, `care_delivery_value_based` |
| `abridge--head-of-data-science` | `None` | `health_tech_saas`, `provider` |
| `adonis--director-data-science-ml` | `None` | `health_tech_saas`, `provider` |
| `candid-health--engineering-leader-infrastructure-platform` | `None` | `health_tech_saas`, `provider` |
| `clario--head-of-rd-ai-integrations` | `None` | `clinical_research_cro`, `health_tech_saas` |
| `clover-health--head-of-engineering-data-platform` | `None` | `payer` |
| `concertai--vp-imaging-workflow-products` | `None` | `rwd_data_analytics`, `medtech_devices` |
| `cotiviti--vp-engineering` | `None` | `payer`, `rwd_data_analytics` |
| `cvs-omnicare--cido` | `None` | `pharmacy_pbm` |
| `gravie--vp-data` | `None` | `payer` |
| `guidewell--vp-ai-factory` | `None` | `payer` |
| `healthverity--svp-product` | `None` | `rwd_data_analytics` |
| `highmark--vp-reserving-forecasting-trend-analytics` | `None` | `payer` |
| `innovaccer--head-of-product-population-health` | `None` | `health_tech_saas`, `care_delivery_value_based` |
| `iqvia--head-of-product-media-os` | `None` | `rwd_data_analytics`, `clinical_research_cro` |
| `kipu-health--vp-sales-engineering-solution-architecture` | `None` | `health_tech_saas`, `provider` |
| `komodo-health--group-vp-sales` | `None` | `rwd_data_analytics`, `health_tech_saas` |
| `komodo-health--vp-revenue-intelligence` | `None` | `rwd_data_analytics`, `health_tech_saas` |
| `medidata--svp-product` | `None` | `clinical_research_cro`, `health_tech_saas` |
| `medidata--vp-professional-services-data` | `None` | `clinical_research_cro`, `health_tech_saas` |
| `norstella--vp-strategic-accounts-rwd` | `None` | `rwd_data_analytics`, `pharma_biotech` |
| `overjet--head-of-product-rcm` | `None` | `health_tech_saas`, `provider` |
| `pivotal-health--head-of-data-engineering` | `None` | `health_tech_saas`, `provider` |
| `planned-parenthood-federation-of-america--svp-development-data-operations-and-technology` | `None` | `provider` |
| `pointclickcare--svp-gm-acute-payer` | `None` | `health_tech_saas`, `payer` |
| `premise-health--vp-business-applications` | `None` | `provider`, `care_delivery_value_based` |
| `psg--svp-gm-artemetrx` | `None` | `pharmacy_pbm`, `health_services_consulting` |
| `rayzebio--vp-data-analytics-ai-technology` | `None` | `pharma_biotech` |
| `revance--head-of-enterprise-applications` | `None` | `pharma_biotech` |
| `sca-health--vp-data-ai` | `None` | `provider` |
| `strive-health--vp-data-platform` | `None` | `care_delivery_value_based`, `provider` |
| `surescripts--vp-product-innovation-pa` | `None` | `health_tech_saas`, `pharmacy_pbm` |
| `swoop--vp-data-myhealthteam` | `None` | `digital_health`, `rwd_data_analytics` |
| `tebra--head-of-ai-engineering` | `None` | `health_tech_saas`, `provider` |
| `trella-health--vp-data-strategy` | `None` | `rwd_data_analytics`, `health_tech_saas` |
| `unitedhealth--vp-ai-ml-engineering-medicare` | `None` | `payer` |
| `unitedhealth--vp-people-analytics-data-strategy` | `None` | `payer` |
| `unitedhealth--vp-product-clinical-analytics` | `None` | `health_tech_saas`, `rwd_data_analytics` |
| `unlearn--vp-product` | `None` | `clinical_research_cro`, `pharma_biotech` |
| `veeva--senior-director-data-cloud-solution-consulting` | `None` | `health_tech_saas`, `pharma_biotech` |

## Not declared as a dimension yet

Same reason as `industry`: the candidate has never been asked which verticals he wants, because the
vocabulary to ask in did not exist until now. Declaring it would either mark `cannot_check` on every
row or require inventing his answer.
